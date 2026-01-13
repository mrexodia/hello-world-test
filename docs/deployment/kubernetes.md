# Kubernetes Deployment

Greeter includes complete Kubernetes manifests for production deployment.

## Prerequisites

- Kubernetes cluster (1.19+)
- kubectl configured
- (Optional) Ingress controller for external access

## Quick Deploy

```bash
# Deploy all resources
kubectl apply -k k8s/

# Check status
kubectl get all -n greeter
```

## Manifests

The `k8s/` directory contains:

| File | Description |
|------|-------------|
| `namespace.yaml` | Dedicated namespace |
| `deployment.yaml` | 3-replica deployment |
| `service.yaml` | ClusterIP + LoadBalancer services |
| `ingress.yaml` | Nginx ingress rules |
| `configmap.yaml` | Application configuration |
| `pvc.yaml` | Persistent storage for SQLite |
| `hpa.yaml` | Horizontal Pod Autoscaler |
| `kustomization.yaml` | Kustomize configuration |

## Configuration

### Environment Variables

Set via ConfigMap or directly in deployment:

```yaml
env:
  - name: GREETER_API_HOST
    value: "0.0.0.0"
  - name: GREETER_API_PORT
    value: "8000"
  - name: GREETER_LANGUAGE
    value: "en"
```

### ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: greeter-config
data:
  greeter.json: |
    {
      "default_language": "en",
      "database_path": "/app/data/greetings.db"
    }
```

## Scaling

### Manual Scaling

```bash
kubectl scale deployment greeter-api -n greeter --replicas=5
```

### Auto Scaling

The HPA automatically scales between 2-10 pods based on CPU/memory:

```yaml
spec:
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

## Ingress

Access via hostname:

```yaml
spec:
  rules:
    - host: greeter.local
      http:
        paths:
          - path: /
            backend:
              service:
                name: greeter-api
                port:
                  number: 80
```

Add to `/etc/hosts` for local testing:

```
127.0.0.1 greeter.local
```

## Persistent Storage

SQLite database is stored in a PersistentVolumeClaim:

```yaml
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
```

!!! warning "Production Note"
    For production, consider using PostgreSQL or MySQL instead of SQLite for better concurrency support.

## Health Checks

The deployment includes liveness and readiness probes:

```yaml
livenessProbe:
  httpGet:
    path: /api
    port: 8000
  initialDelaySeconds: 10
  periodSeconds: 30

readinessProbe:
  httpGet:
    path: /api
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 10
```

## Monitoring

### Prometheus Metrics

```bash
curl http://greeter-api.greeter.svc/metrics
```

### Logs

```bash
kubectl logs -f deployment/greeter-api -n greeter
```

## Cleanup

```bash
kubectl delete -k k8s/
```
