output "cluster_id" {
  description = "EKS cluster ID"
  value       = aws_eks_cluster.main.id
}

output "cluster_name" {
  description = "EKS cluster name"
  value       = aws_eks_cluster.main.name
}

output "cluster_endpoint" {
  description = "EKS cluster endpoint"
  value       = aws_eks_cluster.main.endpoint
}

output "cluster_certificate_authority_data" {
  description = "EKS cluster certificate authority data"
  value       = aws_eks_cluster.main.certificate_authority[0].data
}

output "cluster_security_group_id" {
  description = "Security group ID attached to the EKS cluster"
  value       = aws_security_group.cluster.id
}

output "node_security_group_id" {
  description = "Security group ID attached to the EKS nodes"
  value       = aws_security_group.nodes.id
}

output "oidc_provider_arn" {
  description = "ARN of the OIDC Provider for EKS"
  value       = aws_iam_openid_connect_provider.cluster.arn
}

output "oidc_provider_url" {
  description = "URL of the OIDC Provider for EKS"
  value       = aws_iam_openid_connect_provider.cluster.url
}

output "cluster_autoscaler_policy_arn" {
  description = "ARN of the cluster autoscaler IAM policy"
  value       = aws_iam_policy.cluster_autoscaler.arn
}

output "node_role_arn" {
  description = "ARN of the IAM role used by nodes"
  value       = aws_iam_role.nodes.arn
}

output "general_node_group_id" {
  description = "ID of the general node group"
  value       = aws_eks_node_group.general.id
}

output "worker_node_group_id" {
  description = "ID of the worker node group"
  value       = var.enable_worker_node_group ? aws_eks_node_group.workers[0].id : null
}
