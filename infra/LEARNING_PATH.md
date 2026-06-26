# Terraform & Ansible Learning Path (Local First!)

Learn infrastructure as code on your laptop before touching the cloud!

## 🎯 Learning Strategy

```
Week 1: Local Practice (No Cloud Costs!)
├── Terraform manages Minikube
├── Ansible configures your machine
└── Helm deploys applications

Week 2: Understand the Tools
├── Terraform state management
├── Ansible playbooks and roles
└── Integration between tools

Week 3-4: Cloud Deployment
├── Apply same concepts to AWS
├── Terraform provisions cloud resources
└── Ansible configures cloud nodes
```

## 📚 What Each Tool Does

### Terraform (Infrastructure Provisioning)

**Local:**
- Manages Minikube lifecycle
- Creates Kubernetes namespaces
- Configures ingress and services
- Practices infrastructure as code

**Cloud (AWS):**
- Creates VPC and subnets
- Provisions EKS cluster
- Sets up RDS database
- Configures security groups
- Creates S3 buckets

### Ansible (Configuration Management)

**Local:**
- Installs tools (Docker, kubectl, Helm)
- Configures your development environment
- Sets up monitoring agents locally
- Practices automation

**Cloud:**
- Hardens operating systems
- Configures EKS worker nodes
- Installs monitoring agents
- Manages users and permissions

### Helm (Application Deployment)

**Both Local & Cloud (SAME!):**
- Packages applications
- Manages releases
- Configures environment-specific values
- Handles rollbacks

## 🚀 Phase 1: Terraform Local Practice

### Why Learn Terraform Locally?

1. **Safe environment** - Can't break production
2. **Fast iteration** - Destroy and recreate instantly
3. **No costs** - Minikube is free
4. **Same concepts** - VPC in cloud = Network in Minikube
5. **Version control** - Learn state management

### What You'll Learn

✅ Resource declaration (`.tf` files)  
✅ Variables and outputs  
✅ State management  
✅ Modules and reusability  
✅ Dependencies and ordering  
✅ `terraform plan` / `apply` / `destroy`

### Mapping: Local → Cloud

| Local (Minikube) | Cloud (AWS) | Concept |
|------------------|-------------|---------|
| `minikube start` | VPC + EKS | Network + Cluster |
| Docker network | Security Groups | Networking |
| Local storage | EBS volumes | Persistent storage |
| Port forward | Load Balancer | External access |
| Namespaces | AWS accounts | Isolation |

## 🎓 Step-by-Step Learning

### Step 1: Use Existing Terraform for Minikube

I already created this for you in `infra/terraform/main.tf`!

```bash
cd infra/terraform

# See what Terraform will do
terraform init
terraform plan

# Create Minikube cluster via Terraform
terraform apply

# Destroy and recreate (practice!)
terraform destroy
terraform apply
```

**What this teaches:**
- How Terraform works
- Resource dependencies
- State management
- Declarative infrastructure

### Step 2: Modify and Experiment

Try changing values:

```hcl
# infra/terraform/variables.tf

variable "minikube_cpus" {
  default = 4  # Change to 2 or 6
}

variable "minikube_memory" {
  default = 8192  # Change to 4096 or 16384
}
```

Then apply changes:
```bash
terraform apply
```

**What this teaches:**
- Variables and customization
- Terraform tracks state
- Changes are incremental
- Infrastructure as code benefits

### Step 3: Add More Resources

Create a new file `infra/terraform/local-storage.tf`:

```hcl
# Create a persistent volume for PostgreSQL
resource "kubernetes_persistent_volume" "postgres_pv" {
  metadata {
    name = "postgres-pv"
  }
  spec {
    capacity = {
      storage = "10Gi"
    }
    access_modes = ["ReadWriteOnce"]
    persistent_volume_source {
      host_path {
        path = "/data/postgres"
      }
    }
  }
}
```

**What this teaches:**
- Adding resources
- Terraform modules
- Storage management
- Best practices

## 🔧 Phase 2: Ansible Local Practice

### Why Learn Ansible Locally?

1. **Test playbooks safely** - Won't break your machine (use VM if worried)
2. **Quick feedback** - Run locally, see results immediately
3. **Practice automation** - Same concepts as production
4. **Learn idempotency** - Run multiple times, same result

### What You'll Learn

✅ Playbook structure  
✅ Roles and tasks  
✅ Variables and templates  
✅ Handlers and notifications  
✅ Idempotency  
✅ Inventory management

### Step 1: Configure Your Local Machine

I created Ansible playbooks, but they target remote servers. Let's adapt for local:

```bash
cd infra/ansible

# Create local inventory
cat > inventories/local/hosts.ini << EOF
[local]
localhost ansible_connection=local

[local:vars]
environment=local
project_name=flowpilot
EOF

# Run on your machine
ansible-playbook playbooks/site.yml -i inventories/local/hosts.ini
```

**What this teaches:**
- Ansible inventory
- Running playbooks
- Understanding roles
- System automation

### Step 2: Create a Local Setup Playbook

Let me create this for you (coming next!). It will:
- Install Docker, Minikube, kubectl, Helm
- Configure your development environment
- Set up aliases and shell helpers
- Install monitoring tools

### Step 3: Practice with Vagrant (Optional)

Want to practice on "fake" servers without cloud costs?

```bash
# Install Vagrant
brew install vagrant  # macOS
# or download from vagrantup.com

# Create a Vagrantfile
vagrant init ubuntu/focal64
vagrant up

# Now you have a VM to practice Ansible on!
ansible-playbook -i vagrant, playbooks/site.yml
```

**What this teaches:**
- Managing remote servers
- SSH and connectivity
- Real-world scenarios
- Multi-node setups

## 🏗️ Combined Learning Project

Let's build a complete workflow using all three tools locally:

### Project: Automated Local Development Environment

```bash
# 1. Terraform creates infrastructure
cd infra/terraform
terraform apply
# Creates: Minikube cluster, namespaces, base config

# 2. Ansible configures environment
cd ../ansible
ansible-playbook playbooks/local-setup.yml
# Installs: Tools, sets up monitoring, configures shell

# 3. Helm deploys applications
cd ../../devops/helm
helm install backend ./backend
helm install frontend ./frontend
# Deploys: All applications with proper configuration
```

**What this teaches:**
- Tool integration
- Workflow automation
- Infrastructure orchestration
- Best practices

## 📊 Learning Progression

### Week 1: Basics

**Day 1-2: Terraform**
- [ ] Run existing Terraform config
- [ ] Understand `.tf` file structure
- [ ] Modify variables
- [ ] Practice `plan`, `apply`, `destroy`

**Day 3-4: Ansible**
- [ ] Run existing Ansible playbook
- [ ] Understand roles and tasks
- [ ] Modify a task
- [ ] Create a simple playbook

**Day 5-7: Helm**
- [ ] Understand chart structure
- [ ] Modify values
- [ ] Deploy/upgrade/rollback
- [ ] Create simple chart

### Week 2: Intermediate

- [ ] Create Terraform module
- [ ] Write Ansible role from scratch
- [ ] Build complete Helm chart
- [ ] Integrate all three tools
- [ ] Version control everything

### Week 3: Advanced (Cloud Prep)

- [ ] Study AWS/GCP architecture
- [ ] Review cloud Terraform modules I created
- [ ] Understand cloud networking
- [ ] Plan migration strategy
- [ ] Cost estimation

### Week 4: Cloud Deployment

- [ ] Set up AWS/GCP account
- [ ] Deploy to dev environment
- [ ] Test and validate
- [ ] Document process
- [ ] Plan production deployment

## 🎯 Skill Mapping

### After Local Practice, You'll Know:

**Terraform:**
- ✅ HCL syntax and structure
- ✅ Resource management
- ✅ State handling
- ✅ Variables and outputs
- ✅ Modules and composition

**Ansible:**
- ✅ YAML syntax
- ✅ Playbook structure
- ✅ Roles and tasks
- ✅ Variables and templates
- ✅ Idempotency

**Helm:**
- ✅ Chart structure
- ✅ Templates and values
- ✅ Release management
- ✅ Version control
- ✅ Best practices

### Cloud Skills You'll Gain:

**Infrastructure Team:**
- VPC and networking design
- Kubernetes cluster management
- Database provisioning
- Security configuration
- Cost optimization

**DevOps Team:**
- CI/CD pipeline design
- Container orchestration
- Monitoring setup
- Deployment automation
- GitOps workflows

## 📝 Exercises

### Exercise 1: Terraform Practice

Modify `infra/terraform/main.tf` to:
1. Create 2 namespaces: `flowpilot-dev`, `flowpilot-test`
2. Add resource limits to each namespace
3. Create a ConfigMap with environment variables
4. Output the namespace names

### Exercise 2: Ansible Practice

Create a playbook that:
1. Installs Docker, kubectl, Helm
2. Configures shell aliases
3. Sets up bash completion
4. Creates helpful scripts

### Exercise 3: Integration

Build a workflow that:
1. Uses Terraform to create Minikube
2. Uses Ansible to configure tools
3. Uses Helm to deploy apps
4. Automate everything with Makefile

## 🎓 Resources

### Terraform
- [Official Tutorial](https://learn.hashicorp.com/terraform)
- [Terraform Best Practices](https://www.terraform-best-practices.com/)
- My code: `infra/terraform/` (production-ready examples)

### Ansible
- [Official Docs](https://docs.ansible.com/)
- [Ansible for DevOps Book](https://www.ansiblefordevops.com/)
- My code: `infra/ansible/` (production-ready examples)

### Helm
- [Official Docs](https://helm.sh/docs/)
- [Helm Best Practices](https://helm.sh/docs/chart_best_practices/)
- Coming: `devops/helm/` (will create for you)

## 🚀 Next Steps

1. **Today:** Use Terraform to manage Minikube
   ```bash
   cd infra/terraform
   terraform init && terraform apply
   ```

2. **Tomorrow:** Run Ansible playbook locally (I'll create this next!)

3. **This Week:** Practice all three tools

4. **Next Week:** Ready for cloud deployment!

---

**Want me to create the local Ansible playbook and Helm charts next?**

my dear friend
