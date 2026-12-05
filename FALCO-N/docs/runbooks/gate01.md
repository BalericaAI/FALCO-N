# Gate 01 troubleshooting

- Python missing: install Python 3.10+ and rerun from repo root.
- Terraform or Helm missing: install approved versions, verify PATH, rerun checker with --full.
- Terraform formatting failure: run terraform fmt -recursive infra/terraform and review diff.
- Helm lint failure: inspect Chart.yaml and values.yaml. The foundation chart intentionally renders no resources.
- CI failure: inspect job logs, fix on a branch and rerun; do not bypass checks.
- Never run terraform apply in Gate 01.
