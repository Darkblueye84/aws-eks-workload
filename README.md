# aws-eks-workload

Production-style container workload packaged for Amazon EKS: FastAPI HTTP service, Jinja2 manifest renderer, Kustomize base/overlays, and Terraform for ECR + IRSA.

## Quick start (local)

```bash
make install
make test
make up          # docker compose on :8088
curl localhost:8088/health
```

## Render Kubernetes manifests

```bash
python -m ops.cli render --env staging \
  --image 123456789012.dkr.ecr.eu-south-1.amazonaws.com/aws-eks-workload:1.0.0 \
  --out dist/
kubectl apply -f dist/   # or use k8s/overlays/* with kustomize
```

## Layout

| Path | Purpose |
|------|---------|
| `app/` | FastAPI `/health`, `/ready`, `/metrics` |
| `values/` | Per-environment YAML inputs for renderer |
| `templates/` | Jinja2 manifests (Deployment, Service, HPA, PDB, NetworkPolicy, SA) |
| `ops/` | `render.py` + Click CLI |
| `k8s/base` + `k8s/overlays` | Kustomize alternative to rendered `dist/` |
| `infra/` | Terraform + CloudFormation snippets (ECR, IRSA trust) |

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for EKS steps.

## License

MIT — see [LICENSE](LICENSE).