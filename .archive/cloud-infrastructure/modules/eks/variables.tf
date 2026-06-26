variable "cluster_name" {
  description = "Name of the EKS cluster"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "vpc_id" {
  description = "VPC ID where EKS cluster will be created"
  type        = string
}

variable "private_subnet_ids" {
  description = "List of private subnet IDs for EKS nodes"
  type        = list(string)
}

variable "public_subnet_ids" {
  description = "List of public subnet IDs for EKS control plane"
  type        = list(string)
}

variable "kubernetes_version" {
  description = "Kubernetes version to use"
  type        = string
  default     = "1.28"
}

variable "enable_public_access" {
  description = "Enable public API server endpoint"
  type        = bool
  default     = true
}

variable "public_access_cidrs" {
  description = "List of CIDR blocks allowed to access public API endpoint"
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "cluster_log_types" {
  description = "List of control plane logging types to enable"
  type        = list(string)
  default     = ["api", "audit", "authenticator", "controllerManager", "scheduler"]
}

variable "kms_key_arn" {
  description = "ARN of KMS key for envelope encryption of secrets"
  type        = string
  default     = ""
}

variable "node_disk_size" {
  description = "Disk size for worker nodes (GB)"
  type        = number
  default     = 50
}

# General Node Group
variable "node_group_general_instance_types" {
  description = "Instance types for general node group"
  type        = list(string)
  default     = ["t3.medium", "t3a.medium"]
}

variable "node_group_general_desired_size" {
  description = "Desired number of nodes in general node group"
  type        = number
  default     = 2
}

variable "node_group_general_min_size" {
  description = "Minimum number of nodes in general node group"
  type        = number
  default     = 1
}

variable "node_group_general_max_size" {
  description = "Maximum number of nodes in general node group"
  type        = number
  default     = 10
}

# Worker Node Group (for Celery)
variable "enable_worker_node_group" {
  description = "Enable separate node group for workers"
  type        = bool
  default     = true
}

variable "node_group_workers_instance_types" {
  description = "Instance types for worker node group"
  type        = list(string)
  default     = ["t3.large", "t3a.large"]
}

variable "node_group_workers_desired_size" {
  description = "Desired number of nodes in worker node group"
  type        = number
  default     = 2
}

variable "node_group_workers_min_size" {
  description = "Minimum number of nodes in worker node group"
  type        = number
  default     = 1
}

variable "node_group_workers_max_size" {
  description = "Maximum number of nodes in worker node group"
  type        = number
  default     = 20
}

variable "workers_use_spot" {
  description = "Use spot instances for worker node group"
  type        = bool
  default     = false
}

variable "common_tags" {
  description = "Common tags to apply to all resources"
  type        = map(string)
  default     = {}
}
