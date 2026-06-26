# Production Environment Outputs

output "vpc_id" {
  description = "VPC ID"
  value       = module.vpc.vpc_id
}

output "eks_cluster_name" {
  description = "EKS cluster name"
  value       = module.eks.cluster_name
}

output "eks_cluster_endpoint" {
  description = "EKS cluster endpoint"
  value       = module.eks.cluster_endpoint
}

output "eks_cluster_security_group_id" {
  description = "EKS cluster security group ID"
  value       = module.eks.cluster_security_group_id
}

output "eks_oidc_provider_arn" {
  description = "EKS OIDC provider ARN for IRSA"
  value       = module.eks.oidc_provider_arn
}

output "rds_endpoint" {
  description = "RDS endpoint"
  value       = module.rds.db_instance_endpoint
}

output "rds_secret_arn" {
  description = "ARN of Secrets Manager secret containing RDS credentials"
  value       = module.rds.secrets_manager_secret_arn
}

output "redis_endpoint" {
  description = "Redis primary endpoint"
  value       = module.redis.redis_primary_endpoint
}

output "redis_secret_arn" {
  description = "ARN of Secrets Manager secret containing Redis connection info"
  value       = module.redis.secrets_manager_secret_arn
}

output "s3_backups_bucket" {
  description = "S3 bucket for backups"
  value       = module.s3_backups.bucket_id
}

output "s3_logs_bucket" {
  description = "S3 bucket for logs"
  value       = module.s3_logs.bucket_id
}

output "configure_kubectl" {
  description = "Command to configure kubectl"
  value       = "aws eks update-kubeconfig --region ${var.aws_region} --name ${module.eks.cluster_name}"
}

output "next_steps" {
  description = "Next steps after infrastructure provisioning"
  value = <<-EOT
    Infrastructure provisioned successfully!

    Next steps:
    1. Configure kubectl: ${self.configure_kubectl}
    2. Retrieve database credentials: aws secretsmanager get-secret-value --secret-id ${module.rds.secrets_manager_secret_arn}
    3. Retrieve Redis credentials: aws secretsmanager get-secret-value --secret-id ${module.redis.secrets_manager_secret_arn}
    4. Deploy Kubernetes resources: cd ../../../devops/k8s && kubectl apply -f namespaces/
    5. Install monitoring stack: cd ../../../devops/helm && make install-monitoring
    6. Deploy application: make deploy-prod
  EOT
}
