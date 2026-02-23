# SAP Kyma FastAPI Task Manager - AI Agent Instructions

## Project Overview
This is a learning/onboarding project for deploying a FastAPI Task Manager API to SAP Kyma (Kubernetes-based). The app demonstrates container-first development patterns and RESTful API design for SAP BTP environments.

## Architecture
- **FastAPI App**: RESTful API for task management ([main.py](../main.py)) listening on port 8080
- **Web Server**: Uvicorn ASGI server in production (Docker)
- **Data Store**: In-memory task list (no persistence - ephemeral)
- **Deployment Target**: SAP Kyma cluster (Kubernetes with Istio service mesh)
- **Ingress**: Kyma APIRule v2 for external exposure (gateway.kyma-project.io/v2)

## API Endpoints
- `GET /` - Root endpoint, returns status
- `GET /ready` - Kubernetes readiness probe
- `GET /healthz` - Kubernetes liveness probe
- `GET /tasks` - Retrieve all tasks
- `POST /tasks` - Create new task (accepts JSON: `{id, title, completed}`)
- `DELETE /tasks/{task_id}` - Delete task by ID

## Critical Workflows

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Test locally with Uvicorn dev server
uvicorn main:app --reload --host 0.0.0.0 --port 8080

# Test with Docker (production-like)
docker build -t taskmanager:latest .
docker run -p 8080:8080 taskmanager:latest
```

### Deployment to Kyma
1. **Build & Push**: Tag with registry `<registry>/<image>:latest` then push
2. **Update Image**: Change `image:` field in [deployment.yaml](../deployment.yaml#L18) to match pushed image (replace `<YOUR_REGISTRY>/<YOUR_IMAGE>`)
3. **Update APIRule Host**: Change hostname in [apirule.yaml](../apirule.yaml#L6) from `taskmanager.c1f7c4c.kyma.ondemand.com` to your Kyma cluster domain
4. **Deploy**: `kubectl apply -f deployment.yaml -f service.yaml -f apirule.yaml`
5. **Fallback**: If APIRule CRD issues occur, use `kubectl port-forward svc/taskmanager-service 8080:80`

## SAP/Kyma-Specific Patterns

### Istio Sidecar Injection
The deployment includes `sidecar.istio.io/inject: "true"` annotation ([deployment.yaml](../deployment.yaml#L12-L13)). This is REQUIRED for Kyma service mesh integration - do not remove.

### Health Check Endpoints (Kubernetes Probes)
Both `/ready` and `/healthz` endpoints must return HTTP 200 for the deployment to stabilize:
- **Readiness** (`initialDelaySeconds: 5`): Pod traffic enabled after 5s
- **Liveness** (`initialDelaySeconds: 15`): Pod restarted if unhealthy after 15s
These are automatically implemented in [main.py](../main.py) - no configuration needed.

### APIRule Configuration
- Uses Kyma v2 API (`gateway.kyma-project.io/v2`) not v1
- Host format: `<app-name>.<cluster-id>.kyma.ondemand.com` (replace with your cluster ID)
- Default gateway: `kyma-system/kyma-gateway`
- HTTP methods must match API (`GET`, `POST`, `DELETE` allowed)
- Service name must match Service resource name exactly ([apirule.yaml](../apirule.yaml#L9) → [service.yaml](../service.yaml#L4))

### Service & Port Mapping
Standard Kubernetes pattern with this chain:
- APIRule → Service port 80 → Container targetPort 8080
- Service selector `app: taskmanager` must match Deployment labels

## Project Conventions

### File Organization
- [main.py](../main.py): Entry point, all API routes defined here
- Root-level YAMLs (deployment.yaml, service.yaml, apirule.yaml) are authoritative Kubernetes manifests
- `k8s/` directory exists but is currently empty - root YAMLs are used instead

### Dependency Management
- Pin all dependencies in [requirements.txt](../requirements.txt) with exact versions
- FastAPI: 0.104.1 (async framework)
- Uvicorn: 0.24.0 (ASGI server)
- Pydantic: 2.5.0 (data validation)

### Data Storage
- Tasks stored in memory as Python list - lost on pod restart
- For production persistence, integrate Redis/PostgreSQL and update `tasks` variable handling

### Image Registry
Current Dockerfile uses placeholder `<YOUR_REGISTRY>/<YOUR_IMAGE>`. When deploying:
- Always update to your own registry before deployment
- Build, tag, and push in sequence: `docker build`, `docker tag`, `docker push`

## Common Modifications

When adding new endpoints to [main.py](../main.py):
```python
@app.get("/new-endpoint")
async def new_handler():
    return {"message": "Response"}
```
Use `async` functions for better Uvicorn performance with I/O operations.

When adding dependencies:
1. Add to [requirements.txt](../requirements.txt) with pinned version
2. Rebuild Docker image (no hot-reload in container)

When troubleshooting Kyma access:
1. Check APIRule status: `kubectl get apirule taskmanager-apirule`
2. Verify service endpoints: `kubectl get endpoints taskmanager-service`
3. Verify pod logs: `kubectl logs deployment/taskmanager -f`
4. Use port-forward for local testing: `kubectl port-forward svc/taskmanager-service 8080:80`
