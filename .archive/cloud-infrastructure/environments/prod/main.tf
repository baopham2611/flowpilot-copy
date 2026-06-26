# Production Environment for FlowPilot
# This configuration provisions the complete infrastructure for production

terraform {
  required_version = ">= 1.5"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.5"
    }
  }

  # Backend configuration for state management
  # Uncomment and configure for production use
  # backend "s3" {
  #   bucket         = "flowpilot-terraform-state"
  #   key            = "prod/terraform.tfstate"
  #   region         = "us-east-1"
  #   encrypt        = true
  #   dynamodb_table = "terraform-state-lock"
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = local.common_tags
  }
}

locals {
  project_name = "flowpilot"
  environment  = "prod"
  cluster_name = "${local.project_name}-${local.environment}"

  common_tags = {
    Project     = local.project_name
    Environment = local.environment
    ManagedBy   = "Terraform"
    Team        = "Platform"
  }
}

# Data source for availability zones
data "aws_availability_zones" "available" {
  state = "available"
}

# VPC Module
module "vpc" {
  source = "../../modules/vpc"

  project_name    = local.project_name
  environment     = local.environment
  vpc_cidr        = var.vpc_cidr
  cluster_name    = local.cluster_name

  availability_zones    = slice(data.aws_availability_zones.available.names, 0, 3)
  public_subnet_cidrs   = var.public_subnet_cidrs
  private_subnet_cidrs  = var.private_subnet_cidrs
  database_subnet_cidrs = var.database_subnet_cidrs

  enable_nat_gateway = true
  enable_flow_logs   = true

  common_tags = local.common_tags
}

# EKS Cluster Module
module "eks" {
  source = "../../modules/eks"

  cluster_name       = local.cluster_name
  environment        = local.environment
  kubernetes_version = var.kubernetes_version

  vpc_id             = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids
  public_subnet_ids  = module.vpc.public_subnet_ids

  enable_public_access = var.eks_enable_public_access
  public_access_cidrs  = var.eks_public_access_cidrs

  # Node groups configuration
  node_group_general_instance_types = ["t3.large", "t3a.large"]
  node_group_general_desired_size   = 3
  node_group_general_min_size       = 2
  node_group_general_max_size       = 10

  enable_worker_node_group              = true
  node_group_workers_instance_types     = ["t3.xlarge", "t3a.xlarge"]
  node_group_workers_desired_size       = 3
  node_group_workers_min_size           = 2
  node_group_workers_max_size           = 20
  workers_use_spot                      = false  # Production uses on-demand

  common_tags = local.common_tags
}

# RDS PostgreSQL Module
module "rds" {
  source = "../../modules/rds"

  identifier          = "${local.project_name}-${local.environment}-db"
  vpc_id              = module.vpc.vpc_id
  database_subnet_ids = module.vpc.database_subnet_ids

  allowed_security_groups = [module.eks.node_security_group_id]

  engine_version    = "16.1"
  instance_class    = "db.r6g.large"  # Production-grade instance
  allocated_storage = 100
  max_allocated_storage = 500

  database_name   = "flowpilot"
  master_username = "flowpilot_admin"
  # master_password will be auto-generated and stored in Secrets Manager

  multi_az                    = true  # High availability
  backup_retention_period     = 30    # 30 days retention for production
  deletion_protection         = true
  skip_final_snapshot         = false
  performance_insights_enabled = true

  create_read_replica = true
  replica_instance_class = "db.r6g.large"

  common_tags = local.common_tags
}

# Redis (ElastiCache) Module
module "redis" {
  source = "../../modules/redis"

  cluster_id         = "${local.project_name}-${local.environment}-redis"
  vpc_id             = module.vpc.vpc_id
  private_subnet_ids = module.vpc.private_subnet_ids

  allowed_security_groups = [module.eks.node_security_group_id]

  engine_version       = "7.1"
  node_type            = "cache.r7g.large"  # Production-grade
  num_cache_nodes      = 2                   # Multi-AZ for HA

  # Generate a secure auth token
  auth_token = var.redis_auth_token != "" ? var.redis_auth_token : random_password.redis_auth_token.result

  snapshot_retention_limit = 7

  common_tags = local.common_tags
}

resource "random_password" "redis_auth_token" {
  length  = 32
  special = true
}

# S3 Buckets
module "s3_backups" {
  source = "../../modules/s3"

  bucket_name       = "${local.project_name}-${local.environment}-backups-${data.aws_caller_identity.current.account_id}"
  enable_versioning = true

  lifecycle_rules = [
    {
      id      = "archive-old-backups"
      enabled = true
      transitions = [
        {
          days          = 30
          storage_class = "STANDARD_IA"
        },
        {
          days          = 90
          storage_class = "GLACIER"
        }
      ]
      expiration_days = 365
    }
  ]

  common_tags = local.common_tags
}

module "s3_logs" {
  source = "../../modules/s3"

  bucket_name       = "${local.project_name}-${local.environment}-logs-${data.aws_caller_identity.current.account_id}"
  enable_versioning = false

  lifecycle_rules = [
    {
      id              = "expire-old-logs"
      enabled         = true
      expiration_days = 90
    }
  ]

  common_tags = local.common_tags
}

data "aws_caller_identity" "current" {}

# Output configuration file for Kubernetes
resource "local_file" "kubeconfig" {
  content = templatefile("${path.module}/kubeconfig.tpl", {
    cluster_name     = module.eks.cluster_name
    cluster_endpoint = module.eks.cluster_endpoint
    cluster_ca       = module.eks.cluster_certificate_authority_data
  })
  filename = "${path.module}/kubeconfig-${local.environment}"
  file_permission = "0600"
}
