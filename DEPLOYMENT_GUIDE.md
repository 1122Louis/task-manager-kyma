# SAP Kyma Deployment Guide - Task Manager API

## Prerequisites
- Docker installed and authenticated with your registry
- `kubectl` configured with Kyma cluster access
- Kubeconfig file downloaded from SAP BTP Kyma console
- Python 3.11+ (for local testing)

## Files Overview

| File | Purpose |
|------|---------|
| `main.py` | FastAPI application with health checks |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Container image definition |
| `deployment.yaml` | Kubernetes deployment manifest |
| `service.yaml` | Kubernetes service manifest |
| `apirule.yaml` | Kyma API gateway routing (v2) |

## Step-by-Step Deployment

### Step 1: Build Docker Image
```bash
docker build -t <YOUR_REGISTRY>/<YOUR_IMAGE>:latest .
```

**Example:**
```bash
docker build -t docker.io/1122louis/taskmanager:latest .
```

### Step 2: Push to Registry
```bash
docker push <YOUR_REGISTRY>/<YOUR_IMAGE>:latest
```

### Step 3: Update Deployment Files

**Update `deployment.yaml` - Line 18:**
```yaml
image: <YOUR_REGISTRY>/<YOUR_IMAGE>:latest
```

**Example:**
```yaml
image: docker.io/1122louis/taskmanager:latest
```

**Update `apirule.yaml` - Line 6:**
```yaml
- taskmanager.<CLUSTER_ID>.kyma.ondemand.com
```

**Example:**
```yaml
- taskmanager.c-5c8ea52.kyma.ondemand.com
```

### Step 4: Configure Kubeconfig
```powershell
# Download from SAP BTP Console → Kyma → Kubeconfig
# Save to: C:\Users\<user>\.kube\config

$env:KUBECONFIG = "C:\Users\<user>\.kube\config"
```

### Step 5: Enable Istio Sidecar Injection
This is **critical** for Kyma service mesh integration:

```bash
kubectl label namespace default istio-injection=enabled --overwrite
```

### Step 6: Deploy to Kyma
```bash
kubectl apply -f deployment.yaml -f service.yaml -f apirule.yaml
```

### Step 7: Verify Deployment
```bash
# Check pods (should show 2/2 Ready = app + istio sidecar)
kubectl get pods

# Check APIRule status (should show "Ready")
kubectl get apirule

# View pod logs
kubectl logs deployment/taskmanager -f

# Check service endpoints
kubectl get endpoints taskmanager-service
```

## Accessing Your Application

Once deployment is successful and APIRule shows "Ready":

- **API Documentation:** `https://taskmanager.<CLUSTER_ID>.kyma.ondemand.com/docs`
- **API Endpoint:** `https://taskmanager.<CLUSTER_ID>.kyma.ondemand.com`
- **Tasks Endpoint:** `https://taskmanager.<CLUSTER_ID>.kyma.ondemand.com/tasks`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root status |
| GET | `/ready` | Readiness probe |
| GET | `/healthz` | Liveness probe |
| GET | `/tasks` | List all tasks |
| POST | `/tasks` | Create new task |
| DELETE | `/tasks/{task_id}` | Delete task by ID |

### Example: Create a Task
```bash
curl -X POST "https://taskmanager.<CLUSTER_ID>.kyma.ondemand.com/tasks" \
  -H "Content-Type: application/json" \
  -d '{"id": 1, "title": "Learn Kyma", "completed": false}'
```

## Troubleshooting

### Pod shows InvalidImageName error
```bash
kubectl describe pod <pod-name>
# Fix: Update deployment.yaml with correct image reference
# Re-run: kubectl apply -f deployment.yaml
```

### APIRule shows Error status
```bash
kubectl describe apirule taskmanager-apirule
# Common cause: Istio sidecar not injected
# Fix: Restart pods after enabling istio-injection label
kubectl rollout restart deployment/taskmanager
```

### Pod shows CrashLoopBackOff
```bash
kubectl logs deployment/taskmanager
# Check for missing dependencies or configuration errors
```

### Timeout errors accessing the app
```bash
# Check if pod is ready (2/2)
kubectl get pods

# Check service endpoints
kubectl get endpoints taskmanager-service

# Verify firewall/network access to cluster
```

## Cleanup

### Delete from Kyma
```bash
kubectl delete deployment taskmanager
kubectl delete service taskmanager-service
kubectl delete apirule taskmanager-apirule
```

### Delete Docker Image Locally
```bash
docker rmi <YOUR_REGISTRY>/<YOUR_IMAGE>:latest
```

### Delete from Docker Hub
1. Go to https://hub.docker.com
2. Navigate to your repository
3. Delete repository

## Key Concepts

### Istio Sidecar Injection
- **What:** Automatically injects an Istio proxy sidecar into each pod
- **Why:** Required for Kyma service mesh integration
- **How:** Enable with label: `istio-injection=enabled`

### Health Probes
- **Readiness Probe:** Tells Kubernetes when pod is ready for traffic (5s delay)
- **Liveness Probe:** Tells Kubernetes when to restart pod if unhealthy (15s delay)
- **Endpoints:** `/ready` and `/healthz`

### API Gateway v2
- **Version:** Uses Kyma's new v2 gateway API
- **Gateway:** `kyma-system/kyma-gateway` (default)
- **Authentication:** `noAuth: true` for public endpoints

### Port Mapping
```
APIRule (port 80) → Service (port 80) → Container (port 8080)
```

## Success Criteria

✅ Deployment created  
✅ Pod running (2/2 Ready)  
✅ Service created  
✅ APIRule created  
✅ APIRule status: Ready  
✅ App accessible via HTTPS URL  
✅ API endpoints responding  

## Notes

- Tasks are stored in-memory (lost on pod restart)
- For production, integrate Redis/PostgreSQL for persistence
- All communication is over HTTPS with self-signed certificates
- Image stored on Docker Hub is persistent; local storage is ephemeral
