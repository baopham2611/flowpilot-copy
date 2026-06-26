# Deploying FlowPilot with Metrics (Complete Guide)

## What Changed & Why This Matters

### Code Changes Made
✅ Added Prometheus metrics instrumentation to backend
✅ Modified files:
- `backend/requirements.txt` - Added prometheus libraries
- `backend/app/main.py` - Added /metrics endpoint
- `backend/app/core/metrics.py` - NEW - Metric definitions
- `backend/app/services/engine.py` - Added metric tracking

### Current State
⚠️ **Your running pods have the new code (image: flowpilot-backend:v2)**
⚠️ **But your deployment YAML still references old image (flowpilot-backend:local)**
⚠️ **If you restart/redeploy, you'll lose the metrics!**

## 🔧 Option 1: Quick Fix (Rebuild with :local tag)

This makes your current setup work with the standard deployment process.

### Step 1: Rebuild Images with :local Tag
```bash
cd /home/baopq13/fsoft/Projects/flowpilot-copy

# Rebuild backend with :local tag (includes metrics)
docker build -t flowpilot-backend:local ./backend

# Rebuild worker with :local tag (same image, includes metrics)
docker build -t flowpilot-worker:local ./backend
```

### Step 2: Load into Minikube
```bash
minikube image load flowpilot-backend:local
minikube image load flowpilot-worker:local
```

### Step 3: Restart Deployments
```bash
kubectl rollout restart deployment -n flowpilot-dev backend worker
```

### Step 4: Verify Metrics Endpoint
```bash
kubectl port-forward -n flowpilot-dev svc/backend 8001:8000 &
sleep 3
curl http://localhost:8001/metrics | grep http_requests_total
pkill -f "port-forward.*backend"
```

**Expected output:**
```
http_requests_total{handler="/api/v1/health",method="GET",status="2xx"} 10.0
http_requests_total{handler="/metrics",method="GET",status="2xx"} 1.0
```

✅ **Now when you follow START_HERE.md, metrics will be included!**

---

## 🎯 Option 2: Automated Deployment Script (Recommended)

Create a script that always rebuilds and deploys with latest code.

### Create Deployment Script

```bash
cat > /home/baopq13/fsoft/Projects/flowpilot-copy/devops/k8s/local/deploy.sh << 'EOF'
#!/bin/bash
set -e

echo "🚀 Deploying FlowPilot to Kubernetes with Metrics"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Navigate to project root
cd "$(dirname "$0")/../../.."

echo ""
echo "📦 Step 1/5: Building Docker images..."
docker build -t flowpilot-backend:local ./backend
docker build -t flowpilot-frontend:local ./frontend

echo ""
echo "📤 Step 2/5: Loading images into minikube..."
minikube image load flowpilot-backend:local
minikube image load flowpilot-frontend:local

echo ""
echo "⚙️  Step 3/5: Applying base configuration..."
kubectl apply -f devops/k8s/local/base/

echo ""
echo "🚀 Step 4/5: Deploying applications..."
kubectl apply -f devops/k8s/local/apps/

echo ""
echo "⏳ Step 5/5: Waiting for pods to be ready..."
kubectl wait --for=condition=ready pod -l app=backend -n flowpilot-dev --timeout=120s
kubectl wait --for=condition=ready pod -l app=worker -n flowpilot-dev --timeout=120s
kubectl wait --for=condition=ready pod -l app=frontend -n flowpilot-dev --timeout=120s

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Deployment complete!"
echo ""
echo "📊 Verify metrics endpoint:"
echo "   kubectl port-forward -n flowpilot-dev svc/backend 8001:8000"
echo "   curl http://localhost:8001/metrics | grep flowpilot_"
echo ""
echo "🌐 Access your application:"
echo "   Frontend: kubectl port-forward -n flowpilot-dev svc/frontend 3000:3000"
echo "   Backend:  kubectl port-forward -n flowpilot-dev svc/backend 8000:8000"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
EOF

chmod +x /home/baopq13/fsoft/Projects/flowpilot-copy/devops/k8s/local/deploy.sh
```

### Usage
```bash
# Deploy everything (with metrics)
cd /home/baopq13/fsoft/Projects/flowpilot-copy
./devops/k8s/local/deploy.sh
```

---

## 📊 Setting Up Monitoring (Complete Flow)

### Step 1: Deploy FlowPilot (with metrics)
```bash
cd /home/baopq13/fsoft/Projects/flowpilot-copy

# Option A: Use deployment script
./devops/k8s/local/deploy.sh

# OR Option B: Manual (follow Option 1 above)
```

### Step 2: Deploy Prometheus + Grafana
```bash
cd /home/baopq13/fsoft/Projects/flowpilot-copy/devops/monitoring

# Run setup script
./setup-monitoring.sh
```

**Expected output:**
```
✅ Monitoring stack installed successfully!
```

**Note:** The script will:
- Detect if monitoring is already installed (upgrade mode)
- Install fresh if not installed
- Configure Prometheus to scrape FlowPilot metrics
- Set up Grafana with Prometheus datasource

### Step 3: Verify Monitoring is Working

```bash
# Check all monitoring pods are running
kubectl get pods -n monitoring

# Expected:
# prometheus-grafana-xxx                      3/3     Running
# prometheus-kube-prometheus-prometheus-0      2/2     Running
# alertmanager-xxx                             2/2     Running
# (and more...)
```

### Step 4: Access Grafana

```bash
# Port-forward Grafana
kubectl port-forward -n monitoring svc/prometheus-grafana 3001:80

# Get password (already set to admin123 in values)
echo "Password: admin123"
```

**Open:** http://localhost:3001
**Login:** admin / admin123

### Step 5: Create Your First Dashboard

In Grafana:

1. **Click** "+ Create" → "Dashboard"
2. **Add** a new panel
3. **Enter query:**
   ```promql
   rate(http_requests_total[5m])
   ```
4. **Panel title:** "API Request Rate"
5. **Save dashboard**

### Step 6: Test Metrics

```bash
# Execute some workflows in FlowPilot UI
# Then check metrics in Prometheus:

kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090

# Open http://localhost:9090/graph
# Query: flowpilot_workflow_executions_total
```

---

## 🔄 Full Restart Procedure (Turn Off and On)

When you restart everything, follow this order:

### Shutdown
```bash
# Stop FlowPilot
kubectl delete -f devops/k8s/local/apps/

# Stop Monitoring (optional - can stay running)
# helm uninstall prometheus -n monitoring
```

### Startup
```bash
cd /home/baopq13/fsoft/Projects/flowpilot-copy

# 1. Deploy FlowPilot (includes metrics)
./devops/k8s/local/deploy.sh

# 2. Setup monitoring (if stopped)
./devops/monitoring/setup-monitoring.sh

# 3. Verify everything
kubectl get pods -n flowpilot-dev
kubectl get pods -n monitoring
```

---

## 📝 What Each File Does

### Code Files (Already Updated)
- ✅ `backend/requirements.txt` - Prometheus libs installed
- ✅ `backend/app/main.py` - /metrics endpoint exposed
- ✅ `backend/app/core/metrics.py` - Metric definitions
- ✅ `backend/app/services/engine.py` - Metrics tracked

### Deployment Files (No changes needed)
- `devops/k8s/local/base/secrets.yaml` - Already has correct API keys
- `devops/k8s/local/apps/backend.yaml` - Uses flowpilot-backend:local
- `devops/k8s/local/apps/worker.yaml` - Uses flowpilot-backend:local

### Monitoring Files
- `devops/helm/prometheus-values.yaml` - Prometheus config (already fixed)
- `devops/monitoring/setup-monitoring.sh` - Install script (already fixed)
- `devops/monitoring/METRICS_GUIDE.md` - Usage documentation

---

## ✅ Verification Checklist

After deployment, verify:

### 1. FlowPilot Running
```bash
kubectl get pods -n flowpilot-dev
# All should be Running
```

### 2. Metrics Endpoint Works
```bash
kubectl port-forward -n flowpilot-dev svc/backend 8001:8000 &
curl -s http://localhost:8001/metrics | grep http_requests_total
pkill -f "port-forward.*backend"
```

### 3. Monitoring Running
```bash
kubectl get pods -n monitoring
# All should be Running
```

### 4. Prometheus Scraping
```bash
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090 &
# Open http://localhost:9090/targets
# Look for "flowpilot-backend" - should be UP
pkill -f "port-forward.*prometheus"
```

### 5. Grafana Accessible
```bash
kubectl port-forward -n monitoring svc/prometheus-grafana 3001:80 &
# Open http://localhost:3001
# Login: admin / admin123
pkill -f "port-forward.*grafana"
```

---

## 🚨 Troubleshooting

### Metrics Endpoint Returns 404
**Problem:** Old image without metrics code
**Solution:** Rebuild and reload image (see Option 1)

### Prometheus Target Shows DOWN
**Problem:** Backend pods don't have app=backend label
**Solution:** 
```bash
kubectl get pods -n flowpilot-dev -L app
# Verify backend pods have app=backend label
# If not, redeploy: kubectl apply -f devops/k8s/local/apps/backend.yaml
```

### FlowPilot Metrics Don't Appear
**Problem:** No workflows executed yet (metrics are lazy-initialized)
**Solution:** 
1. Run a few workflows in the UI
2. Wait 15 seconds (scrape interval)
3. Query again: `flowpilot_workflow_executions_total`

### Monitoring Setup Fails
**Problem:** Helm timeout during install/upgrade
**Solution:** Pods are likely running fine, just check:
```bash
kubectl get pods -n monitoring
# If all Running, it's working despite the "failed" status
```

---

## 📚 Related Documentation

- **Metrics Guide:** `/devops/monitoring/METRICS_GUIDE.md`
- **Monitoring Status:** `/devops/monitoring/INSTALLATION_STATUS.md`
- **Quick Start:** `/START_HERE.md`
- **Prometheus Values:** `/devops/helm/prometheus-values.yaml`

---

## 💡 Best Practices

### Development Workflow
1. Make code changes
2. Run `./devops/k8s/local/deploy.sh`
3. Test in browser
4. Check metrics in Grafana

### Production Workflow
1. Tag images with version: `docker build -t flowpilot-backend:v1.2.3`
2. Push to container registry
3. Update deployment YAML with new tag
4. Apply: `kubectl apply -f devops/k8s/production/`

### Monitoring Workflow
1. Deploy app first
2. Setup monitoring second
3. Create Grafana dashboards
4. Set up alerts in Alertmanager

---

**Last Updated:** 2026-06-10
**Status:** ✅ Fully Documented & Tested
