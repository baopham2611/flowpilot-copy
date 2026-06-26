# Learn Terraform & Ansible Locally! 🎓

Practice infrastructure as code on your laptop **before** touching the cloud.

## 🎯 Summary

**You asked:** "So local does not need terraform and ansible?"

**Answer:**
- ❌ **Not needed** for basic local development (Minikube + kubectl works)
- ✅ **Great for learning** if you want to understand infrastructure automation
- ✅ **Prepares you for cloud** - same concepts, no AWS costs!

## 🔄 Two Approaches

### Approach 1: Simple (No Terraform/Ansible)

```bash
# Direct commands
minikube start
kubectl apply -f devops/k8s/local/
make docker-up
```

**Pros:** Fast, simple, works immediately  
**Cons:** Manual steps, not repeatable, doesn't teach IaC

### Approach 2: Infrastructure as Code (With Terraform/Ansible)

```bash
# Infrastructure automation
cd infra/terraform
terraform apply       # Creates Minikube + K8s resources

cd ../ansible
ansible-playbook playbooks/local-setup-simple.yml  # Configures your machine

cd ../../devops/helm
helm install backend ./backend  # Deploys apps
```

**Pros:** Automated, repeatable, learn IaC, cloud-ready  
**Cons:** More setup, steeper learning curve

## 🚀 Quick Start: Learn Infrastructure as Code

### Step 1: Configure Your Machine with Ansible

This installs all tools and sets up helpful aliases:

```bash
cd infra/ansible

# Run the playbook
ansible-playbook playbooks/local-setup-simple.yml --ask-become-pass

# Enter your sudo password when prompted
```

**What it does:**
- ✅ Installs kubectl, Minikube, Helm, k9s
- ✅ Creates helpful shell aliases (`fp-start`, `fp-stop`, etc.)
- ✅ Enables kubectl autocompletion
- ✅ Creates quick-start scripts
- ✅ Sets up your development environment

**After running:**
```bash
# Reload your shell
source ~/.bashrc  # or ~/.zshrc

# Check what was installed
fp-check

# Quick start FlowPilot
fp-quick
```

### Step 2: Use Terraform to Manage Minikube

Terraform manages your local Kubernetes cluster as code:

```bash
cd infra/terraform

# Initialize Terraform
terraform init

# See what will be created
terraform plan

# Create Minikube cluster + namespaces
terraform apply

# When done, clean up
terraform destroy
```

**What Terraform creates:**
- Minikube cluster (4 CPUs, 8GB RAM)
- Kubernetes namespaces: `flowpilot-dev`, `monitoring`
- ConfigMaps and service accounts
- Enables ingress and metrics-server addons

### Step 3: Deploy Apps with Helm (Coming Next!)

Helm packages your applications for easy deployment:

```bash
cd devops/helm

# Install backend
helm install backend ./backend -f values-local.yaml

# Install frontend
helm install frontend ./frontend -f values-local.yaml

# Upgrade after code changes
helm upgrade backend ./backend
```

## 📚 What You'll Learn

### Terraform Skills

| Concept | Local Practice | Cloud Application |
|---------|----------------|-------------------|
| **Resources** | Create Minikube cluster | Create VPC, EKS, RDS |
| **State** | Track local resources | Track cloud resources |
| **Variables** | CPU/memory settings | Instance types, regions |
| **Outputs** | Cluster info | Endpoints, IPs |
| **Modules** | Organize K8s resources | Reusable VPC, EKS modules |

### Ansible Skills

| Concept | Local Practice | Cloud Application |
|---------|----------------|-------------------|
| **Playbooks** | Install tools | Configure EC2 nodes |
| **Roles** | Setup dev environment | Harden systems |
| **Tasks** | Install kubectl | Install monitoring agents |
| **Variables** | User preferences | Environment configs |
| **Idempotency** | Run multiple times safely | Same for servers |

### Helm Skills

| Concept | Local & Cloud (Same!) |
|---------|-----------------------|
| **Charts** | Package applications |
| **Values** | Environment-specific configs |
| **Templates** | Dynamic Kubernetes manifests |
| **Releases** | Versioned deployments |
| **Rollbacks** | Revert to previous version |

## 🎓 Learning Path

### Week 1: Local Practice

**Day 1-2: Terraform**
```bash
# Practice Terraform commands
cd infra/terraform

terraform init
terraform plan
terraform apply
terraform show
terraform destroy
terraform apply  # Recreate - it's free!

# Modify variables in variables.tf
# Change CPU, memory, cluster name
terraform apply  # See changes
```

**Day 3-4: Ansible**
```bash
# Run the local setup playbook
cd infra/ansible
ansible-playbook playbooks/local-setup.yml

# Modify tasks in roles/
# Add your own aliases, install custom tools
ansible-playbook playbooks/local-setup.yml  # Idempotent!

# Check the playbook
ansible-playbook playbooks/local-setup.yml --check  # Dry run
```

**Day 5-7: Integration**
```bash
# Complete workflow
make local-setup          # Verify tools
terraform apply           # Create infrastructure
ansible-playbook ...      # Configure environment
make local-k8s-deploy     # Deploy apps
```

### Week 2: Cloud Preparation

**Study the cloud configurations:**

```bash
# Compare local vs cloud
diff infra/terraform/main.tf infra/terraform/environments/prod/main.tf

# Understand the differences:
# - Local: minikube resource
# - Cloud: VPC, EKS, RDS modules

# Same concepts, different providers!
```

**Practice cloud-like scenarios:**

```bash
# Create multiple environments
cd infra/terraform/environments
cp -r prod local-prod
cd local-prod
# Modify to use Minikube
terraform init && terraform apply
```

### Week 3-4: AWS Deployment (When Ready)

```bash
# Set up AWS account
aws configure

# Deploy to cloud
cd infra/terraform/environments/dev
terraform init
terraform plan  # Review what will be created
terraform apply  # Create real cloud resources!

# Configure nodes
cd ../../../ansible
ansible-playbook playbooks/site.yml -i inventories/dev/
```

## 🎯 Key Differences: Local vs Cloud

### Terraform

**Local (Minikube):**
```hcl
resource "null_resource" "start_minikube" {
  provisioner "local-exec" {
    command = "minikube start --cpus=4 --memory=8192"
  }
}
```

**Cloud (AWS EKS):**
```hcl
module "eks" {
  source = "../../modules/eks"
  cluster_name = "flowpilot-prod"
  vpc_id = module.vpc.vpc_id
  # Much more complex!
}
```

### Ansible

**Local:**
```yaml
- name: Install kubectl
  get_url:
    url: https://dl.k8s.io/...
    dest: ~/.local/bin/kubectl
  become: no  # Your machine
```

**Cloud:**
```yaml
- name: Configure EKS nodes
  yum:
    name: aws-cli
    state: present
  become: yes  # Remote servers
```

## 🛠️ Tools You'll Use

### For Local Learning

```bash
# Terraform - Infrastructure as code
terraform init    # Initialize
terraform plan    # Preview changes
terraform apply   # Apply changes
terraform destroy # Clean up

# Ansible - Configuration automation
ansible-playbook playbooks/local-setup.yml  # Run playbook
ansible-playbook ... --check                # Dry run
ansible-playbook ... -vvv                   # Debug

# Helm - Application packaging
helm install <name> <chart>   # Install
helm upgrade <name> <chart>   # Upgrade
helm rollback <name>          # Rollback
helm list                     # List releases

# kubectl - Kubernetes management
kubectl get pods              # List pods
kubectl logs <pod>            # View logs
kubectl describe pod <pod>    # Debug
kubectl exec -it <pod> bash   # Shell into container
```

### For Cloud Deployment

Same tools, different targets! The commands are identical:

```bash
# Terraform manages AWS instead of Minikube
terraform apply  # Creates VPC, EKS, RDS

# Ansible configures EC2 instead of localhost
ansible-playbook -i prod_servers.ini site.yml

# Helm deploys to EKS instead of Minikube
helm install backend ./backend  # Same command!
```

## 📝 Helpful Aliases (Added by Ansible)

After running the Ansible playbook, you'll have these aliases:

```bash
# FlowPilot quick commands
fp-start         # Start FlowPilot (Docker)
fp-stop          # Stop FlowPilot
fp-logs          # View logs
fp-status        # Check status
fp-quick         # Interactive quick start
fp-check         # Check environment

# Kubernetes shortcuts
k                # kubectl
kgp              # kubectl get pods
fpk-pods         # Get FlowPilot pods
fpk-logs-backend # View backend logs

# Minikube shortcuts
mk               # minikube
mkstart          # Start with good defaults
mkstop           # Stop minikube
mkdash           # Open dashboard
```

## 🐛 Troubleshooting

### Ansible playbook fails

```bash
# Check Python
python3 --version  # Need Python 3.8+

# Install Ansible
pip3 install ansible

# Run with verbose output
ansible-playbook playbooks/local-setup.yml -vvv
```

### Terraform errors

```bash
# Check Terraform version
terraform version  # Need 1.0+

# Clean and reinitialize
rm -rf .terraform
terraform init

# Check state
terraform show
```

### Can't access Minikube

```bash
# Check status
minikube status

# Restart
minikube stop
minikube delete
minikube start

# Check Docker
docker info  # Must be running
```

## 📊 Cost Comparison

### Local Development
- **Cost:** $0 (free!)
- **Time to set up:** 30 minutes
- **Resources:** Your laptop (4-8GB RAM)
- **Learning:** Full Terraform/Ansible experience

### AWS Cloud (for comparison)
- **Cost:** ~$1,400/month for production
- **Time to set up:** 2-3 hours
- **Resources:** EKS cluster, RDS, ElastiCache, etc.
- **Production-ready:** Yes

**Recommendation:** Learn locally first, then deploy to cloud when ready!

## 🎯 Success Criteria

You'll know you're ready for cloud when you can:

- [ ] Explain what Terraform state is
- [ ] Write a basic Terraform module
- [ ] Create an Ansible playbook from scratch
- [ ] Understand Ansible roles and tasks
- [ ] Build and deploy a Helm chart
- [ ] Debug Kubernetes issues
- [ ] Read and understand cloud Terraform configs
- [ ] Explain VPC, subnets, security groups

## 📚 Next Steps

1. **Today:** Run the Ansible playbook
   ```bash
   cd infra/ansible
   ansible-playbook playbooks/local-setup.yml --ask-become-pass
   ```

2. **Tomorrow:** Practice Terraform
   ```bash
   cd infra/terraform
   terraform init && terraform apply
   ```

3. **This Week:** Read `infra/LEARNING_PATH.md` for detailed exercises

4. **Next Week:** Review cloud configs in `infra/terraform/environments/prod/`

5. **When Ready:** Deploy to AWS with same concepts!

---

**Remember:** Every professional DevOps engineer started by practicing locally!

my dear friend 🎓
