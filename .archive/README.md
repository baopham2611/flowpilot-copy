# FlowPilot Infrastructure

This directory contains Infrastructure as Code (IaC) for provisioning and managing FlowPilot's production infrastructure.

## 📁 Directory Structure

```
infra/
├── terraform/
│   ├── modules/          # Reusable Terraform modules
│   │   ├── vpc/          # VPC, subnets, NAT gateways
│   │   ├── eks/          # EKS cluster and node groups
│   │   ├── rds/          # PostgreSQL database
│   │   ├── redis/        # ElastiCache Redis
│   │   └── s3/           # S3 buckets
│   └── environments/     # Environment-specific configurations
│       ├── dev/
│       ├── staging/
│       └── prod/
├── ansible/              # Configuration management (coming soon)
└── docs/                 # Documentation
    └── ARCHITECTURE.md   # Detailed architecture documentation
```

## 🚀 Quick Start

### Prerequisites

1. **AWS CLI** configured with appropriate credentials
   ```bash
   aws configure
   ```

2. **Terraform** >= 1.5
   ```bash
   # macOS
   brew install terraform

   # Linux
   wget https://releases.hashicorp.com/terraform/1.5.0/terraform_1.5.0_linux_amd64.zip
   unzip terraform_1.5.0_linux_amd64.zip
   sudo mv terraform /usr/local/bin/
   ```

3. **kubectl** for Kubernetes management
   ```bash
   # macOS
   brew install kubectl

   # Linux
   curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
   sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
   ```

### Provisioning Infrastructure

#### 1. Initialize Terraform

```bash
cd infra/terraform/environments/prod
terraform init
```

#### 2. Review and Customize Variables

```bash
cp terraform.tfvars.example terraform.tfvars
vi terraform.tfvars  # Edit with your values
```

**Important variables to set:**
- `aws_region` - AWS region for deployment
- `eks_public_access_cidrs` - Restrict to your office/VPN IPs
- Network CIDR blocks if defaults conflict

#### 3. Plan the Infrastructure

```bash
terraform plan -out=tfplan
```

Review the plan carefully. This will create:
- VPC with public/private/database subnets across 3 AZs
- EKS cluster with 2 node groups (general + workers)
- RDS PostgreSQL (Multi-AZ, encrypted, with read replica)
- ElastiCache Redis (Multi-AZ)
- S3 buckets for backups and logs
- IAM roles, security groups, and networking

#### 4. Apply the Infrastructure

```bash
terraform apply tfplan
```

⏱️ **Estimated time:** 15-20 minutes (EKS cluster creation is the longest part)

#### 5. Configure kubectl

```bash
aws eks update-kubeconfig --region us-east-1 --name flowpilot-prod
kubectl get nodes
```

You should see your EKS nodes ready.

### Retrieving Secrets

Terraform stores database and Redis credentials in AWS Secrets Manager:

```bash
# Get RDS credentials
aws secretsmanager get-secret-value \
  --secret-id flowpilot-prod-db-credentials \
  --query SecretString --output text | jq .

# Get Redis connection info
aws secretsmanager get-secret-value \
  --secret-id flowpilot-prod-redis-connection \
  --query SecretString --output text | jq .
```

## 📋 Module Documentation

### VPC Module

Creates a production-ready VPC with:
- 3 public subnets (for load balancers)
- 3 private subnets (for EKS nodes)
- 3 database subnets (isolated, no internet)
- NAT Gateways for private subnet internet access
- VPC Flow Logs for security monitoring

**Inputs:**
- `vpc_cidr` - VPC CIDR block
- `availability_zones` - List of AZs to use
- `enable_nat_gateway` - Enable NAT for private subnets
- `enable_flow_logs` - Enable VPC Flow Logs

**Outputs:**
- `vpc_id` - VPC identifier
- `public_subnet_ids` - List of public subnet IDs
- `private_subnet_ids` - List of private subnet IDs
- `database_subnet_ids` - List of database subnet IDs

### EKS Module

Creates an EKS cluster with:
- Control plane with audit logging enabled
- 2 managed node groups:
  - **General**: For backend API, frontend, Redis
  - **Workers**: Dedicated for Celery workers (with taints)
- OIDC provider for IRSA (IAM Roles for Service Accounts)
- Cluster Autoscaler IAM policy

**Inputs:**
- `cluster_name` - Name of the cluster
- `kubernetes_version` - K8s version (default: 1.28)
- `node_group_*` - Node group sizing parameters
- `enable_worker_node_group` - Create separate worker node group

**Outputs:**
- `cluster_name` - EKS cluster name
- `cluster_endpoint` - API server endpoint
- `oidc_provider_arn` - OIDC provider for IRSA

### RDS Module

Creates a production-grade PostgreSQL database:
- Multi-AZ deployment for high availability
- Automated backups (30-day retention)
- Encryption at rest (KMS)
- Performance Insights enabled
- Read replica for analytics/reporting
- Credentials stored in Secrets Manager

**Inputs:**
- `instance_class` - DB instance type (e.g., db.r6g.large)
- `allocated_storage` - Initial storage in GB
- `multi_az` - Enable Multi-AZ
- `create_read_replica` - Create read replica

**Outputs:**
- `db_instance_endpoint` - Database connection endpoint
- `secrets_manager_secret_arn` - ARN of credentials secret

### Redis Module

Creates ElastiCache Redis cluster:
- Multi-node with automatic failover
- Encryption in transit and at rest
- Auth token for security
- CloudWatch logging for slow queries

**Inputs:**
- `node_type` - Cache node instance type
- `num_cache_nodes` - Number of nodes (2+ for HA)
- `auth_token` - Redis AUTH password

**Outputs:**
- `redis_primary_endpoint` - Primary endpoint for writes
- `redis_reader_endpoint` - Reader endpoint for reads

### S3 Module

Creates S3 buckets with best practices:
- Versioning enabled
- Encryption at rest (AES-256 or KMS)
- Public access blocked
- Lifecycle policies for cost optimization

## 🔐 Security Best Practices

### Network Security

1. **Private Subnets**: All application and database resources run in private subnets
2. **Security Groups**: Principle of least privilege - only required ports open
3. **VPC Flow Logs**: Network traffic monitoring for security analysis

### Access Control

1. **IAM Roles**: Use IRSA for pods to access AWS services (no static credentials)
2. **Secrets Manager**: All secrets stored encrypted, never in plain text
3. **EKS API**: Restrict `eks_public_access_cidrs` to your office/VPN IPs

### Data Protection

1. **Encryption at Rest**: RDS, Redis, and S3 all use encryption
2. **Encryption in Transit**: TLS for all connections
3. **Backups**: Automated daily backups with 30-day retention

### Monitoring

1. **CloudWatch Logs**: EKS control plane logs, RDS logs, VPC Flow Logs
2. **Performance Insights**: RDS query performance monitoring
3. **Metrics**: CloudWatch metrics for all resources

## 🛠️ Common Operations

### Scaling Node Groups

```bash
# Scale general node group
terraform apply -var="node_group_general_desired_size=5"

# Scale worker node group
terraform apply -var="node_group_workers_desired_size=10"
```

### Updating Kubernetes Version

```bash
# Edit variables.tf to update kubernetes_version
vi variables.tf

# Apply the change (will trigger rolling update)
terraform apply
```

### Adding a New Environment

```bash
# Copy prod environment as template
cp -r environments/prod environments/staging

# Edit variables for staging
cd environments/staging
vi variables.tf terraform.tfvars

# Initialize and apply
terraform init
terraform plan
terraform apply
```

### Destroying Infrastructure

⚠️ **Warning**: This will delete ALL resources including databases!

```bash
# Disable deletion protection first
terraform apply -var="deletion_protection=false"

# Destroy everything
terraform destroy
```

## 📊 Cost Estimation

**Production environment (monthly estimates):**

| Resource | Type | Quantity | Monthly Cost |
|----------|------|----------|--------------|
| EKS Cluster | Control Plane | 1 | $73 |
| EC2 Nodes (General) | t3.large | 3 | ~$150 |
| EC2 Nodes (Workers) | t3.xlarge | 3 | ~$300 |
| RDS PostgreSQL | db.r6g.large Multi-AZ | 1 | ~$350 |
| RDS Read Replica | db.r6g.large | 1 | ~$175 |
| ElastiCache Redis | cache.r7g.large x2 | 2 | ~$200 |
| NAT Gateways | - | 3 | ~$100 |
| S3 Storage | Standard | 100GB | ~$3 |
| Data Transfer | - | 500GB | ~$45 |
| **Total** | | | **~$1,396/month** |

**Cost optimization tips:**
- Use Spot instances for worker nodes (50-70% savings)
- Right-size instances based on actual usage
- Use Reserved Instances for baseline capacity (up to 75% savings)
- Enable S3 lifecycle policies to move old data to cheaper storage

## 🐛 Troubleshooting

### Terraform State Lock

If Terraform gets stuck with a state lock:

```bash
# Force unlock (use with caution!)
terraform force-unlock <LOCK_ID>
```

### EKS Nodes Not Joining Cluster

Check the node IAM role has required policies:

```bash
aws iam list-attached-role-policies --role-name flowpilot-prod-node-group-role
```

### Database Connection Issues

1. Verify security group allows traffic from EKS nodes:
   ```bash
   aws ec2 describe-security-groups --group-ids <RDS_SG_ID>
   ```

2. Test connection from a pod:
   ```bash
   kubectl run -it --rm debug --image=postgres:16 --restart=Never -- \
     psql -h <RDS_ENDPOINT> -U flowpilot_admin -d flowpilot
   ```

## 📚 Additional Resources

- [AWS EKS Best Practices](https://aws.github.io/aws-eks-best-practices/)
- [Terraform AWS Provider Docs](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [FlowPilot Architecture](./ARCHITECTURE.md)

## 🤝 Team Responsibilities

**Infrastructure Team:**
- Maintain Terraform modules and configurations
- Provision and manage AWS resources
- Network design and security groups
- Cost optimization and monitoring
- Disaster recovery planning

**Next Handoff:** DevOps team for Kubernetes configuration and Helm charts

---

**Questions?** Contact the Platform team or check [ARCHITECTURE.md](./ARCHITECTURE.md) for detailed design decisions.
