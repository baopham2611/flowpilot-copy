# Input variables for Terraform configuration

variable "namespace" {
  description = "Kubernetes namespace for the application"
  type        = string
  default     = "flowpilot-dev"
}

variable "environment" {
  description = "Environment name (dev, staging, production)"
  type        = string
  default     = "dev"
}

variable "cluster_name" {
  description = "Name of the Kubernetes cluster"
  type        = string
  default     = "minikube"
}
