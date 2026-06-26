# 🚀 FlowPilot Local Setup - Start Here!

**Follow this guide step-by-step to get FlowPilot running on your machine.**

---

## 📋 Prerequisites

You need:
- **Docker Desktop** installed and running
- That's it! (Other tools will be installed automatically)

**Check Docker:**
```bash
docker ps
# Should show running containers or just table headers (no error)
```

---

## 🎯 Choose Your Path

### Path A: Quick Start (5 minutes) ⚡
**Best for:** Just want to code, don't care about infrastructure

### Path B: Full Stack (30 minutes) 🏗️
**Best for:** Want to learn Terraform, Ansible, Kubernetes

---

# 🏃 Path A: Quick Start

## Step 1: Start Everything

```bash
cd ~/fsoft/Projects/flowpilot-copy

# Start all services
make docker-up
```

**Wait 30 seconds**, then check:
```bash
docker ps
```

You should see 5 containers: `postgres`, `redis`, `backend`, `worker`, `frontend`

## Step 2: Access the Application

Open in your browser:
- **Frontend:** http://localhost:3000
- **Backend API Docs:** http://localhost:8000/api/docs

## Step 3: Create Your First Workflow

1. Go to http://localhost:3000
2. Click "Register" and create an account
3. Create a new workflow
4. Add nodes and connect them
5. Click "Execute" and see results!

## Step 4: Stop When Done

```bash
make docker-down
```

**✅ Done! You're running FlowPilot!**

---

# 🏗️ Path B: Full Stack (Learn Infrastructure)

Follow these steps **in exact order**:

## Phase 1: Install Tools (5 minutes)

### Step 1.1: Run Ansible Playbook

```bash
cd ~/fsoft/Projects/flowpilot-copy/infra/ansible

# Install kubectl, minikube, helm
ansible-playbook playbooks/local-setup-simple.yml

# Reload your shell
source ~/.bashrc  # or: source ~/.zshrc if you use zsh
```

**Verify tools installed:**
```bash
kubectl version --client
minikube version
helm version
```

All should show version numbers (no errors).

---

## Phase 2: Create Infrastructure with Terraform (5 minutes)

### Step 2.1: Initialize Terraform

```bash
cd ~/fsoft/Projects/flowpilot-copy/infra/terraform

# Initialize
terraform init
```

**Expected:** "Terraform has been successfully initialized!"

### Step 2.2: Review What Will Be Created

```bash
terraform plan
```

**Expected:** Shows it will create:
- `flowpilot-dev` namespace
- `monitoring` namespace  
- Minikube cluster configuration

### Step 2.3: Create Infrastructure

```bash
terraform apply
```

Type **`yes`** when prompted.

**Expected:** 
```
Apply complete! Resources: 4 added, 0 changed, 0 destroyed.
```

**Verify:**
```bash
kubectl get ns
```

You should see `flowpilot-dev` and `monitoring` namespaces.

### Step 2.4: Set Default Namespace

```bash
kubectl config set-context --current --namespace=flowpilot-dev
```

---

## Phase 3: Deploy Applications to Kubernetes (10 minutes)

### Step 3.1: Build Docker Images

```bash
cd ~/fsoft/Projects/flowpilot-copy

# Build backend
docker build -t flowpilot-backend:local ./backend

# Build frontend (with memory fix)
docker build -t flowpilot-frontend:local ./frontend
```

**Wait for builds to complete** (~2-3 minutes each).

### Step 3.2: Load Images into Minikube

```bash
# Load backend image
minikube image load flowpilot-backend:local

# Load frontend image
minikube image load flowpilot-frontend:local
```

**Wait for each to complete** (~30 seconds each).

### Step 3.3: Deploy Base Configuration

```bash
# Deploy namespaces, configmaps, secrets
kubectl apply -f devops/k8s/local/base/
```

**Expected:** 
```
configmap/flowpilot-config created
namespace/flowpilot-dev configured
secret/flowpilot-secrets created
```

### Step 3.4: Deploy Applications

```bash
# Deploy postgres, redis, backend, worker, frontend
kubectl apply -f devops/k8s/local/apps/
```

**Expected:**
```
deployment.apps/backend created
service/backend created
deployment.apps/frontend created
service/frontend created
statefulset.apps/postgres created
service/postgres created
statefulset.apps/redis created
service/redis created
deployment.apps/worker created
```

### Step 3.5: Wait for Pods to Start

```bash
# Watch pods starting (press Ctrl+C when all are Running)
kubectl get pods -w
```

**Wait until you see all pods with `1/1 Running`:**
```
NAME                        READY   STATUS    RESTARTS   AGE
backend-xxx-yyy             1/1     Running   0          2m
backend-xxx-zzz             1/1     Running   0          2m
frontend-xxx-yyy            1/1     Running   0          2m
postgres-0                  1/1     Running   0          2m
redis-0                     1/1     Running   0          2m
worker-xxx-yyy              1/1     Running   0          2m
worker-xxx-zzz              1/1     Running   0          2m
```

**This should take 30-60 seconds.** Press `Ctrl+C` when all are running.

---

## Phase 4: Access Your Application (2 minutes)

### Step 4.1: Port Forward Services

Open a **new terminal window** and run:

```bash
cd ~/fsoft/Projects/flowpilot-copy

# Forward backend (API)
kubectl port-forward svc/backend 8000:8000 &

# Forward frontend (UI) - note: service routes port 80 to 3000
kubectl port-forward -n flowpilot-dev svc/frontend 3000:80 &
```

**Keep this terminal open** to maintain port forwarding.

### Step 4.2: Access in Browser

Open these URLs:
- **Frontend:** http://localhost:3000
- **Backend API Docs:** http://localhost:8000/api/docs

---

## Phase 5: Verify Everything Works

### Check Backend Health

```bash
curl http://localhost:8000/api/v1/health
```

**Expected:** `{"status":"healthy",...}`

### Check Logs

```bash
# View backend logs
kubectl logs -l app=backend --tail=20

# View frontend logs
kubectl logs -l app=frontend --tail=20

# View worker logs
kubectl logs -l app=worker --tail=20
```

All should show successful startup messages.

### Create Test Workflow

1. Go to http://localhost:3000
2. Click "Register" and create an account
3. Create a new workflow
4. Add nodes and connect them
5. Click "Execute"
6. View results!

---

## 🎉 Success! You're Running FlowPilot on Kubernetes!

**What you learned:**
- ✅ Terraform (infrastructure as code)
- ✅ Ansible (configuration automation)
- ✅ Kubernetes (container orchestration)
- ✅ Docker (containerization)

---

## 🛠️ Daily Development Workflow

### Morning: Start Everything

```bash
# Check if Minikube is running
minikube status

# If stopped, start it
minikube start

# Check pods
kubectl get pods
```

If pods are not running, redeploy:
```bash
cd ~/fsoft/Projects/flowpilot-copy
make local-k8s-deploy
```

### During Development

**View logs in real-time:**
```bash
# Backend logs
kubectl logs -f -l app=backend

# Worker logs
kubectl logs -f -l app=worker

# Frontend logs
kubectl logs -f -l app=frontend
```

**Restart after code changes:**
```bash
# 1. Rebuild the image
docker build -t flowpilot-backend:local ./backend

# 2. Load into Minikube
minikube image load flowpilot-backend:local

# 3. Restart deployment
kubectl rollout restart deployment/backend

# 4. Wait for rollout
kubectl rollout status deployment/backend
```

**Quick restart (no code changes):**
```bash
kubectl rollout restart deployment/backend
kubectl rollout restart deployment/worker
kubectl rollout restart deployment/frontend
```

### Evening: Stop Everything

```bash
# Stop Minikube (keeps all data)
minikube stop

# OR: Delete everything (destroys all data)
minikube delete
```

---

## 🐛 Troubleshooting

### Issue: Frontend CrashLoopBackOff

**Symptom:** Frontend pod keeps restarting

**Check logs:**
```bash
kubectl logs -l app=frontend --tail=50
```

**If you see "SIGKILL" or memory errors:**

The frontend deployment has been fixed with proper memory limits (512Mi). If you still see crashes:

```bash
# Verify the fix is applied
kubectl get deployment frontend -o yaml | grep -A 5 resources

# Should show:
#   limits:
#     memory: 512Mi
#   requests:
#     memory: 256Mi
```

If not, reapply:
```bash
kubectl apply -f devops/k8s/local/apps/frontend.yaml
kubectl rollout status deployment/frontend
```

### Issue: Pods Stuck in "Pending"

**Check events:**
```bash
kubectl describe pod <pod-name>
```

**Common causes:**

1. **Not enough resources:**
```bash
# Restart Minikube with more resources
minikube delete
minikube start --driver=docker --cpus=4 --memory=8192
# Then redeploy from Phase 3
```

2. **PersistentVolume issues (postgres):**
```bash
# Check PVCs
kubectl get pvc

# Delete and recreate if stuck
kubectl delete -f devops/k8s/local/apps/postgres.yaml
kubectl apply -f devops/k8s/local/apps/postgres.yaml
```

### Issue: ImagePullBackOff

**Cause:** Images not loaded into Minikube

**Fix:**
```bash
cd ~/fsoft/Projects/flowpilot-copy

# Rebuild images
docker build -t flowpilot-backend:local ./backend
docker build -t flowpilot-frontend:local ./frontend

# Load into Minikube
minikube image load flowpilot-backend:local
minikube image load flowpilot-frontend:local

# Restart deployments
kubectl rollout restart deployment/backend
kubectl rollout restart deployment/frontend
kubectl rollout restart deployment/worker
```

### Issue: Database Connection Errors

**Check if postgres is ready:**
```bash
kubectl logs statefulset/postgres
```

**Wait for:** "database system is ready to accept connections"

**If postgres won't start:**
```bash
# Check PVC status
kubectl get pvc

# Delete and recreate postgres
kubectl delete -f devops/k8s/local/apps/postgres.yaml
kubectl apply -f devops/k8s/local/apps/postgres.yaml

# Wait for it
kubectl wait --for=condition=ready pod -l app=postgres --timeout=120s
```

### Issue: Terraform Apply Fails

**If namespace already exists:**

This is normal! Terraform will show:
```
namespace/flowpilot-dev configured (with warning)
```

The warning about "missing annotation" is safe to ignore.

**If you need to start fresh:**
```bash
cd ~/fsoft/Projects/flowpilot-copy/infra/terraform
terraform destroy
terraform apply
```

### Issue: Can't Access Services

**Problem:** Port forwarding not working

**Fix:**
```bash
# Kill existing forwards
pkill -f "kubectl port-forward"

# Wait a moment
sleep 2

# Start fresh
kubectl port-forward svc/backend 8000:8000 &
kubectl port-forward svc/frontend 3000:80 &

# Verify they're running
jobs
```

**Alternative - Use Minikube service:**
```bash
# Get service URLs
minikube service backend -n flowpilot-dev --url
minikube service frontend -n flowpilot-dev --url

# Open in browser
minikube service frontend -n flowpilot-dev
```

### Issue: Minikube Won't Start

**Complete reset:**
```bash
# Delete everything
minikube delete

# Remove Docker volumes
docker system prune -a --volumes

# Start fresh
minikube start --driver=docker --cpus=4 --memory=8192

# Enable addons
minikube addons enable ingress
minikube addons enable metrics-server

# Verify
minikube status
```

---

## 📊 Useful Commands

### Quick Status Check

```bash
# All-in-one status
make local-status

# Or manually:
kubectl get pods
kubectl get svc
kubectl get pvc
minikube status
```

### Kubernetes Basics

```bash
# View all resources
kubectl get all

# View specific resources
kubectl get pods
kubectl get svc
kubectl get pvc
kubectl get deployments

# Describe (detailed info + events)
kubectl describe pod <pod-name>
kubectl describe deployment <deployment-name>

# View logs
kubectl logs <pod-name>
kubectl logs -f <pod-name>                    # Follow logs
kubectl logs -l app=backend                   # All backend pods
kubectl logs -l app=backend --tail=50         # Last 50 lines

# Execute commands in pod
kubectl exec -it <pod-name> -- bash
kubectl exec -it <pod-name> -- python manage.py shell

# Delete and recreate pod
kubectl delete pod <pod-name>

# Restart deployment (graceful)
kubectl rollout restart deployment/<name>
kubectl rollout status deployment/<name>

# Scale replicas
kubectl scale deployment/backend --replicas=3
```

### Minikube Commands

```bash
# Status
minikube status

# Start/Stop
minikube start
minikube stop

# Dashboard (opens in browser)
minikube dashboard

# SSH into node
minikube ssh

# View cluster IP
minikube ip

# List all services with URLs
minikube service list

# Open service in browser
minikube service <service-name> -n flowpilot-dev

# Delete cluster
minikube delete

# View resource usage
minikube ssh "docker ps --format 'table {{.Names}}\t{{.CPUPerc}}\t{{.MemUsage}}'"
```

### Docker Commands

```bash
# View containers
docker ps
docker ps -a

# View images
docker images

# Build image
docker build -t <name>:<tag> <path>

# View logs
docker logs <container-name>

# Remove unused images
docker image prune

# Remove everything (careful!)
docker system prune -a --volumes
```

### Terraform Commands

```bash
cd ~/fsoft/Projects/flowpilot-copy/infra/terraform

# Initialize
terraform init

# Preview changes
terraform plan

# Apply changes
terraform apply

# Destroy infrastructure
terraform destroy

# Show current state
terraform show

# Format code
terraform fmt
```

### Make Commands (Shortcuts)

```bash
# Docker Compose mode
make docker-up          # Start everything
make docker-down        # Stop everything
make docker-logs        # View logs

# Kubernetes mode
make local-k8s-start    # Start Minikube
make local-k8s-deploy   # Build + Deploy everything
make local-k8s-forward  # Port forward all services
make local-k8s-stop     # Stop Minikube
make local-k8s-clean    # Delete cluster

# Monitoring
make local-status       # Check status
make local-resources    # View resource usage
```

---

## 📚 Next Steps

### This Week

1. ✅ Complete this guide
2. Explore Kubernetes dashboard: `minikube dashboard`
3. View logs from different pods
4. Make code changes and redeploy
5. Create workflows in the UI
6. Try scaling: `kubectl scale deployment/backend --replicas=3`

### Next Week

1. Study Terraform config: `infra/terraform/main.tf`
2. Study Kubernetes manifests: `devops/k8s/local/`
3. Read about Kubernetes concepts:
   - Pods (smallest deployable unit)
   - Services (networking)
   - Deployments (replica management)
   - StatefulSets (for databases)
   - ConfigMaps & Secrets (configuration)
4. Experiment with resource limits
5. Add health checks to your code

### Advanced Topics

1. **Monitoring:** Set up Prometheus + Grafana
2. **Helm:** Convert manifests to Helm charts
3. **CI/CD:** Set up GitHub Actions pipeline
4. **Cloud:** Deploy to AWS EKS or GCP GKE
5. **Service Mesh:** Explore Istio or Linkerd

---

## 🆘 Getting Help

### Debug Checklist

When something goes wrong, run through this:

```bash
# 1. Check Minikube
minikube status

# 2. Check namespace
kubectl config view --minify | grep namespace

# 3. Check pods
kubectl get pods

# 4. Check services
kubectl get svc

# 5. Check events (recent errors)
kubectl get events --sort-by='.lastTimestamp' | tail -20

# 6. Check specific pod
kubectl describe pod <pod-name>
kubectl logs <pod-name> --tail=100
```

### Common Commands Reference

```bash
# Quick status
make local-status

# View all logs
kubectl logs -l app=backend --tail=50
kubectl logs -l app=worker --tail=50
kubectl logs -l app=frontend --tail=50

# Restart everything
kubectl rollout restart deployment/backend
kubectl rollout restart deployment/worker
kubectl rollout restart deployment/frontend

# Reset Minikube
minikube delete
cd ~/fsoft/Projects/flowpilot-copy/infra/terraform
terraform apply
cd ~/fsoft/Projects/flowpilot-copy
make local-k8s-deploy
```

### Where to Find Logs

- **Minikube logs:** `minikube logs`
- **Pod logs:** `kubectl logs <pod-name>`
- **Docker logs:** `docker logs <container-name>`
- **Terraform state:** `infra/terraform/terraform.tfstate`
- **Kubernetes events:** `kubectl get events`

---

## ✅ Checklist

### Path A (Quick Start):
- [ ] Docker Desktop running (`docker ps` works)
- [ ] Run `make docker-up` from project root
- [ ] Wait 30 seconds
- [ ] Open http://localhost:3000
- [ ] Create account and workflow
- [ ] Execute workflow
- [ ] Success! 🎉

### Path B (Full Stack):
- [ ] Install tools via Ansible (`playbooks/local-setup-simple.yml`)
- [ ] Verify: `kubectl version`, `minikube version`, `helm version`
- [ ] Create infrastructure with Terraform (`terraform apply`)
- [ ] Verify namespaces: `kubectl get ns`
- [ ] Set default namespace: `kubectl config set-context --current --namespace=flowpilot-dev`
- [ ] Build images: `docker build -t flowpilot-backend:local ./backend`
- [ ] Build images: `docker build -t flowpilot-frontend:local ./frontend`
- [ ] Load images: `minikube image load flowpilot-backend:local`
- [ ] Load images: `minikube image load flowpilot-frontend:local`
- [ ] Deploy base: `kubectl apply -f devops/k8s/local/base/`
- [ ] Deploy apps: `kubectl apply -f devops/k8s/local/apps/`
- [ ] Wait for pods: `kubectl get pods -w` (all 1/1 Running)
- [ ] Port forward: `kubectl port-forward svc/backend 8000:8000 &`
- [ ] Port forward: `kubectl port-forward svc/frontend 3000:80 &`
- [ ] Access http://localhost:3000
- [ ] Create account and workflow
- [ ] Execute workflow
- [ ] Success! 🎉

---

## 🎓 Key Differences: Path A vs Path B

| Aspect | Path A (Docker Compose) | Path B (Kubernetes) |
|--------|------------------------|---------------------|
| **Complexity** | Simple | Production-like |
| **Setup Time** | 5 minutes | 30 minutes |
| **Commands** | `make docker-up/down` | `kubectl`, `minikube` |
| **Scaling** | Limited | Easy (`kubectl scale`) |
| **Monitoring** | Docker logs | K8s dashboard, metrics |
| **Resource Usage** | Lower | Higher (needs ~4GB RAM) |
| **Learning Value** | Docker basics | DevOps/SRE skills |
| **Use Case** | Development | Learning + Production prep |

---

## 📝 Architecture Overview

### Docker Compose (Path A)
```
docker-compose.yml
├── postgres       (Database)
├── redis          (Cache/Queue)
├── backend        (FastAPI)
├── worker         (Celery)
└── frontend       (React+Vite)
```

### Kubernetes (Path B)
```
Minikube Cluster
├── Namespace: flowpilot-dev
│   ├── StatefulSet: postgres-0
│   ├── StatefulSet: redis-0
│   ├── Deployment: backend (2 replicas)
│   ├── Deployment: worker (2 replicas)
│   ├── Deployment: frontend (1 replica)
│   └── Services: Expose pods
└── Namespace: monitoring (future)
```

---

## 🎓 Next: Advanced Topics

Now that FlowPilot is running, learn advanced DevOps skills:

### 📊 Add Monitoring (15 minutes)
**Want to track API calls, performance, and errors?**

→ See **QUICK_START_MONITORING.md** for fast setup  
→ See **MONITORING_GUIDE.md** for detailed guide

Adds: Prometheus + Grafana dashboards

### 📦 Learn Helm (1 hour)
**Want to manage multiple environments (dev/staging/prod)?**

→ See **HELM_GUIDE.md**

Converts your K8s manifests to reusable Helm charts

### 🗺️ Complete Learning Path
**Want a structured roadmap from beginner to production-ready?**

→ See **LEARNING_PATH.md**

Includes interview prep checklist and next steps

---

**🎉 Congratulations! You now have FlowPilot running locally!**

Choose your path, follow the steps, and start building workflows! 🚀
