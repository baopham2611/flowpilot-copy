import time
from datetime import datetime, timezone
from celery import Celery
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models.workflow import Workflow, WorkflowNode, WorkflowEdge
from app.models.execution import Execution, ExecutionStep
from app.models.billing import Subscription, UsageRecord
from app.services.nodes import execute_node
from app.core.metrics import (
    workflow_executions_total,
    workflow_execution_duration_seconds,
    workflow_nodes_executed_total,
    celery_tasks_received_total,
    celery_tasks_succeeded_total,
    celery_tasks_failed_total,
    celery_task_duration_seconds,
)

settings = get_settings()
celery_app = Celery("flowpilot", broker=settings.REDIS_URL, backend=settings.REDIS_URL)


@celery_app.task(name="execute_workflow")
def execute_workflow_async(execution_id: str):
    # Track Celery task received
    celery_tasks_received_total.labels(task_name="execute_workflow").inc()
    task_start_time = time.time()

    db = SessionLocal()
    try:
        execution = db.query(Execution).filter(Execution.id == execution_id).first()
        if not execution:
            return

        workflow = db.query(Workflow).filter(Workflow.id == execution.workflow_id).first()
        if not workflow:
            return

        sub = db.query(Subscription).filter(Subscription.user_id == workflow.user_id).first()
        if sub and sub.monthly_executions_used >= sub.monthly_executions_limit:
            execution.status = "failed"
            execution.error = "Monthly execution limit reached. Please upgrade your plan."
            db.commit()
            workflow_executions_total.labels(workflow_id=workflow.id, status="failed").inc()
            return

        execution.status = "running"
        execution.started_at = datetime.now(timezone.utc)
        db.commit()

        start_time = time.time()
        total_tokens = 0
        context = {"input": execution.input_data or {}, "steps": {}}

        node_map = {n.id: n for n in workflow.nodes}
        adjacency = {n.id: [] for n in workflow.nodes}
        for edge in workflow.edges:
            adjacency[edge.source_node_id].append(edge.target_node_id)

        sorted_nodes = _topological_sort(workflow.nodes, workflow.edges)
        skip_nodes = set()

        for node in sorted_nodes:
            if node.id in skip_nodes:
                continue

            step = ExecutionStep(
                execution_id=execution.id,
                node_id=node.id,
                node_type=node.node_type,
                status="running",
                input_data=context,
                started_at=datetime.now(timezone.utc),
            )
            db.add(step)
            db.commit()

            try:
                # For router nodes, inject route info from the graph
                if node.node_type == "router":
                    downstream_ids = adjacency.get(node.id, [])
                    routes = []
                    for did in downstream_ids:
                        dn = node_map.get(did)
                        if dn:
                            routes.append({
                                "id": dn.id,
                                "name": dn.label,
                                "description": dn.config.get("description", dn.config.get("prompt", "")[:100] if dn.config else ""),
                            })
                    node.config = {**node.config, "routes": routes}

                result = execute_node(node, context)
                step.status = "completed"
                step.output_data = result.get("output")
                step.tokens_used = result.get("tokens_used", 0)
                total_tokens += step.tokens_used
                context["steps"][node.id] = result.get("output")
                label_key = node.label.lower().replace(" ", "-")
                context["steps"][label_key] = result.get("output")

                # Track node execution
                workflow_nodes_executed_total.labels(
                    node_type=node.node_type,
                    workflow_id=workflow.id
                ).inc()

                # If this is a router, skip branches that weren't chosen
                if node.node_type == "router":
                    output = result.get("output", {})
                    chosen_id = output.get("route") if isinstance(output, dict) else None
                    if chosen_id:
                        for did in adjacency.get(node.id, []):
                            if did != chosen_id:
                                _mark_branch_skipped(did, adjacency, skip_nodes)

            except Exception as e:
                step.status = "failed"
                step.error = str(e)
                execution.status = "failed"
                execution.error = f"Node '{node.label}' failed: {str(e)}"
                workflow_executions_total.labels(workflow_id=workflow.id, status="failed").inc()
                break
            finally:
                step.completed_at = datetime.now(timezone.utc)
                step.duration_ms = int((time.time() - start_time) * 1000)
                db.commit()

        if execution.status != "failed":
            execution.status = "completed"
            execution.output_data = context["steps"]
            workflow_executions_total.labels(workflow_id=workflow.id, status="completed").inc()

        duration_ms = int((time.time() - start_time) * 1000)
        duration_seconds = (time.time() - start_time)
        cost = _calculate_cost(total_tokens)

        # Track workflow execution metrics
        workflow_execution_duration_seconds.labels(workflow_id=workflow.id).observe(duration_seconds)

        execution.tokens_used = total_tokens
        execution.cost_usd = cost
        execution.duration_ms = duration_ms
        execution.completed_at = datetime.now(timezone.utc)

        workflow.run_count += 1
        workflow.last_run_at = datetime.now(timezone.utc)

        if sub:
            sub.monthly_executions_used += 1

        usage = UsageRecord(
            user_id=workflow.user_id,
            execution_id=execution.id,
            tokens_used=total_tokens,
            cost_usd=cost,
        )
        db.add(usage)
        db.commit()

        # Track successful task completion
        celery_tasks_succeeded_total.labels(task_name="execute_workflow").inc()
        celery_task_duration_seconds.labels(task_name="execute_workflow").observe(time.time() - task_start_time)

    except Exception as e:
        if execution:
            execution.status = "failed"
            execution.error = str(e)
            db.commit()
        # Track failed task
        celery_tasks_failed_total.labels(
            task_name="execute_workflow",
            exception=type(e).__name__
        ).inc()
        celery_task_duration_seconds.labels(task_name="execute_workflow").observe(time.time() - task_start_time)
    finally:
        db.close()


def _mark_branch_skipped(node_id: str, adjacency: dict, skip_nodes: set):
    """Recursively mark a branch as skipped."""
    if node_id in skip_nodes:
        return
    skip_nodes.add(node_id)
    for child_id in adjacency.get(node_id, []):
        _mark_branch_skipped(child_id, adjacency, skip_nodes)


def _topological_sort(nodes: list[WorkflowNode], edges: list[WorkflowEdge]) -> list[WorkflowNode]:
    node_map = {n.id: n for n in nodes}
    in_degree = {n.id: 0 for n in nodes}
    adjacency = {n.id: [] for n in nodes}

    for edge in edges:
        adjacency[edge.source_node_id].append(edge.target_node_id)
        in_degree[edge.target_node_id] += 1

    queue = [nid for nid, deg in in_degree.items() if deg == 0]
    sorted_nodes = []

    while queue:
        current = queue.pop(0)
        sorted_nodes.append(node_map[current])
        for neighbor in adjacency[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    return sorted_nodes


def _calculate_cost(tokens: int) -> float:
    return round(tokens * 0.000003, 6)
