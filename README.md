# SAP Kyma FastAPI Task Manager

A containerized FastAPI Task Manager application designed for deployment on SAP Kyma (Kubernetes with Istio service mesh).

## Overview

This project demonstrates container-first development patterns and RESTful API design for SAP Business Technology Platform (BTP) Kyma environments.

### Architecture
- **Framework:** FastAPI with Uvicorn ASGI server
- **Runtime:** Python 3.11
- **Deployment:** Kubernetes on SAP Kyma
- **Service Mesh:** Istio (automatic sidecar injection)
- **Storage:** In-memory (ephemeral)

## Project Structure

```
.
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── Dockerfile             # Container image definition
├── deployment.yaml        # Kubernetes deployment
├── service.yaml          # Kubernetes service
├── apirule.yaml          # Kyma API gateway routing
├── README.md             # This file
└── DEPLOYMENT_GUIDE.md   # Detailed deployment instructions
```

## Quick Start

### Local Development

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run development server:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Access API docs:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Local Docker Testing

```bash
docker build -t taskmanager:latest .
docker run -p 8080:8080 taskmanager:latest
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API status |
| GET | `/ready` | Kubernetes readiness probe |
| GET | `/healthz` | Kubernetes liveness probe |
| GET | `/tasks` | List all tasks |
| POST | `/tasks` | Create new task |
| DELETE | `/tasks/{task_id}` | Delete task by ID |

### Request/Response Examples

**Get all tasks:**
```bash
curl http://localhost:8000/tasks
```

**Create a task:**
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"id": 1, "title": "Learn Kyma", "completed": false}'
```

**Delete a task:**
```bash
curl -X DELETE http://localhost:8000/tasks/1
```

## Kyma Deployment

### Prerequisites
- Docker registry access (Docker Hub, ACR, etc.)
- SAP BTP Kyma cluster
- `kubectl` CLI
- Downloaded kubeconfig file

### Deployment Steps

1. **Build and push image:**
   ```bash
   docker build -t <REGISTRY>/<IMAGE>:latest .
   docker push <REGISTRY>/<IMAGE>:latest
   ```

2. **Configure manifests:**
   - Update `deployment.yaml` image field
   - Update `apirule.yaml` hostname with cluster domain

3. **Apply manifests:**
   ```bash
   $env:KUBECONFIG = "path/to/kubeconfig"
   kubectl label namespace default istio-injection=enabled --overwrite
   kubectl apply -f deployment.yaml -f service.yaml -f apirule.yaml
   ```

4. **Verify deployment:**
   ```bash
   kubectl get pods      # Should show 2/2 Ready
   kubectl get apirule   # Should show Ready
   ```

5. **Access application:**
   ```
   https://taskmanager.<CLUSTER_ID>.kyma.ondemand.com/docs
   ```

For detailed deployment instructions, see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).

## SAP Kyma-Specific Features

### Istio Sidecar Injection
All pod deployments require Istio sidecar injection for service mesh integration:
- Annotation: `sidecar.istio.io/inject: "true"`
- Namespace label: `istio-injection=enabled`

### Health Checks
- **Readiness Probe:** `/ready` endpoint checks if service is ready for traffic
- **Liveness Probe:** `/healthz` endpoint checks if service is healthy
- Probes are configured in `deployment.yaml`

### API Gateway (APIRule)
Uses Kyma's v2 API gateway:
- Handles TLS termination
- Routes traffic to service on port 80
- Service routes to container port 8080

## Configuration

### Environment Variables
- `PORT`: Container port (default: 8080)

### Kubernetes Probes
- **Readiness:** 5s initial delay, 10s timeout
- **Liveness:** 15s initial delay, 20s timeout

### Service Mesh
- **Namespace Label:** `istio-injection=enabled`
- **Pod Annotation:** `sidecar.istio.io/inject: "true"`

## Data Storage

Currently uses in-memory storage (`List[Task]`). For production use, integrate:
- Redis for caching
- PostgreSQL for persistence
- MongoDB for document storage

## Dependencies

| Package | Version | Purpose |
|---------|---------|----------|
| fastapi | 0.104.1 | Web framework |
| uvicorn | 0.24.0 | ASGI server |
| pydantic | 2.5.0 | Data validation |

## Troubleshooting

### Pod not starting
```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name>
```

### API not accessible
```bash
# Verify APIRule status
kubectl describe apirule taskmanager-apirule

# Check pod readiness
kubectl get pods
```

### Service mesh issues
```bash
# Verify sidecar injection
kubectl get pod <pod-name> -o jsonpath='{.spec.containers[*].name}'
# Should show: taskmanager, istio-proxy
```

## Cleanup

```bash
# Delete from Kyma
kubectl delete deployment taskmanager
kubectl delete service taskmanager-service
kubectl delete apirule taskmanager-apirule

# Delete local Docker image
docker rmi <REGISTRY>/<IMAGE>:latest
```

## Best Practices

✅ Always include health check endpoints  
✅ Use Istio sidecar injection for production  
✅ Pin all dependencies with exact versions  
✅ Use namespace labels for service mesh features  
✅ Monitor pod logs for errors  
✅ Test locally before deploying to Kyma  
✅ Use APIRule v2 (not deprecated v1)  

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SAP Kyma Documentation](https://kyma-project.io/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Istio Documentation](https://istio.io/latest/docs/)

## License

MIT

## Support

For issues or questions:
1. Check [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions
2. Review pod logs: `kubectl logs deployment/taskmanager -f`
3. Verify manifests match your cluster configuration

A learning/onboarding project demonstrating how to deploy a FastAPI Task Manager API to SAP Kyma (Kubernetes-based). This project showcases container-first development patterns and RESTful API design for SAP BTP environments.

## 📋 Project Overview

This repository contains a minimal FastAPI application for task management that demonstrates:
- **Modern async Python** with FastAPI framework
- **Containerization** with Docker for production-like local testing
- **Kubernetes deployment** to SAP Kyma cluster
- **Health check probes** for Kubernetes readiness/liveness checks
- **Istio service mesh integration** with automatic sidecar injection

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SAP Kyma Cluster                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  APIRule (gateway.kyma-project.io/v2)               │  │
│  │  ↓                                                    │  │
│  │  Service (taskmanager-service:80)                   │  │
│  │  ↓                                                    │  │
│  │  Deployment Pod (Port 8080)                         │  │
│  │  ├─ FastAPI App (uvicorn server)                    │  │
│  │  └─ Istio Sidecar (injected automatically)          │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

**Key Components:**
- **FastAPI App** ([main.py](main.py)): RESTful API with built-in OpenAPI documentation
- **Web Server**: Uvicorn ASGI server (production-ready)
- **Data Store**: In-memory task list (ephemeral - lost on pod restart)
- **Deployment Target**: SAP Kyma cluster
- **Ingress Controller**: Kyma APIRule v2 for external HTTP exposure

## 🔌 API Endpoints

All endpoints are documented at http://localhost:8080/docs (Swagger UI)

| Method | Endpoint | Description | Example |
|--------|----------|-------------|---------|
| `GET` | `/` | Health status | `{"message": "Task Manager API is running"}` |
| `GET` | `/ready` | Kubernetes readiness probe | `{"status": "ready"}` |
| `GET` | `/healthz` | Kubernetes liveness probe | `{"status": "healthy"}` |
| `GET` | `/tasks` | Retrieve all tasks | `[{"id": 1, "title": "Learn Kyma", "completed": false}]` |
| `POST` | `/tasks` | Create new task | Body: `{"id": 1, "title": "My Task", "completed": false}` |
| `DELETE` | `/tasks/{task_id}` | Delete task by ID | `{"message": "Task deleted"}` |

## 🚀 Quick Start

### Local Development (Fastest)

**Prerequisites**: Python 3.11+, pip

```bash
# 1. Create and activate virtual environment (optional but recommended)
python -m venv .venv
source .venv/Scripts/activate  # On Windows
# or
source .venv/bin/activate      # On macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run with Uvicorn dev server (auto-reload on code changes)
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

**Access the app:**
- API: http://localhost:8080/
- Interactive Docs: http://localhost:8080/docs
- Alternative Docs: http://localhost:8080/redoc

### Docker (Production-like Testing)

**Prerequisites**: Docker installed and running

```bash
# 1. Build the image
docker build -t taskmanager:latest .

# 2. Run the container
docker run -p 8080:8080 taskmanager:latest

# 3. Test the app
curl http://localhost:8080/
```

The container runs Uvicorn in production mode (no auto-reload).

## 📦 Project Structure

```
.
├── main.py                 # FastAPI application (all routes)
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker image definition
├── deployment.yaml         # Kubernetes Deployment manifest
├── service.yaml            # Kubernetes Service manifest
├── apirule.yaml            # Kyma APIRule for external access
├── README.md              # This file
└── k8s/                   # (Empty - root YAMLs are used instead)
```

## 📚 Dependencies

All dependencies are pinned to exact versions in [requirements.txt](requirements.txt):

```
fastapi              # Modern async web framework
uvicorn              # ASGI server
pydantic             # Data validation with type hints
```

Run `pip list` to check installed versions.

## 🐳 Docker Deployment

### Building and Running Locally

```bash
# Build with a tag
docker build -t <your-registry>/taskmanager:latest .

# Test locally
docker run -p 8080:8080 <your-registry>/taskmanager:latest

# Test endpoints
curl http://localhost:8080/tasks
curl -X POST http://localhost:8080/tasks \
  -H "Content-Type: application/json" \
  -d '{"id": 1, "title": "Test Task", "completed": false}'
```

### Pushing to Registry

```bash
# Tag the image with your registry
docker tag taskmanager:latest <your-registry>/taskmanager:latest

# Push to registry (Docker Hub, private registry, etc.)
docker push <your-registry>/taskmanager:latest
```

**Important**: Replace `<your-registry>` with your actual registry URL (e.g., `docker.io/myusername`, `gcr.io/my-project`, or private registry).

## ☸️ Kubernetes / Kyma Deployment

### Prerequisites
- Access to a SAP Kyma cluster
- `kubectl` configured to connect to your cluster (`kubeconfig` setup)
- Docker image pushed to a registry accessible from your cluster

### Step-by-Step Deployment

**1. Update the image in [deployment.yaml](deployment.yaml#L18)**

Replace `<YOUR_REGISTRY>/<YOUR_IMAGE>:latest` with your actual image:

```yaml
image: docker.io/myusername/taskmanager:latest
```

**2. Update the APIRule host in [apirule.yaml](apirule.yaml#L6)**

Replace the cluster domain with yours:

```yaml
hosts:
  - taskmanager.<your-cluster-id>.kyma.ondemand.com
```

Find your cluster ID from your Kyma dashboard or by checking existing resources:
```bash
kubectl get apirule -A
```

**3. Deploy all manifests**

```bash
# Deploy in the current namespace
kubectl apply -f deployment.yaml -f service.yaml -f apirule.yaml

# Or verify what will be deployed first
kubectl apply -f deployment.yaml -f service.yaml -f apirule.yaml --dry-run=client
```

**4. Check deployment status**

```bash
# Check if the pod is running
kubectl get pods -l app=taskmanager

# Check service
kubectl get svc taskmanager-service

# Check APIRule
kubectl get apirule

# View pod logs
kubectl logs deployment/taskmanager -f

# Describe pod for events
kubectl describe pod <pod-name>
```

**5. Access the API**

Once deployed, access it at:
```
https://taskmanager.<your-cluster-id>.kyma.ondemand.com/
```

## 🔍 Kubernetes Probes & Health Checks

The deployment includes two health check endpoints required by Kubernetes:

```yaml
readinessProbe:
  httpGet:
    path: /ready
    port: 8080
  initialDelaySeconds: 5      # Wait 5s before first check
  periodSeconds: 10           # Check every 10s

livenessProbe:
  httpGet:
    path: /healthz
    port: 8080
  initialDelaySeconds: 15     # Wait 15s before first check
  periodSeconds: 20           # Check every 20s
```

- **Readiness**: Pod receives traffic once `/ready` returns 200
- **Liveness**: Pod is restarted if `/healthz` fails

Both endpoints are automatically implemented in [main.py](main.py).

## 🔗 SAP Kyma-Specific Patterns

### Istio Sidecar Injection

The deployment manifest includes:

```yaml
annotations:
  sidecar.istio.io/inject: "true"
```

This annotation **MUST NOT be removed** - it enables Kyma's service mesh integration. Istio sidecars handle:
- Service-to-service communication
- Load balancing
- Traffic policies
- Security policies

### APIRule Configuration

The APIRule uses Kyma v2 API (`gateway.kyma-project.io/v2`):

```yaml
apiVersion: gateway.kyma-project.io/v2
kind: APIRule
metadata:
  name: taskmanager-apirule
spec:
  hosts:
    - taskmanager.<cluster-id>.kyma.ondemand.com
  gateway: kyma-system/kyma-gateway           # Default Kyma gateway
  service:
    name: taskmanager-service                 # Must match Service name
    port: 80                                  # Service listening port
  rules:
    - path: /                                 # All paths
      methods: ["GET", "POST", "DELETE"]      # Allowed methods
      noAuth: true                            # No authentication (demo only)
```

**Important**: In production, replace `noAuth: true` with proper authentication.

### Service-to-Deployment Mapping

The networking chain is:

```
APIRule listener (port 80 on service domain)
    ↓
Kubernetes Service "taskmanager-service" (port 80)
    ↓
Pod Container Port (targetPort 8080)
    ↓
Uvicorn App (listening on 0.0.0.0:8080)
```

Service selector must match Deployment labels:
```yaml
# In Service
selector:
  app: taskmanager

# In Deployment
labels:
  app: taskmanager
```

## 🛠️ Development & Modifications

### Adding New Endpoints

Edit [main.py](main.py) and add new routes:

```python
@app.get("/new-endpoint")
async def new_handler():
    return {"message": "Response"}

@app.post("/new-post-endpoint")
async def create_handler(data: YourModel):
    return {"created": data}
```

Use `async` functions for optimal Uvicorn performance with I/O operations.

**Note**: Changes auto-reload locally but require Docker rebuild for containerized deployments.

### Adding Dependencies

1. Add to [requirements.txt](requirements.txt) with pinned version:
   ```
   requests==2.31.0
   ```

2. Install locally:
   ```bash
   pip install -r requirements.txt
   ```

3. **For Docker deployments**: Rebuild the image:
   ```bash
   docker build -t taskmanager:latest .
   docker push <your-registry>/taskmanager:latest
   kubectl set image deployment/taskmanager taskmanager=<your-registry>/taskmanager:latest
   ```

### In-Memory Data Storage

Tasks are stored in a Python list (ephemeral):

```python
tasks: List[Task] = []
```

**Data is lost when the pod restarts.** For production:
- Integrate Redis for in-memory persistence
- Add PostgreSQL/MySQL for durable storage
- Update task handling logic accordingly

## 🐛 Troubleshooting

### Local Development Issues

**"uvicorn: command not found"**
```bash
# Ensure dependencies are installed
pip install -r requirements.txt

# Or activate virtual environment if using one
source .venv/Scripts/activate
```

**Port 8080 already in use**
```bash
# Use a different port
uvicorn main:app --reload --port 8081
```

**Module import errors**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Docker Issues

**Build fails with Rust/Cargo errors**
```bash
# Use pre-built wheels only
pip install --only-binary :all: -r requirements.txt
```

**Container exits immediately**
```bash
# Check logs
docker logs <container-id>

# Run with interactive terminal to see output
docker run -it taskmanager:latest
```

### Kyma Deployment Issues

**APIRule not creating external route**

Check APIRule status:
```bash
kubectl get apirule
kubectl describe apirule taskmanager-apirule
```

Check events:
```bash
kubectl get events --sort-by='.lastTimestamp'
```

**Pod not reaching Ready state**

Check readiness probe:
```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name>
curl http://<pod-ip>:8080/ready
```

**Cannot reach pod from external URL**

Use port-forward for debugging:
```bash
kubectl port-forward svc/taskmanager-service 8080:80
curl http://localhost:8080/
```

**502 Bad Gateway from APIRule**

Check service endpoints:
```bash
kubectl get endpoints taskmanager-service
kubectl get svc taskmanager-service

# Check pod is running and healthy
kubectl get pods -l app=taskmanager
kubectl logs deployment/taskmanager
```

## 📋 Project Conventions

- **Single entry point**: All routes in [main.py](main.py)
- **Exact version pinning**: [requirements.txt](requirements.txt) specifies exact versions
- **Root-level manifests**: [deployment.yaml](deployment.yaml), [service.yaml](service.yaml), [apirule.yaml](apirule.yaml) are authoritative (k8s/ directory is unused)
- **Placeholder registry**: Always replace `<YOUR_REGISTRY>/<YOUR_IMAGE>` before deployment

## 📖 References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [SAP Kyma Documentation](https://kyma-project.io/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Docker Documentation](https://docs.docker.com/)

## 📝 Notes

- This is a **learning project** for SAP BTP onboarding
- Tasks are stored **in-memory only** - not persisted to database
- For **production use**, add:
  - Database integration (PostgreSQL/MySQL)
  - Proper authentication and authorization
  - Request validation and error handling
  - Resource limits and requests in Kubernetes
  - Logging and monitoring
  - CI/CD pipeline
