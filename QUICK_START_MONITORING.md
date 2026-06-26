# 🚀 Quick Start: Add Monitoring to FlowPilot

**Time: 15 minutes** | **Prerequisites: FlowPilot running on Kubernetes**

---

## TL;DR - One Command Install

```bash
cd ~/fsoft/Projects/flowpilot-copy
./devops/monitoring/setup-monitoring.sh
```

Then access Grafana at http://localhost:3001 (username: `admin`, password: shown in output)

---

## Step-by-Step Guide

### Step 1: Install Prometheus + Grafana (5 minutes)

```bash
cd ~/fsoft/Projects/flowpilot-copy

# Run the setup script
./devops/monitoring/setup-monitoring.sh

# Wait for completion (5-10 minutes)
```

**What this installs:**
- ✅ Prometheus (metrics collection)
- ✅ Grafana (visualization dashboards)
- ✅ AlertManager (alerting)
- ✅ Node Exporter (system metrics)
- ✅ Kube State Metrics (K8s metrics)

### Step 2: Add Metrics to Backend (5 minutes)

#### 2.1: Install Required Library

Add to `backend/requirements.txt`:
```
prometheus-fastapi-instrumentator==7.0.0
```

Then:
```bash
cd backend
source venv/bin/activate
pip install prometheus-fastapi-instrumentator
```

#### 2.2: Instrument FastAPI App

Edit `backend/app/main.py` - add these lines:

```python
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="FlowPilot API")

# Add this line after creating the app
Instrumentator().instrument(app).expose(app)

# Rest of your code...
```

That's it! Your backend now exposes metrics at `/metrics`

#### 2.3: Rebuild and Deploy

```bash
cd ~/fsoft/Projects/flowpilot-copy

# Rebuild
docker build -t flowpilot-backend:local ./backend

# Load into Minikube
minikube image load flowpilot-backend:local

# Restart
kubectl rollout restart deployment/backend -n flowpilot-dev

# Wait
kubectl rollout status deployment/backend -n flowpilot-dev
```

### Step 3: Access Grafana (2 minutes)

```bash
# Port forward Grafana
kubectl port-forward -n monitoring svc/prometheus-grafana 3001:80 &

# Get password (if you forgot)
kubectl get secret -n monitoring prometheus-grafana \
  -o jsonpath="{.data.admin-password}" | base64 --decode && echo
```

Open http://localhost:3001
- Username: `admin`
- Password: (from command above, default: `admin123`)

### Step 4: View Metrics (3 minutes)

#### Option A: Use Prometheus Directly

```bash
# Port forward Prometheus
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090 &

# Open http://localhost:9090
# Go to Graph tab
# Try queries like:
#   rate(http_requests_total[5m])
#   histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))
```

#### Option B: Use Grafana Dashboard

1. In Grafana, click **Explore** (compass icon)
2. Select **Prometheus** data source
3. Try queries:
   - `rate(http_requests_total{job="flowpilot-backend"}[5m])`
   - `up{job="flowpilot-backend"}`

#### Option C: View Pre-built Dashboards

1. Click **Dashboards** → **Browse**
2. Explore these pre-installed dashboards:
   - **Kubernetes / Compute Resources / Namespace (Pods)**
   - **Kubernetes / Compute Resources / Pod**
   - **Node Exporter / Nodes**

---

## What Metrics Are Available?

### Automatic HTTP Metrics (from Instrumentator)

```promql
# Total requests
http_requests_total

# Request duration
http_request_duration_seconds

# Request size
http_request_size_bytes

# Response size
http_response_size_bytes

# Requests in progress
http_requests_inprogress
```

### Kubernetes Metrics (from kube-state-metrics)

```promql
# Pod status
kube_pod_status_phase

# Pod restarts
kube_pod_container_status_restarts_total

# Resource usage
container_memory_usage_bytes
container_cpu_usage_seconds_total
```

### System Metrics (from node-exporter)

```promql
# CPU usage
node_cpu_seconds_total

# Memory
node_memory_MemAvailable_bytes

# Disk I/O
node_disk_io_time_seconds_total
```

---

## Useful Prometheus Queries for FlowPilot

### Request Rate

```promql
# Requests per second
rate(http_requests_total{job="flowpilot-backend"}[5m])

# By endpoint
sum by (handler) (rate(http_requests_total{job="flowpilot-backend"}[5m]))

# By status code
sum by (status) (rate(http_requests_total{job="flowpilot-backend"}[5m]))
```

### Latency (Response Time)

```promql
# P50 latency
histogram_quantile(0.50, rate(http_request_duration_seconds_bucket{job="flowpilot-backend"}[5m]))

# P95 latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{job="flowpilot-backend"}[5m]))

# P99 latency
histogram_quantile(0.99, rate(http_request_duration_seconds_bucket{job="flowpilot-backend"}[5m]))
```

### Error Rate

```promql
# 5xx error rate
rate(http_requests_total{job="flowpilot-backend",status=~"5.."}[5m])

# Error percentage
(
  sum(rate(http_requests_total{job="flowpilot-backend",status=~"5.."}[5m]))
  /
  sum(rate(http_requests_total{job="flowpilot-backend"}[5m]))
) * 100
```

### Resource Usage

```promql
# Memory usage by pod
container_memory_usage_bytes{namespace="flowpilot-dev",pod=~"backend.*"}

# CPU usage by pod
rate(container_cpu_usage_seconds_total{namespace="flowpilot-dev",pod=~"backend.*"}[5m])

# Pod restart count
kube_pod_container_status_restarts_total{namespace="flowpilot-dev"}
```

---

## Create Your First Dashboard

### In Grafana:

1. Click **+** → **Dashboard**
2. Click **Add visualization**
3. Select **Prometheus** data source
4. Choose visualization type (Graph, Stat, Gauge, etc.)
5. Enter a query (use examples above)
6. Click **Apply**
7. Click **Save dashboard**

### Quick Dashboard Example:

**Panel 1: Request Rate**
- Type: Graph
- Query: `rate(http_requests_total{job="flowpilot-backend"}[5m])`
- Title: "Requests per Second"

**Panel 2: P95 Latency**
- Type: Graph
- Query: `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{job="flowpilot-backend"}[5m]))`
- Title: "95th Percentile Response Time"

**Panel 3: Error Rate**
- Type: Stat
- Query: `sum(rate(http_requests_total{job="flowpilot-backend",status=~"5.."}[5m]))`
- Title: "5xx Errors/sec"

**Panel 4: Active Pods**
- Type: Stat
- Query: `count(up{job="flowpilot-backend"} == 1)`
- Title: "Healthy Backend Pods"

---

## Testing Your Metrics

### Generate Some Traffic

```bash
# Port forward backend
kubectl port-forward -n flowpilot-dev svc/backend 8000:8000 &

# Make requests
for i in {1..100}; do
  curl -s http://localhost:8000/api/v1/health > /dev/null
  sleep 0.1
done
```

### View in Prometheus

1. Go to http://localhost:9090
2. Query: `rate(http_requests_total{handler="/api/v1/health"}[1m])`
3. Click **Execute**
4. Switch to **Graph** tab
5. You should see a spike!

### View in Grafana

1. Go to http://localhost:3001
2. Click **Explore**
3. Same query as above
4. You'll see a beautiful graph!

---

## Troubleshooting

### Metrics endpoint not working?

```bash
# Check if /metrics endpoint exists
kubectl port-forward -n flowpilot-dev svc/backend 8000:8000 &
curl http://localhost:8000/metrics

# Should see output like:
# http_requests_total{...} 123
# http_request_duration_seconds_bucket{...} 45
```

### Prometheus not scraping backend?

```bash
# Check Prometheus targets
# Go to http://localhost:9090/targets
# Look for "flowpilot-backend" job
# Status should be "UP"

# If missing, check pod labels:
kubectl get pods -n flowpilot-dev --show-labels | grep backend
```

### Grafana won't connect to Prometheus?

```bash
# Check Prometheus service
kubectl get svc -n monitoring | grep prometheus

# Test connection from Grafana pod
kubectl exec -n monitoring deployment/prometheus-grafana -- \
  wget -qO- http://prometheus-kube-prometheus-prometheus:9090/-/healthy
```

---

## Next Steps

### Add Custom Metrics

Edit `backend/app/main.py`:

```python
from prometheus_client import Counter, Histogram

# Define custom metrics
workflow_executions = Counter(
    'flowpilot_workflow_executions_total',
    'Total workflow executions',
    ['status']
)

# Use in your code
workflow_executions.labels(status='success').inc()
```

### Set Up Alerts

See `MONITORING_GUIDE.md` for alert configuration.

### Add More Dashboards

Import community dashboards from https://grafana.com/grafana/dashboards/

Popular ones:
- **1860** - Node Exporter Full
- **6417** - Kubernetes Cluster Monitoring
- **12230** - FastAPI Observability

To import:
1. Dashboards → New → Import
2. Enter dashboard ID (e.g., 1860)
3. Select Prometheus data source
4. Click Import

---

## Useful Commands

```bash
# View monitoring pods
kubectl get pods -n monitoring

# View monitoring services
kubectl get svc -n monitoring

# Access Grafana
kubectl port-forward -n monitoring svc/prometheus-grafana 3001:80

# Access Prometheus
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090

# Check metrics from backend
kubectl port-forward -n flowpilot-dev svc/backend 8000:8000
curl http://localhost:8000/metrics

# Restart monitoring
helm upgrade prometheus prometheus-community/kube-prometheus-stack \
  -f devops/helm/prometheus-values.yaml \
  --namespace monitoring

# Uninstall monitoring
helm uninstall prometheus -n monitoring
kubectl delete namespace monitoring
```

---

## Summary

✅ **Installed:** Prometheus + Grafana  
✅ **Instrumented:** FastAPI backend with metrics  
✅ **Available:** HTTP metrics, K8s metrics, system metrics  
✅ **Access:** Grafana dashboards at http://localhost:3001  

**Total time:** 15 minutes  
**Difficulty:** Easy  

**For detailed guide, see:** `MONITORING_GUIDE.md`  
**For Helm conversion, see:** `HELM_GUIDE.md`

---

🎉 **You now have full observability into your FlowPilot application!**
