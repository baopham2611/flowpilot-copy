import time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.workflow import Workflow, WorkflowNode, WorkflowEdge
from app.models.execution import Execution
from app.schemas.workflow import WorkflowCreate, WorkflowUpdate, WorkflowResponse, ExecutionResponse

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get("/", response_model=list[WorkflowResponse])
def list_workflows(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    workflows = db.query(Workflow).filter(Workflow.user_id == user.id).order_by(Workflow.updated_at.desc()).all()
    results = []
    for wf in workflows:
        results.append(_workflow_to_response(wf))
    return results


@router.post("/", response_model=WorkflowResponse, status_code=201)
def create_workflow(req: WorkflowCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    workflow = Workflow(
        user_id=user.id,
        name=req.name,
        description=req.description,
        trigger_type=req.trigger_type,
        trigger_config=req.trigger_config,
    )
    db.add(workflow)
    db.flush()

    node_id_map = {}
    for node in req.nodes:
        db_node = WorkflowNode(
            workflow_id=workflow.id,
            node_type=node.node_type,
            label=node.label,
            config=node.config,
            position_x=node.position_x,
            position_y=node.position_y,
        )
        db.add(db_node)
        db.flush()
        if node.temp_id:
            node_id_map[node.temp_id] = db_node.id

    for edge in req.edges:
        source_id = node_id_map.get(edge.source_node_id, edge.source_node_id)
        target_id = node_id_map.get(edge.target_node_id, edge.target_node_id)
        db_edge = WorkflowEdge(
            workflow_id=workflow.id,
            source_node_id=source_id,
            target_node_id=target_id,
            condition=edge.condition,
        )
        db.add(db_edge)

    db.commit()
    db.refresh(workflow)
    return _workflow_to_response(workflow)


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(workflow_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    workflow = _get_user_workflow(workflow_id, user.id, db)
    return _workflow_to_response(workflow)


@router.put("/{workflow_id}", response_model=WorkflowResponse)
def update_workflow(workflow_id: str, req: WorkflowUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    workflow = _get_user_workflow(workflow_id, user.id, db)

    if req.name is not None:
        workflow.name = req.name
    if req.description is not None:
        workflow.description = req.description
    if req.is_active is not None:
        workflow.is_active = req.is_active
    if req.trigger_type is not None:
        workflow.trigger_type = req.trigger_type
    if req.trigger_config is not None:
        workflow.trigger_config = req.trigger_config

    if req.nodes is not None:
        db.query(WorkflowEdge).filter(WorkflowEdge.workflow_id == workflow.id).delete()
        db.query(WorkflowNode).filter(WorkflowNode.workflow_id == workflow.id).delete()
        node_id_map = {}
        for node in req.nodes:
            db_node = WorkflowNode(
                workflow_id=workflow.id,
                node_type=node.node_type,
                label=node.label,
                config=node.config,
                position_x=node.position_x,
                position_y=node.position_y,
            )
            db.add(db_node)
            db.flush()
            if node.temp_id:
                node_id_map[node.temp_id] = db_node.id

        if req.edges:
            for edge in req.edges:
                source_id = node_id_map.get(edge.source_node_id, edge.source_node_id)
                target_id = node_id_map.get(edge.target_node_id, edge.target_node_id)
                db_edge = WorkflowEdge(
                    workflow_id=workflow.id,
                    source_node_id=source_id,
                    target_node_id=target_id,
                    condition=edge.condition,
                )
                db.add(db_edge)

    db.commit()
    db.refresh(workflow)
    return _workflow_to_response(workflow)


@router.delete("/{workflow_id}", status_code=204)
def delete_workflow(workflow_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    workflow = _get_user_workflow(workflow_id, user.id, db)
    db.delete(workflow)
    db.commit()


@router.post("/{workflow_id}/execute", response_model=ExecutionResponse, status_code=202)
def execute_workflow(workflow_id: str, input_data: dict | None = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    workflow = _get_user_workflow(workflow_id, user.id, db)
    if not workflow.nodes:
        raise HTTPException(status_code=400, detail="Workflow has no nodes")

    execution = Execution(
        workflow_id=workflow.id,
        status="pending",
        trigger_type="manual",
        input_data=input_data or {},
    )
    db.add(execution)
    db.commit()
    db.refresh(execution)

    from app.services.engine import execute_workflow_async
    execute_workflow_async.delay(execution.id)

    return ExecutionResponse(
        id=execution.id,
        workflow_id=execution.workflow_id,
        status=execution.status,
        trigger_type=execution.trigger_type,
        input_data=execution.input_data,
        output_data=execution.output_data,
        error=execution.error,
        tokens_used=execution.tokens_used,
        cost_usd=execution.cost_usd,
        duration_ms=execution.duration_ms,
        created_at=execution.created_at.isoformat(),
    )


@router.post("/{workflow_id}/run", response_model=ExecutionResponse)
def run_workflow_sync(
    workflow_id: str,
    input_data: dict | None = None,
    timeout: int = Query(default=120, le=300),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Execute workflow and wait for result (synchronous). Timeout in seconds (max 300)."""
    workflow = _get_user_workflow(workflow_id, user.id, db)
    if not workflow.nodes:
        raise HTTPException(status_code=400, detail="Workflow has no nodes")

    execution = Execution(
        workflow_id=workflow.id,
        status="pending",
        trigger_type="api",
        input_data=input_data or {},
    )
    db.add(execution)
    db.commit()
    db.refresh(execution)

    from app.services.engine import execute_workflow_async
    execute_workflow_async.delay(execution.id)

    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(1)
        db.refresh(execution)
        if execution.status in ("completed", "failed"):
            break

    return ExecutionResponse(
        id=execution.id,
        workflow_id=execution.workflow_id,
        status=execution.status,
        trigger_type=execution.trigger_type,
        input_data=execution.input_data,
        output_data=execution.output_data,
        error=execution.error,
        tokens_used=execution.tokens_used,
        cost_usd=execution.cost_usd,
        duration_ms=execution.duration_ms,
        created_at=execution.created_at.isoformat(),
    )


@router.get("/{workflow_id}/executions", response_model=list[ExecutionResponse])
def list_executions(workflow_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _get_user_workflow(workflow_id, user.id, db)
    executions = db.query(Execution).filter(Execution.workflow_id == workflow_id).order_by(Execution.created_at.desc()).limit(50).all()
    return [
        ExecutionResponse(
            id=e.id,
            workflow_id=e.workflow_id,
            status=e.status,
            trigger_type=e.trigger_type,
            input_data=e.input_data,
            output_data=e.output_data,
            error=e.error,
            tokens_used=e.tokens_used,
            cost_usd=e.cost_usd,
            duration_ms=e.duration_ms,
            created_at=e.created_at.isoformat(),
        )
        for e in executions
    ]


def _get_user_workflow(workflow_id: str, user_id: str, db: Session) -> Workflow:
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id, Workflow.user_id == user_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


def _workflow_to_response(wf: Workflow) -> WorkflowResponse:
    return WorkflowResponse(
        id=wf.id,
        name=wf.name,
        description=wf.description,
        is_active=wf.is_active,
        trigger_type=wf.trigger_type,
        trigger_config=wf.trigger_config,
        run_count=wf.run_count,
        last_run_at=wf.last_run_at.isoformat() if wf.last_run_at else None,
        created_at=wf.created_at.isoformat(),
        nodes=[{"id": n.id, "node_type": n.node_type, "label": n.label, "config": n.config, "position_x": n.position_x, "position_y": n.position_y} for n in wf.nodes],
        edges=[{"id": e.id, "source_node_id": e.source_node_id, "target_node_id": e.target_node_id, "condition": e.condition} for e in wf.edges],
    )
