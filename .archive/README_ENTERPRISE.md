# FlowPilot - Enterprise Edition 🚀

A production-ready AI workflow automation SaaS platform with complete enterprise infrastructure.

## 📖 Documentation Index

### 🏃 Getting Started

1. **[QUICKSTART_LOCAL.md](./QUICKSTART_LOCAL.md)** - Get running in 5 minutes
   - Docker Compose mode (simple)
   - Kubernetes mode (production-like)
   - Troubleshooting guide

2. **[LOCAL_SETUP.md](./LOCAL_SETUP.md)** - Detailed local development guide
   - System requirements
   - Installation instructions
   - Development workflow
   - Debugging tips

### 👥 Team Guides

3. **[TEAM_GUIDE.md](./TEAM_GUIDE.md)** - Multi-team collaboration guide
   - Infrastructure team responsibilities
   - DevOps team responsibilities  
   - Development team responsibilities
   - QA/QC team responsibilities
   - Development lifecycle
   - Communication channels

### 🏗️ Infrastructure

4. **[infra/ARCHITECTURE.md](./infra/ARCHITECTURE.md)** - System architecture
   - Complete architecture design
   - Technology stack decisions
   - Security layers
   - Scaling strategy
   - Cost optimization
   - Disaster recovery

5. **[infra/README.md](./infra/README.md)** - Infrastructure as Code guide
   - Terraform modules documentation
   - AWS resource provisioning
   - Production deployment guide
   - Cost estimates

6. **[infra/ansible/README.md](./infra/ansible/README.md)** - Configuration management
   - Ansible roles and playbooks
   - System hardening
   - Monitoring setup

### 💻 Application

7. **[CLAUDE.md](./CLAUDE.md)** - Development guidelines
   - Codebase overview
   - Workflow execution engine
   - API conventions
   - Testing approach

## 🎯 What is FlowPilot?

FlowPilot is an **AI workflow automation SaaS** that lets users build visual workflows (DAGs) where nodes call LLMs (Claude/GPT) to process data, make decisions, and automate complex tasks.

**Example use cases:**
- Content generation pipelines
- Data extraction and classification
- Customer support automation
- Research and analysis workflows

## 🏛️ Enterprise Features

### Infrastructure Layer (Infra Team) ✅

- ✅ **Cloud Infrastructure** - Terraform modules for AWS (VPC, EKS, RDS, Redis, S3)
- ✅ **System Configuration** - Ansible playbooks for hardening, monitoring
- ✅ **Network Security** - VPC, security groups, private subnets, encryption
- ✅ **Observability** - CloudWatch, Prometheus, VPC Flow Logs
- ✅ **High Availability** - Multi-AZ deployments, automated failover
- ✅ **Disaster Recovery** - Automated backups, point-in-time recovery

### DevOps Layer (DevOps Team) 🚧

- ✅ **Local Kubernetes** - Minikube setup with all services
- ✅ **Container Orchestration** - K8s manifests for all services
- 🚧 **Helm Charts** - Coming next
- 🚧 **CI/CD Pipelines** - GitHub Actions (to be created)
- 🚧 **GitOps** - ArgoCD integration (planned)

### Application Layer (Dev Team) ✅

- ✅ **Backend API** - FastAPI with JWT auth
- ✅ **Workflow Engine** - DAG execution with Celery
- ✅ **AI Integrations** - Anthropic Claude + OpenAI
- ✅ **Frontend** - React + Vite + ReactFlow
- ✅ **Database** - PostgreSQL with migrations
- ✅ **Health Checks** - Kubernetes-ready endpoints

### Quality Layer (QA Team) 🚧

- 🚧 **Test Framework** - Pytest setup (planned)
- 🚧 **E2E Testing** - Playwright (planned)
- 🚧 **Load Testing** - k6 scripts (planned)
- 🚧 **Test Data** - Fixtures and factories (planned)

## 🚀 Quick Start

### For Developers (Quickest)

```bash
# 1. Clone repository
git clone <repo-url> flowpilot && cd flowpilot

# 2. Start with Docker Compose
make docker-up

# 3. Access application
open http://localhost:3000
```

### For DevOps/Infrastructure (Learn K8s)

```bash
# 1. Install tools
make local-setup

# 2. Start Minikube
make local-k8s-start

# 3. Deploy everything
make local-k8s-deploy

# 4. Access services
minikube service list -n flowpilot-dev
```

### For Production Deployment

```bash
# 1. Configure AWS credentials
aws configure

# 2. Provision infrastructure
cd infra/terraform/environments/prod
terraform init && terraform apply

# 3. Configure nodes
cd ../../ansible
ansible-playbook playbooks/site.yml

# 4. Deploy applications (DevOps team)
# Coming next: Helm charts and CI/CD
```

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                   Users / Internet                   │
└───────────────────┬─────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────┐
│         Load Balancer / Ingress Controller          │
│         (ALB in AWS / NGINX in Kubernetes)          │
└───────────────────┬─────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
┌───────▼──────┐       ┌───────▼───────┐
│   Frontend   │       │    Backend    │
│   (React)    │       │   (FastAPI)   │
│   Port 3000  │       │   Port 8000   │
└──────────────┘       └───────┬───────┘
                               │
                ┌──────────────┴──────────────┐
                │                             │
        ┌───────▼──────┐              ┌──────▼──────┐
        │   Celery     │◄─────────────┤    Redis    │
        │   Workers    │              │   (Queue)   │
        └───────┬──────┘              └─────────────┘
                │
        ┌───────▼──────┐
        │  PostgreSQL  │
        │  (Database)  │
        └──────────────┘
```

**Data Flow:**
1. User creates workflow in React frontend
2. Frontend → Backend API (workflow saved to PostgreSQL)
3. User clicks "Execute" → Backend creates execution and enqueues task
4. Celery worker picks up task from Redis queue
5. Worker executes workflow DAG (calls LLMs, processes data)
6. Results saved to PostgreSQL
7. Frontend polls/SSE for status updates

## 🛠️ Technology Stack

### Infrastructure
- **IaC:** Terraform (AWS provider)
- **Config Management:** Ansible
- **Container Orchestration:** Kubernetes (EKS in prod, Minikube local)
- **Secrets:** AWS Secrets Manager / K8s Secrets

### Application
- **Backend:** Python 3.12, FastAPI, SQLAlchemy, Alembic
- **Workers:** Celery with Redis broker
- **Frontend:** React 18, TypeScript, Vite, ReactFlow
- **Database:** PostgreSQL 16
- **Cache/Queue:** Redis 7

### AI/LLM
- **Anthropic:** Claude Sonnet 4.6 (default)
- **OpenAI:** GPT-4 (fallback)

### Observability
- **Metrics:** Prometheus + Grafana
- **Logs:** CloudWatch / ELK Stack
- **Tracing:** Jaeger (planned)
- **Alerts:** PagerDuty / Slack

## 📁 Repository Structure

```
flowpilot/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/            # API routes (auth, workflows, billing)
│   │   ├── models/         # SQLAlchemy models
│   │   ├── services/       # Business logic (workflow engine)
│   │   ├── core/           # Config, security
│   │   └── main.py         # App entrypoint
│   ├── migrations/         # Alembic migrations
│   ├── tests/              # Test suite (to be built)
│   └── requirements.txt
│
├── frontend/               # React application
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API client
│   │   └── store/          # Zustand state
│   └── package.json
│
├── infra/                  # Infrastructure as Code
│   ├── terraform/          # Terraform modules
│   │   ├── modules/        # Reusable modules (vpc, eks, rds, redis, s3)
│   │   └── environments/   # Environment configs (dev, staging, prod)
│   ├── ansible/            # Ansible playbooks
│   │   ├── roles/          # Reusable roles (common, docker, k8s, monitoring)
│   │   └── playbooks/      # Site playbook
│   ├── ARCHITECTURE.md     # Architecture documentation
│   └── README.md           # Infrastructure guide
│
├── devops/                 # DevOps configurations
│   ├── k8s/                # Kubernetes manifests
│   │   └── local/          # Local Minikube configs
│   │       ├── base/       # Namespaces, ConfigMaps, Secrets
│   │       └── apps/       # App deployments (postgres, redis, backend, worker, frontend)
│   └── helm/               # Helm charts (to be created)
│
├── docs/                   # Documentation
│   └── (to be populated)
│
├── .github/                # CI/CD (to be created)
│   └── workflows/
│
├── docker-compose.yml      # Local development (Docker Compose)
├── Makefile               # Development commands
├── QUICKSTART_LOCAL.md    # 5-minute quick start
├── LOCAL_SETUP.md         # Detailed local setup
├── TEAM_GUIDE.md          # Team collaboration guide
├── CLAUDE.md              # Development guidelines
└── README.md              # This file
```

## 🎓 Learning Path

### Week 1: Local Development
- [ ] Read `QUICKSTART_LOCAL.md`
- [ ] Start with Docker Compose mode
- [ ] Run the application
- [ ] Create a test workflow
- [ ] Explore the code

### Week 2: Kubernetes Basics
- [ ] Read `LOCAL_SETUP.md`
- [ ] Install Minikube and tools
- [ ] Deploy to local Kubernetes
- [ ] Learn `kubectl` commands
- [ ] Understand pods, services, deployments

### Week 3: Infrastructure
- [ ] Read `infra/ARCHITECTURE.md`
- [ ] Review Terraform modules
- [ ] Understand VPC, EKS, RDS setup
- [ ] Study Ansible roles
- [ ] (Optional) Deploy to AWS dev account

### Week 4: Team Workflows
- [ ] Read `TEAM_GUIDE.md`
- [ ] Understand team responsibilities
- [ ] Review development lifecycle
- [ ] Practice CI/CD locally
- [ ] Prepare for production

## 💰 Cost Estimates

### Local Development
- **Cost:** $0
- **Requirements:** 8GB RAM, 4 CPU cores
- **Services:** All running locally

### Production (AWS)
- **Monthly:** ~$1,400/month
  - EKS cluster: $73
  - EC2 nodes: $450
  - RDS PostgreSQL: $525
  - ElastiCache Redis: $200
  - NAT Gateways: $100
  - Other: $52
- **Scalable:** Can scale up/down based on usage

See `infra/README.md` for detailed cost breakdown.

## 🔐 Security

### Application Security
- JWT authentication with refresh tokens
- API rate limiting
- Input validation and sanitization
- SQL injection prevention (ORM)
- CORS configuration
- Secrets in environment variables

### Infrastructure Security
- Private subnets for all workloads
- Security groups with least privilege
- Encryption at rest (RDS, Redis, S3)
- Encryption in transit (TLS)
- Network policies in Kubernetes
- Pod Security Standards
- VPC Flow Logs for monitoring

### Best Practices
- No hardcoded secrets
- Regular security updates
- Automated vulnerability scanning
- Audit logging
- Backup and disaster recovery
- Incident response playbook

## 📈 Roadmap

### ✅ Phase 1: Infrastructure (Weeks 1-2) - COMPLETE
- [x] Architecture design
- [x] Terraform modules (VPC, EKS, RDS, Redis, S3)
- [x] Ansible playbooks
- [x] Local development setup
- [x] Documentation

### 🚧 Phase 2: DevOps (Weeks 2-4) - IN PROGRESS
- [x] Kubernetes manifests for local
- [ ] Helm charts for all services
- [ ] CI/CD pipelines (GitHub Actions)
- [ ] Container registry (ECR)
- [ ] Deployment automation

### 📋 Phase 3: Observability (Weeks 3-5) - PLANNED
- [ ] Prometheus + Grafana deployment
- [ ] Application dashboards
- [ ] Log aggregation (ELK/Loki)
- [ ] Distributed tracing (Jaeger)
- [ ] Alerting rules (PagerDuty)

### 📋 Phase 4: Quality (Weeks 4-6) - PLANNED
- [ ] Test framework setup
- [ ] Unit test suite
- [ ] Integration tests
- [ ] E2E tests (Playwright)
- [ ] Load testing (k6)

### 📋 Phase 5: Production Launch (Week 6+) - PLANNED
- [ ] Security audit
- [ ] Performance testing
- [ ] Production deployment
- [ ] Documentation handoff
- [ ] Training sessions

## 🤝 Contributing

### For Infrastructure Team
1. Review `infra/ARCHITECTURE.md`
2. Make changes to Terraform modules
3. Test in dev environment
4. Update documentation
5. Create PR with cost impact analysis

### For DevOps Team
1. Review Kubernetes manifests
2. Test locally with Minikube
3. Update Helm charts
4. Test CI/CD pipelines
5. Create PR with deployment plan

### For Development Team
1. Read `CLAUDE.md`
2. Create feature branch
3. Make code changes
4. Add tests
5. Test locally
6. Create PR

### For QA Team
1. Review test plan
2. Execute test cases
3. Report bugs with detailed logs
4. Verify fixes
5. Regression testing

## 📞 Support

- **Documentation:** See files listed above
- **Issues:** GitHub Issues
- **Team Chat:** Slack #flowpilot-dev
- **On-call:** Check `TEAM_GUIDE.md` for rotation

## 📄 License

[Your License Here]

---

**Built with ❤️ by the FlowPilot Team**

my dear friend
