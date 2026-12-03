# Minimal Terraform snippet — wire into your EKS stack (OIDC provider + variables).

variable "cluster_name" {
  type = string
}

variable "oidc_provider_arn" {
  type = string
}

variable "oidc_issuer_url" {
  type        = string
  description = "Without https:// prefix for some modules; here full issuer URL"
}

variable "aws_region" {
  type    = string
  default = "eu-south-1"
}

variable "namespace" {
  type    = string
  default = "workload-prod"
}

variable "service_account" {
  type    = string
  default = "aws-eks-workload"
}

resource "aws_ecr_repository" "workload" {
  name                 = "aws-eks-workload"
  image_tag_mutability = "MUTABLE"
  image_scanning_configuration {
    scan_on_push = true
  }
}

data "aws_iam_policy_document" "irsa_trust" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]
    principals {
      type        = "Federated"
      identifiers = [var.oidc_provider_arn]
    }
    condition {
      test     = "StringEquals"
      variable = "${replace(var.oidc_issuer_url, "https://", "")}:sub"
      values   = ["system:serviceaccount:${var.namespace}:${var.service_account}"]
    }
    condition {
      test     = "StringEquals"
      variable = "${replace(var.oidc_issuer_url, "https://", "")}:aud"
      values   = ["sts.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "workload_irsa" {
  name               = "eks-aws-eks-workload-${var.cluster_name}"
  assume_role_policy = data.aws_iam_policy_document.irsa_trust.json
}

output "ecr_repository_url" {
  value = aws_ecr_repository.workload.repository_url
}

output "irsa_role_arn" {
  value = aws_iam_role.workload_irsa.arn
}