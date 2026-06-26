# FlowPilot Local Development Infrastructure
# Manages Minikube cluster and Kubernetes resources

terraform {
  required_version = ">= 1.0"
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.23"
    }
    null = {
      source  = "hashicorp/null"
      version = "~> 3.2"
    }
  }
}

# Start Minikube cluster
resource "null_resource" "start_minikube" {
  provisioner "local-exec" {
    command = <<-EOT
      if ! minikube status > /dev/null 2>&1; then
        echo "🚀 Starting Minikube cluster..."
        minikube start --driver=docker --cpus=4 --memory=8192
        minikube addons enable ingress
        minikube addons enable metrics-server
        echo "✅ Minikube started successfully!"
      else
        echo "✅ Minikube cluster already running"
      fi
    EOT
  }

  provisioner "local-exec" {
    when    = destroy
    command = "echo '⏸️  To stop Minikube: minikube stop'"
  }
}

# Configure kubectl context
resource "null_resource" "configure_kubectl" {
  depends_on = [null_resource.start_minikube]

  provisioner "local-exec" {
    command = "kubectl config use-context minikube"
  }
}

# Configure Kubernetes provider
provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "minikube"
}

# Create namespace for FlowPilot development
resource "kubernetes_namespace" "flowpilot_dev" {
  depends_on = [null_resource.configure_kubectl]

  metadata {
    name = "flowpilot-dev"
    labels = {
      environment = "local"
      managed-by  = "terraform"
      app         = "flowpilot"
    }
  }
}

# Create namespace for monitoring
resource "kubernetes_namespace" "monitoring" {
  depends_on = [null_resource.configure_kubectl]

  metadata {
    name = "monitoring"
    labels = {
      environment = "local"
      managed-by  = "terraform"
    }
  }
}

# Output information
output "cluster_status" {
  value = "✅ Minikube cluster ready!"
}

output "namespace" {
  value = kubernetes_namespace.flowpilot_dev.metadata[0].name
}

output "next_steps" {
  value = <<-EOT

    ✅ Infrastructure ready!

    Next steps:
    1. Deploy FlowPilot: make local-k8s-deploy
    2. Check pods: kubectl get pods -n flowpilot-dev
    3. Access services: minikube service list -n flowpilot-dev

    Useful commands:
    - kubectl config set-context --current --namespace=flowpilot-dev
    - kubectl get all
    - minikube dashboard
  EOT
}
