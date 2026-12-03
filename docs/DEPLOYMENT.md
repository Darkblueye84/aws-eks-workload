# EKS deployment guide

## 1. Build and push image

```bash
aws ecr get-login-password --region eu-south-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.eu-south-1.amazonaws.com
docker build -t aws-eks-workload:1.0.0 .
docker tag aws-eks-workload:1.0.0 <account>.dkr.ecr.eu-south-1.amazonaws.com/aws-eks-workload:1.0.0
docker push <account>.dkr.ecr.eu-south-1.amazonaws.com/aws-eks-workload:1.0.0
```

Provision ECR + IRSA role with `infra/ecr-irsa.tf` (set `cluster_name`, OIDC ARN/issuer, namespace).

## 2. IRSA (IAM Roles for Service Accounts)

1. Enable OIDC provider on the EKS cluster (if not already).
2. Apply Terraform / CloudFormation from `infra/` to create:
   - ECR repository `aws-eks-workload`
   - IAM role trust for `system:serviceaccount:<namespace>:aws-eks-workload`
3. Annotate the ServiceAccount (`eks.amazonaws.com/role-arn`) — rendered in `templates/serviceaccount.yaml.j2`.

Verify:

```bash
kubectl describe sa aws-eks-workload -n <namespace>
```

## 3. Render and apply manifests

```bash
python -m ops.cli render --env prod --image <ecr-uri>:1.0.0 --out dist/
kubectl create namespace workload-prod --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f dist/
```

Or Kustomize:

```bash
kubectl apply -k k8s/overlays/prod
```

Update `k8s/base/deployment.yaml` image or use `kustomize edit set image` in an overlay.

## 4. Probes and graceful shutdown

- **Liveness**: `GET /health`
- **Readiness**: `GET /ready` (returns 503 when `APP_READY=false` or SIGTERM received)
- `preStop` sleep + `terminationGracePeriodSeconds: 30` allow in-flight requests to drain.

## 5. Horizontal Pod Autoscaler

Staging/prod values enable HPA on CPU (see `values/staging.yaml`, `values/prod.yaml`). Ensure Metrics Server is installed:

```bash
kubectl get apiservice v1beta1.metrics.k8s.io
```

## 6. NetworkPolicy

Rendered policy allows ingress only from namespaces labeled `name: ingress-nginx`. Adjust `values/*.yaml` `network_policy` for your ingress controller.

## 7. Smoke test

```bash
kubectl -n workload-prod port-forward svc/aws-eks-workload 8088:80
curl localhost:8088/metrics
```