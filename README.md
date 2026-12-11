# Expense Tracker API

A Python-based REST API demonstrating a complete DevOps workflow with automated testing, Docker, GitHub Actions, Kubernetes, Argo CD, Terraform, Prometheus and Grafana.

## 1. Project Overview

The project demonstrates how to build, test, containerize, deploy and monitor an application using modern DevOps practices.

### Architecture

```text
Developer
    |
    v
GitHub Repository (main)
    |
    v
GitHub Actions (CI)
    |
    +--> Automated Tests
    +--> Docker Build
    +--> Smoke Test
    +--> Trivy Security Scan
    |
    v
GitHub Container Registry (GHCR)
    |
    v
Argo CD (GitOps)
    |
    v
Kubernetes Cluster
    |
    +--> Deployment (2 replicas)
    +--> Service
    +--> ConfigMap
    +--> Secret
    |
    v
Application Monitoring
    |
    +--> Prometheus
    +--> Grafana
    +--> Loki / Alloy (optional)
```

## 2. Technologies

| Technology | Purpose |
|---|---|
| Python | Application development |
| Docker | Containerization |
| GitHub Actions | Continuous Integration |
| GHCR | Container image registry |
| Trivy | Security scanning |
| Kubernetes | Container orchestration |
| Argo CD | GitOps deployment |
| Terraform | Infrastructure as Code |
| Prometheus | Metrics collection |
| Grafana | Monitoring dashboards |
| Loki | Log storage (optional) |
| Alloy | Log collection (optional) |

## 3. Project Structure

```text
expense-tracker-api/
├── .github/
│   └── workflows/
├── src/
│   └── server.py
├── tests/
├── scripts/
│   ├── run.sh
│   └── test.sh
├── k8s/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── configmap.yaml
├── argocd/
│   └── application.yaml
├── infra/
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   └── versions.tf
├── monitoring/
│   ├── compose.yaml
│   ├── prometheus.yml
│   ├── alloy/
│   └── grafana/
├── dashboards/
│   └── expense-tracker-dashboard.json
├── Dockerfile
├── requirements.txt
└── README.md
```

## 4. Running Locally

### Requirements

- Python 3
- pip
- Docker (for containerized execution)

Clone the repository:

```bash
git clone https://github.com/perneshbaynuray/expense-tracker-api.git
cd expense-tracker-api
```

Start the application:

```bash
./scripts/run.sh
```

The application uses port 8080 by default.

The port can be configured using the PORT environment variable.

### Application Endpoints

| Endpoint | Description |
|---|---|
| `/` | Application root |
| `/healthz` | Health check |
| `/expenses` | Expense API |
| `/metrics` | Prometheus metrics |

## 5. Testing

Run the automated tests:

```bash
./scripts/test.sh
```

The test suite verifies application endpoints and expected HTTP responses.

## 6. Docker

Build the Docker image:

```bash
docker build -t expense-tracker-api .
```

Run the container:

```bash
docker run -d \
  --name expense-tracker \
  -p 8080:8080 \
  expense-tracker-api
```

Verify:

```bash
docker ps
curl http://localhost:8080/healthz
```

## 7. CI/CD Pipeline

GitHub Actions automates the CI workflow.

The pipeline runs on pushes to `main` and `m4`, and on pull requests.

### Pipeline stages

1. Checkout source code.
2. Set up Python.
3. Install dependencies.
4. Run automated tests.
5. Build Docker image.
6. Run container smoke test.
7. Scan the image using Trivy.
8. Publish the image to GHCR.

Trivy checks for HIGH and CRITICAL vulnerabilities and fails the workflow when such findings are detected.

### Docker image tags

Images are published using the Git commit SHA:

```text
ghcr.io/perneshbaynuray/expense-tracker-api:<COMMIT_SHA>
```

The pipeline also publishes the `latest` tag.

Check workflow status:

```bash
gh run list --repo perneshbaynuray/expense-tracker-api
```

## 8. Kubernetes Deployment

Kubernetes manifests are stored in the `k8s/` directory.

### Resources

| Resource | Configuration |
|---|---|
| Deployment | expense-tracker |
| Replicas | 2 |
| Container port | 8080 |
| Service port | 80 |
| ConfigMap | expense-config |
| Secret | app-secret |

### Security

The Deployment includes:

- Non-root container execution.
- RuntimeDefault seccomp profile.
- Disabled privilege escalation.
- Read-only root filesystem.
- Dropped Linux capabilities.
- CPU and memory requests and limits.
- Readiness and liveness probes.

### Deployment using Argo CD

Argo CD monitors:

- Repository: `perneshbaynuray/expense-tracker-api`
- Branch: `main`
- Directory: `k8s/`
- Namespace: `default`

Apply the Argo CD Application:

```bash
kubectl apply -f argocd/application.yaml
```

Argo CD automatically synchronizes changes from Git.

Automated sync, pruning and self-healing are enabled.

### Updating the application

After a successful CI run:

1. Identify the successfully published image SHA.
2. Update the image field in `k8s/deployment.yaml`.
3. Commit and push the manifest change to `main`.
4. Argo CD detects the change.
5. Kubernetes updates the application Deployment.

Example:

```yaml
image: ghcr.io/perneshbaynuray/expense-tracker-api:<COMMIT_SHA>
```

### Verify deployment

```bash
kubectl get nodes
kubectl get deployments
kubectl get pods -l app=expense-tracker
kubectl get services
kubectl get applications -n argocd
```

Check rollout:

```bash
kubectl rollout status deployment/expense-tracker
```

Expected state: 2 ready replicas.

## 9. Monitoring and Observability

The project includes a local monitoring stack using Docker Compose.

### Start monitoring

```bash
docker compose -f monitoring/compose.yaml up -d --build
```

### Monitoring services

| Service | URL | Purpose |
|---|---|---|
| Application | http://localhost:8080 | API |
| Prometheus | http://localhost:9090 | Metrics |
| Grafana | http://localhost:3000 | Dashboards |

### Prometheus

Prometheus collects application metrics from:

```text
app:8080/metrics
```

Scrape interval: 15 seconds.

Custom metrics:

- `http_requests_total` — HTTP request counter.
- `http_request_duration_seconds` — HTTP request duration histogram.

### Grafana

Grafana visualizes application metrics using a provisioned dashboard.

Dashboard panels include:

- Requests per second by route.
- HTTP 5xx error rate.
- Request latency (p95).
- Service availability.

The local Grafana configuration uses anonymous administrator access. It is intended for local development only and must not be exposed publicly.

### Optional logging stack

Loki and Alloy can be started using the optional logs profile:

```bash
docker compose -f monitoring/compose.yaml --profile logs up -d --build
```

Alloy collects container logs and forwards them to Loki.

### Stop monitoring

```bash
docker compose -f monitoring/compose.yaml down
```

Note: This Docker Compose monitoring stack runs separately from the Kubernetes deployment.

## 10. Terraform

The `infra/` directory contains Terraform configuration:

- `main.tf`
- `variables.tf`
- `outputs.tf`
- `versions.tf`

Initialize Terraform:

```bash
cd infra
terraform init
```

Validate configuration:

```bash
terraform validate
```

Preview infrastructure changes:

```bash
terraform plan
```

Terraform state files and local provider directories should not be committed to Git.

## 11. Rollback Procedure

The project uses GitOps principles.

Argo CD continuously reconciles Kubernetes with the configuration stored in the `main` branch.

To roll back an application deployment, revert the Git commit that introduced the unwanted image version.

### Step 1. Find the deployment commit

```bash
git log --oneline -- k8s/deployment.yaml
```

### Step 2. Revert the commit

```bash
git revert <COMMIT_SHA>
```

### Step 3. Push the rollback

```bash
git push origin main
```

### Step 4. Verify recovery

```bash
kubectl get applications -n argocd
kubectl rollout status deployment/expense-tracker
kubectl get pods -l app=expense-tracker
```

Argo CD automatically detects the reverted Git configuration and restores the previously declared application version.

Important: Do not use `kubectl rollout undo` as the normal rollback procedure. Argo CD self-healing may restore the version currently defined in Git.

## 12. Repository Information

GitHub Repository:

https://github.com/perneshbaynuray/expense-tracker-api

Container Registry:

ghcr.io/perneshbaynuray/expense-tracker-api

Deployment branch: `main`

Kubernetes directory: `k8s/`

Argo CD configuration: `argocd/`

## 13. Project Goals

This project demonstrates practical DevOps engineering principles:

- Automated testing.
- Secure containerization.
- Continuous Integration.
- GitOps-based deployment.
- Kubernetes orchestration.
- Infrastructure as Code.
- Monitoring and observability.
- Version-controlled rollback and recovery.

The main objective is to establish a reproducible, secure and observable application delivery workflow.
