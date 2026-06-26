# FlowPilot Metrics Guide

## Overview

FlowPilot now exposes Prometheus metrics at `/metrics` endpoint for monitoring application performance and business metrics.

## Accessing Metrics

### From Backend Pod
```bash
kubectl exec -n flowpilot-dev <backend-pod-name> -- curl http://localhost:8000/metrics
```

### From Local (port-forward)
```bash
kubectl port-forward -n flowpilot-dev svc/backend 8000:8000
curl http://localhost:8000/metrics
```

## Available Metrics

### 1. HTTP Request Metrics (Auto-instrumented by FastAPI)

```promql
# Total HTTP requests
http_requests_total

# HTTP request duration (histogram)
http_request_duration_seconds

# Example queries:
# Request rate per endpoint
rate(http_requests_total[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Error rate (4xx, 5xx)
sum(rate(http_requests_total{status=~"4..|5.."}[5m]))
```

### 2. Workflow Execution Metrics

```promql
# Total workflow executions by status
flowpilot_workflow_executions_total{workflow_id="...", status="completed|failed|pending"}

# Workflow execution duration (histogram)
flowpilot_workflow_execution_duration_seconds{workflow_id="..."}

# Nodes executed
flowpilot_workflow_nodes_executed_total{node_type="ai_prompt|router|...", workflow_id="..."}

# Example queries:
# Workflow success rate
sum(rate(flowpilot_workflow_executions_total{status="completed"}[5m])) / 
sum(rate(flowpilot_workflow_executions_total[5m]))

# Average workflow duration
rate(flowpilot_workflow_execution_duration_seconds_sum[5m]) / 
rate(flowpilot_workflow_execution_duration_seconds_count[5m])

# Most executed node types
topk(5, sum by (node_type) (rate(flowpilot_workflow_nodes_executed_total[5m])))
```

### 3. LLM API Metrics

```promql
# LLM API calls
flowpilot_llm_api_calls_total{provider="anthropic|openai", model="...", node_type="..."}

# Tokens used
flowpilot_llm_tokens_used_total{provider="...", model="...", token_type="input|output"}

# LLM API duration
flowpilot_llm_api_duration_seconds{provider="...", model="..."}

# LLM API errors
flowpilot_llm_api_errors_total{provider="...", model="...", error_type="..."}

# Example queries:
# Token usage rate (tokens/sec)
rate(flowpilot_llm_tokens_used_total[5m])

# Cost estimation (assuming $0.003/1K input tokens, $0.015/1K output tokens for Claude Sonnet)
(
  rate(flowpilot_llm_tokens_used_total{provider="anthropic", token_type="input"}[5m]) * 0.003 / 1000 +
  rate(flowpilot_llm_tokens_used_total{provider="anthropic", token_type="output"}[5m]) * 0.015 / 1000
) * 3600  # Cost per hour

# LLM API error rate
sum(rate(flowpilot_llm_api_errors_total[5m])) / 
sum(rate(flowpilot_llm_api_calls_total[5m]))
```

### 4. Celery Worker Metrics

```promql
# Tasks received
flowpilot_celery_tasks_received_total{task_name="execute_workflow"}

# Tasks succeeded
flowpilot_celery_tasks_succeeded_total{task_name="execute_workflow"}

# Tasks failed
flowpilot_celery_tasks_failed_total{task_name="execute_workflow", exception="..."}

# Task duration
flowpilot_celery_task_duration_seconds{task_name="execute_workflow"}

# Example queries:
# Task success rate
sum(rate(flowpilot_celery_tasks_succeeded_total[5m])) / 
sum(rate(flowpilot_celery_tasks_received_total[5m]))

# Average task duration
rate(flowpilot_celery_task_duration_seconds_sum[5m]) / 
rate(flowpilot_celery_task_duration_seconds_count[5m])

# Failed tasks by exception type
topk(5, sum by (exception) (rate(flowpilot_celery_tasks_failed_total[5m])))
```

### 5. Node Execution Metrics

```promql
# Node execution duration
flowpilot_node_execution_duration_seconds{node_type="..."}

# Node execution errors
flowpilot_node_execution_errors_total{node_type="...", error_type="..."}

# Example queries:
# Slowest node types
topk(5, 
  rate(flowpilot_node_execution_duration_seconds_sum[5m]) / 
  rate(flowpilot_node_execution_duration_seconds_count[5m])
)

# Node error rate by type
sum by (node_type) (rate(flowpilot_node_execution_errors_total[5m]))
```

## Deploying with Metrics

### 1. Update Requirements
Already added to `requirements.txt`:
```
prometheus-client==0.20.0
prometheus-fastapi-instrumentator==7.0.0
```

### 2. Install Dependencies (Local Development)
```bash
cd backend
pip install -r requirements.txt
```

### 3. Rebuild Docker Image (Kubernetes)
```bash
# Rebuild backend image
docker build -t flowpilot-backend:latest ./backend

# Or if using docker-compose
docker-compose build backend worker

# Push to registry if needed
docker tag flowpilot-backend:latest <your-registry>/flowpilot-backend:latest
docker push <your-registry>/flowpilot-backend:latest
```

### 4. Restart Pods
```bash
kubectl rollout restart deployment -n flowpilot-dev backend worker
```

### 5. Verify Metrics Endpoint
```bash
# Port-forward backend
kubectl port-forward -n flowpilot-dev svc/backend 8000:8000

# Check metrics
curl http://localhost:8000/metrics | grep flowpilot_
```

## Creating Grafana Dashboards

### Sample Dashboard Panels

#### 1. Workflow Execution Rate
```promql
sum(rate(flowpilot_workflow_executions_total[5m])) by (status)
```
**Visualization:** Time series (stacked area)

#### 2. Workflow Success Rate
```promql
sum(rate(flowpilot_workflow_executions_total{status="completed"}[5m])) / 
sum(rate(flowpilot_workflow_executions_total[5m])) * 100
```
**Visualization:** Gauge (%)

#### 3. API Latency (P50, P95, P99)
```promql
histogram_quantile(0.50, rate(http_request_duration_seconds_bucket[5m]))
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))
histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))
```
**Visualization:** Time series

#### 4. LLM Token Usage
```promql
sum(rate(flowpilot_llm_tokens_used_total[5m])) by (provider, model, token_type)
```
**Visualization:** Time series (stacked)

#### 5. Celery Task Queue
```promql
# Tasks waiting (received - succeeded - failed)
sum(rate(flowpilot_celery_tasks_received_total[5m])) -
(sum(rate(flowpilot_celery_tasks_succeeded_total[5m])) + 
 sum(rate(flowpilot_celery_tasks_failed_total[5m])))
```
**Visualization:** Gauge

## Troubleshooting

### Metrics Not Showing in Prometheus

1. **Check if `/metrics` endpoint is accessible:**
```bash
kubectl exec -n flowpilot-dev <backend-pod> -- curl http://localhost:8000/metrics
```

2. **Check Prometheus scrape config:**
```bash
kubectl get configmap -n monitoring prometheus-kube-prometheus-prometheus-rulefiles-0 -o yaml
```

3. **Check Prometheus targets:**
   - Port-forward Prometheus: `kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090`
   - Open http://localhost:9090/targets
   - Look for `flowpilot-backend` job
   - Check if targets are UP

4. **Check pod labels match scrape config:**
```bash
kubectl get pods -n flowpilot-dev -L app
```
Should show `app=backend` label.

### Metrics Show Zero Values

1. **Trigger some activity:**
   - Execute a workflow via the UI
   - Make some API requests

2. **Check if metrics are being incremented:**
```bash
# Before workflow execution
curl http://localhost:8000/metrics | grep flowpilot_workflow_executions_total

# Execute a workflow in UI

# After workflow execution
curl http://localhost:8000/metrics | grep flowpilot_workflow_executions_total
```

### High Cardinality Warning

Be careful with labels! Each unique combination of labels creates a new time series.

**Good (low cardinality):**
```python
workflow_executions_total.labels(workflow_id="wf_123", status="completed").inc()
```

**Bad (high cardinality):**
```python
# Don't use user_id, execution_id, or timestamps as labels!
workflow_executions_total.labels(user_id="user_789", execution_id="exec_456").inc()
```

## Next Steps

1. ✅ Install prometheus libraries
2. ✅ Add metrics to code
3. Rebuild and redeploy
4. Verify `/metrics` endpoint works
5. Check Prometheus is scraping
6. Create Grafana dashboards
7. Set up alerts in Alertmanager

---

**Need help?** Check the Prometheus docs: https://prometheus.io/docs/
