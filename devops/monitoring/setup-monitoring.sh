#!/bin/bash
set -e

echo "🔧 Setting up Prometheus + Grafana monitoring for FlowPilot..."

# Check prerequisites
if ! command -v helm &> /dev/null; then
    echo "❌ Helm not found. Please install helm first."
    exit 1
fi

if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl not found. Please install kubectl first."
    exit 1
fi

# Add Helm repo
echo "📚 Adding Prometheus Helm repository..."
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Create namespace
echo "🏗️  Creating monitoring namespace..."
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -

# Check if values file exists
VALUES_FILE="$(dirname "$0")/../helm/prometheus-values.yaml"
if [ ! -f "$VALUES_FILE" ]; then
    echo "⚠️  prometheus-values.yaml not found. Using default values."
    VALUES_ARG=""
else
    VALUES_ARG="-f $VALUES_FILE"
fi

# Install or upgrade Prometheus stack
echo "📦 Installing/Upgrading Prometheus + Grafana (this may take 5-10 minutes)..."
if helm list -n monitoring | grep -q "^prometheus"; then
    echo "   Existing release found. Upgrading..."
    helm upgrade prometheus prometheus-community/kube-prometheus-stack \
      $VALUES_ARG \
      --namespace monitoring \
      --wait \
      --timeout 10m || {
        echo "❌ Upgrade failed. Check the logs above."
        exit 1
      }
else
    echo "   No existing release. Installing fresh..."
    helm install prometheus prometheus-community/kube-prometheus-stack \
      $VALUES_ARG \
      --namespace monitoring \
      --wait \
      --timeout 10m || {
        echo "❌ Installation failed. Check the logs above."
        exit 1
      }
fi

# Wait for pods to be ready
echo "⏳ Waiting for all pods to be ready..."
kubectl wait --for=condition=ready pod \
  -l app.kubernetes.io/name=grafana \
  -n monitoring \
  --timeout=300s

kubectl wait --for=condition=ready pod \
  -l app.kubernetes.io/name=prometheus \
  -n monitoring \
  --timeout=300s

# Apply alert rules if they exist
ALERT_RULES="$(dirname "$0")/prometheus-rules.yaml"
if [ -f "$ALERT_RULES" ]; then
    echo "⚠️  Setting up alert rules..."
    kubectl apply -f "$ALERT_RULES"
fi

# Import Grafana dashboards if they exist
DASHBOARD_FILE="$(dirname "$0")/grafana-dashboard-flowpilot.json"
if [ -f "$DASHBOARD_FILE" ]; then
    echo "📊 Importing Grafana dashboards..."
    kubectl create configmap grafana-dashboard-flowpilot \
      --from-file="$DASHBOARD_FILE" \
      -n monitoring \
      --dry-run=client -o yaml | kubectl apply -f -

    kubectl label configmap grafana-dashboard-flowpilot \
      grafana_dashboard=1 \
      -n monitoring \
      --overwrite
fi

# Get Grafana password
echo "🔐 Retrieving Grafana credentials..."
GRAFANA_PASSWORD=$(kubectl get secret -n monitoring prometheus-grafana \
  -o jsonpath="{.data.admin-password}" | base64 --decode)

# Get service endpoints
GRAFANA_SVC=$(kubectl get svc -n monitoring prometheus-grafana -o jsonpath='{.spec.type}')
PROM_SVC=$(kubectl get svc -n monitoring prometheus-kube-prometheus-prometheus -o jsonpath='{.spec.type}')

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Monitoring stack installed successfully!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 GRAFANA (Dashboards & Visualization)"
echo "   Access: kubectl port-forward -n monitoring svc/prometheus-grafana 3001:80"
echo "   URL:    http://localhost:3001"
echo "   User:   admin"
echo "   Pass:   $GRAFANA_PASSWORD"
echo ""
echo "📈 PROMETHEUS (Metrics & Queries)"
echo "   Access: kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090"
echo "   URL:    http://localhost:9090"
echo ""
echo "📋 QUICK COMMANDS"
echo "   View all monitoring pods:"
echo "   $ kubectl get pods -n monitoring"
echo ""
echo "   View monitoring services:"
echo "   $ kubectl get svc -n monitoring"
echo ""
echo "   Access both services:"
echo "   $ kubectl port-forward -n monitoring svc/prometheus-grafana 3001:80 &"
echo "   $ kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090 &"
echo ""
echo "🎯 NEXT STEPS"
echo "   1. Port-forward Grafana (see above)"
echo "   2. Open http://localhost:3001 and login"
echo "   3. Go to Dashboards → Browse"
echo "   4. Explore pre-installed Kubernetes dashboards"
echo "   5. Import FlowPilot dashboard (if created)"
echo ""
echo "📖 Full guide: ~/fsoft/Projects/flowpilot-copy/MONITORING_GUIDE.md"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
