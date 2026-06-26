# Monitoring Stack Installation Status

## ✅ Current Status: FULLY OPERATIONAL

All monitoring components are successfully deployed and running.

### Deployed Components

| Component | Status | Pods Ready | Notes |
|-----------|--------|------------|-------|
| Grafana | ✅ Running | 3/3 | Ready for dashboards |
| Prometheus | ✅ Running | 2/2 | Collecting metrics |
| Alertmanager | ✅ Running | 2/2 | Alert routing configured |
| Kube State Metrics | ✅ Running | 1/1 | K8s object metrics |
| Node Exporter | ✅ Running | 1/1 | Node-level metrics |
| Prometheus Operator | ✅ Running | 1/1 | Managing Prometheus CRDs |

## 🔧 Running the Setup Script

The `setup-monitoring.sh` script has been **updated** to handle both fresh installations and upgrades.

### What It Does Now

1. **Checks for existing installation**: Uses `helm list` to detect if "prometheus" release exists
2. **Smart installation**:
   - If release exists → runs `helm upgrade`
   - If new → runs `helm install`
3. **Uses correct values file**: Loads from `../helm/prometheus-values.yaml`
4. **Waits for readiness**: Checks that all pods are ready before completing

### Running the Script

```bash
cd /home/baopq13/fsoft/Projects/flowpilot-copy/devops/monitoring
./setup-monitoring.sh
```

**Expected behavior:**
- Will detect the existing "prometheus" release
- Will run `helm upgrade` instead of `helm install`
- Should complete successfully in ~5 minutes
- All pods should remain healthy

## 🐛 Issue That Was Fixed

### Problem
Grafana was crashing with error:
```
Datasource provisioning error: datasource.yaml config is invalid. 
Only one datasource per organization can be marked as default
```

### Root Cause
- The `kube-prometheus-stack` Helm chart automatically creates a Prometheus datasource
- Our `prometheus-values.yaml` was also defining a Prometheus datasource
- Both were marked as `isDefault: true`, causing a conflict

### Solution
Removed the duplicate datasource definition from `prometheus-values.yaml`:
```yaml
# Before (WRONG - caused conflict):
datasources:
  datasources.yaml:
    apiVersion: 1
    datasources:
    - name: Prometheus
      type: prometheus
      isDefault: true  # ❌ Conflicted with chart's datasource
      ...

# After (CORRECT):
# Note: Prometheus datasource is automatically configured by the chart
# No need to manually define it
```

## 📊 Accessing the Services

### Grafana (Dashboards)
```bash
kubectl port-forward -n monitoring svc/prometheus-grafana 3001:80
```
- **URL**: http://localhost:3001
- **Username**: `admin`
- **Password**: `admin123`

### Prometheus (Metrics)
```bash
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090
```
- **URL**: http://localhost:9090

### Alertmanager (Alerts)
```bash
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-alertmanager 9093:9093
```
- **URL**: http://localhost:9093

## 🎯 Verification Steps

### 1. Check Pod Status
```bash
kubectl get pods -n monitoring
```
All pods should show `Running` status with ready containers (e.g., `3/3`, `2/2`, `1/1`).

### 2. Check Services
```bash
kubectl get svc -n monitoring
```

### 3. Check Helm Release
```bash
helm list -n monitoring
```
Should show status as `deployed`.

### 4. Test Grafana Login
1. Port-forward Grafana: `kubectl port-forward -n monitoring svc/prometheus-grafana 3001:80`
2. Open http://localhost:3001
3. Login with admin/admin123
4. Should see Grafana home page with pre-installed dashboards

## 📝 Configuration Files

- **Helm Values**: `/home/baopq13/fsoft/Projects/flowpilot-copy/devops/helm/prometheus-values.yaml`
- **Setup Script**: `/home/baopq13/fsoft/Projects/flowpilot-copy/devops/monitoring/setup-monitoring.sh`
- **Alert Rules**: `/home/baopq13/fsoft/Projects/flowpilot-copy/devops/monitoring/prometheus-rules.yaml` (if exists)
- **Dashboard**: `/home/baopq13/fsoft/Projects/flowpilot-copy/devops/monitoring/grafana-dashboard-flowpilot.json` (if exists)

## 🔄 Re-running the Script

Yes, you can safely run `./setup-monitoring.sh` again! It will:
1. Detect the existing installation
2. Upgrade with the latest configuration
3. Wait for all components to be ready
4. Display access instructions

The script is now **idempotent** - safe to run multiple times.

## 🚀 Next Steps

1. **Access Grafana** and explore the pre-installed Kubernetes dashboards
2. **Create FlowPilot-specific dashboards** for your application metrics
3. **Configure alert channels** in Alertmanager (Slack, email, etc.)
4. **Add custom Prometheus rules** in `prometheus-rules.yaml`
5. **Monitor FlowPilot metrics** once the app is deployed to K8s

---

*Last Updated: 2026-06-10*
*Status: ✅ Operational*
