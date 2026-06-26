pipeline {
    agent any

    environment {
        // Docker image names
        BACKEND_IMAGE = "flowpilot-backend"
        FRONTEND_IMAGE = "flowpilot-frontend"
        WORKER_IMAGE = "flowpilot-worker"
        IMAGE_TAG = "${env.BUILD_NUMBER}"

        // Kubernetes namespace
        K8S_NAMESPACE = "flowpilot-dev"
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out code from repository...'
                checkout scm
            }
        }

        stage('Build Backend Image') {
            steps {
                script {
                    echo "Building Backend Docker image..."
                    sh """
                        cd backend
                        docker build -t ${BACKEND_IMAGE}:${IMAGE_TAG} -t ${BACKEND_IMAGE}:latest .
                    """
                }
            }
        }

        stage('Build Frontend Image') {
            steps {
                script {
                    echo "Building Frontend Docker image..."
                    sh """
                        cd frontend
                        docker build -t ${FRONTEND_IMAGE}:${IMAGE_TAG} -t ${FRONTEND_IMAGE}:latest .
                    """
                }
            }
        }

        stage('Build Worker Image') {
            steps {
                script {
                    echo "Building Worker Docker image (same as backend)..."
                    sh """
                        cd backend
                        docker build -t ${WORKER_IMAGE}:${IMAGE_TAG} -t ${WORKER_IMAGE}:latest .
                    """
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                script {
                    echo "Deploying to Kubernetes namespace: ${K8S_NAMESPACE}"

                    // Update image tags in deployment files
                    sh """
                        # Update backend deployment
                        sed -i 's|image: .*backend.*|image: ${BACKEND_IMAGE}:${IMAGE_TAG}|g' devops/k8s/local/apps/backend.yaml

                        # Update frontend deployment
                        sed -i 's|image: .*frontend.*|image: ${FRONTEND_IMAGE}:${IMAGE_TAG}|g' devops/k8s/local/apps/frontend.yaml

                        # Update worker deployment
                        sed -i 's|image: .*worker.*|image: ${WORKER_IMAGE}:${IMAGE_TAG}|g' devops/k8s/local/apps/worker.yaml
                    """

                    // Apply Kubernetes manifests
                    sh """
                        kubectl apply -f devops/k8s/local/base/namespace.yaml
                        kubectl apply -f devops/k8s/local/base/configmap.yaml
                        kubectl apply -f devops/k8s/local/base/secrets.yaml
                        kubectl apply -f devops/k8s/local/apps/postgres.yaml
                        kubectl apply -f devops/k8s/local/apps/redis.yaml
                        kubectl apply -f devops/k8s/local/apps/backend.yaml
                        kubectl apply -f devops/k8s/local/apps/worker.yaml
                        kubectl apply -f devops/k8s/local/apps/frontend.yaml
                    """

                    // Wait for rollout to complete
                    sh """
                        echo "Waiting for deployments to be ready..."
                        kubectl rollout status deployment/backend -n ${K8S_NAMESPACE} --timeout=5m
                        kubectl rollout status deployment/worker -n ${K8S_NAMESPACE} --timeout=5m
                        kubectl rollout status deployment/frontend -n ${K8S_NAMESPACE} --timeout=5m
                    """
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                script {
                    echo "Verifying deployment..."
                    sh """
                        echo "=== Pods Status ==="
                        kubectl get pods -n ${K8S_NAMESPACE}

                        echo "\\n=== Services Status ==="
                        kubectl get services -n ${K8S_NAMESPACE}

                        echo "\\n=== Deployment Status ==="
                        kubectl get deployments -n ${K8S_NAMESPACE}
                    """
                }
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully! ✅'
            echo "Deployed images with tag: ${IMAGE_TAG}"
        }
        failure {
            echo 'Pipeline failed! ❌'
        }
        always {
            echo 'Cleaning up...'
            // Optional: Clean up old Docker images
            sh """
                echo "Current Docker images:"
                docker images | grep flowpilot || true
            """
        }
    }
}
