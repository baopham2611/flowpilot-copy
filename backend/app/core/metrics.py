"""
Prometheus metrics for FlowPilot application monitoring.
"""
from prometheus_client import Counter, Histogram, Gauge, Info

# Application info
flowpilot_info = Info('flowpilot', 'FlowPilot application information')
flowpilot_info.info({'version': '1.0.0', 'service': 'workflow-automation'})

# Workflow execution metrics
workflow_executions_total = Counter(
    'flowpilot_workflow_executions_total',
    'Total number of workflow executions',
    ['workflow_id', 'status']  # status: success, failed, pending
)

workflow_execution_duration_seconds = Histogram(
    'flowpilot_workflow_execution_duration_seconds',
    'Workflow execution duration in seconds',
    ['workflow_id'],
    buckets=[0.1, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0, 120.0, 300.0]
)

workflow_nodes_executed_total = Counter(
    'flowpilot_workflow_nodes_executed_total',
    'Total number of workflow nodes executed',
    ['node_type', 'workflow_id']
)

# LLM API metrics
llm_api_calls_total = Counter(
    'flowpilot_llm_api_calls_total',
    'Total number of LLM API calls',
    ['provider', 'model', 'node_type']  # provider: anthropic, openai
)

llm_tokens_used_total = Counter(
    'flowpilot_llm_tokens_used_total',
    'Total number of LLM tokens used',
    ['provider', 'model', 'token_type']  # token_type: input, output
)

llm_api_duration_seconds = Histogram(
    'flowpilot_llm_api_duration_seconds',
    'LLM API call duration in seconds',
    ['provider', 'model'],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 30.0]
)

llm_api_errors_total = Counter(
    'flowpilot_llm_api_errors_total',
    'Total number of LLM API errors',
    ['provider', 'model', 'error_type']
)

# Workflow node metrics
node_execution_duration_seconds = Histogram(
    'flowpilot_node_execution_duration_seconds',
    'Node execution duration in seconds',
    ['node_type'],
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0]
)

node_execution_errors_total = Counter(
    'flowpilot_node_execution_errors_total',
    'Total number of node execution errors',
    ['node_type', 'error_type']
)

# Celery worker metrics
celery_tasks_received_total = Counter(
    'flowpilot_celery_tasks_received_total',
    'Total number of Celery tasks received',
    ['task_name']
)

celery_tasks_succeeded_total = Counter(
    'flowpilot_celery_tasks_succeeded_total',
    'Total number of Celery tasks that succeeded',
    ['task_name']
)

celery_tasks_failed_total = Counter(
    'flowpilot_celery_tasks_failed_total',
    'Total number of Celery tasks that failed',
    ['task_name', 'exception']
)

celery_task_duration_seconds = Histogram(
    'flowpilot_celery_task_duration_seconds',
    'Celery task execution duration in seconds',
    ['task_name'],
    buckets=[0.1, 0.5, 1.0, 5.0, 10.0, 30.0, 60.0, 120.0, 300.0, 600.0]
)

# User and subscription metrics
active_users_total = Gauge(
    'flowpilot_active_users_total',
    'Total number of active users'
)

active_workflows_total = Gauge(
    'flowpilot_active_workflows_total',
    'Total number of active workflows'
)

subscription_users_total = Gauge(
    'flowpilot_subscription_users_total',
    'Number of users by subscription plan',
    ['plan']  # plan: free, starter, pro, enterprise
)

# Database metrics
database_connections_active = Gauge(
    'flowpilot_database_connections_active',
    'Number of active database connections'
)

database_query_duration_seconds = Histogram(
    'flowpilot_database_query_duration_seconds',
    'Database query duration in seconds',
    ['query_type'],
    buckets=[0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0]
)

# HTTP API metrics (already provided by prometheus-fastapi-instrumentator)
# These are automatically available:
# - http_requests_total
# - http_request_duration_seconds
# - http_request_size_bytes
# - http_response_size_bytes
