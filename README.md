# Kubernetes Flask + MongoDB Visitor Counter

A containerized Python Flask web application deployed on a local Kubernetes (**Minikube**) cluster, backed by a persistent **MongoDB** database. This project demonstrates an end-to-end cloud-native workflow—from containerizing a microservice to orchestrating multi-replica deployments, secure secret management, health checks, and stateful storage.

---

## Architecture & Kubernetes Resources

* **Flask Application (`visitor-deployment`)**: Runs 2 replicas behind a `NodePort` Service (`visitor-service`), load-balancing traffic across pods.
* **Configuration & Secrets**: Injects non-sensitive settings via `ConfigMap` (`visitor-config`) and sensitive credentials/connection strings via `Secret` (`visitor-secret`, `mongo-secret`), kept out of version control using `.gitignore`.
* **Health Checks**: Uses HTTP `livenessProbe` and `readinessProbe` endpoints (`/health`) that verify both application responsiveness and active MongoDB connectivity.
* **Stateful Database (`mongo-deployment`)**: Runs MongoDB 7.0 exposed internally via a `ClusterIP` Service (`mongo-service`), mounted to a `PersistentVolumeClaim` (`mongo-pvc`) so visitor counts survive pod restarts.

---

## Project Structure

```text
k8s-task/
├── app.py                  # Flask REST API & MongoDB atomic counter logic
├── requirements.txt        # Python dependencies (Flask, PyMongo)
├── Dockerfile              # Container image definition
├── secrets.example.yaml    # Template for Kubernetes Secrets (safe to commit)
├── mongo-manifest.yaml     # MongoDB PVC, Deployment, and ClusterIP Service
├── k8s-manifest.yaml       # Flask ConfigMap, Deployment, and NodePort Service
├── .gitignore              # Excludes secrets.yaml and local environment files
└── README.md               # Project documentation
```

---

## Prerequisites

* [Minikube](https://k8s.io)
* [kubectl](https://kubernetes.io)
* [Docker](https://docker.com)

---

## Quick Start

### 1. Start Minikube
```bash
minikube start
kubectl config use-context minikube
```

### 2. Configure Kubernetes Secrets
Copy the example secrets template to `secrets.yaml` (which is ignored by Git) and replace the `CHANGE_ME` placeholders with your desired database credentials:
```bash
cp secrets.example.yaml secrets.yaml
```
Apply the secrets to your cluster:
```bash
kubectl apply -f secrets.yaml
```

### 3. Build the Application Image Inside Minikube
```bash
minikube image build -t visitor-app:2.0 .
```

### 4. Deploy MongoDB
Apply the database manifest and wait until the MongoDB pod reaches `1/1 Running`:
```bash
kubectl apply -f mongo-manifest.yaml
kubectl get pods -w
```

### 5. Deploy the Flask Application
```bash
kubectl apply -f k8s-manifest.yaml
kubectl get pods
```

### 6. Access & Test the Application
Open a tunnel to the service in your browser:
```bash
minikube service visitor-service
```

#### Verify Functionality:
1. **Load Balancing & Persistence**: Refresh the page multiple times—`total_persistent_visits` increments sequentially while `served_by_pod` alternates between replicas.
2. **Self-Healing & Data Durability**: Delete all running pods and refresh the browser once Kubernetes recreates them:
   ```bash
   kubectl delete pods --all
   ```
   The visitor counter resumes seamlessly from its previous value.

---

## Cleanup

Remove all Kubernetes resources and stop the local cluster:
```bash
kubectl delete -f k8s-manifest.yaml
kubectl delete -f mongo-manifest.yaml
kubectl delete -f secrets.yaml
minikube stop
```
