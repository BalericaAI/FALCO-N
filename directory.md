# Repository map

| Path | Purpose |
|---|---|
| `infra/terraform/modules/network/` | Gate 02: VPC and network controls |
| `infra/terraform/modules/eks/` | Gate 03: EKS cluster |
| `infra/terraform/modules/platform/` | Gate 04: platform services |
| `deploy/helm/falco/` | Gate 05: Falco integration |
| `deploy/helm/prowler/` | Gate 06: Prowler integration |
| `services/ingestion/` | Gate 07: telemetry ingestion |
| `src/falcon/evidence/` | Gates 08-11: schemas, identity, storage and graph |
| `src/falcon/agents/` | Gates 12-14: Agent 11 and swarms |
| `src/falcon/reasoning/` | Gate 15: neuro-symbolic reasoning |
| `policy/dark_storm/` | Gate 16: authorization |
| `src/falcon/response/` | Gates 17-18: controlled remediation; disabled until authorization |
| `tests/fixtures/` | Synthetic data only |
| `docs/runbooks/` | Gate 20: SOC operations |
| `infra/terraform/environments/` | Independent environment roots; no resources yet |
| `deploy/helm/falcon-foundation/` | Empty foundation chart for linting only |
| `.github/workflows/` | Read-only CI validation |
| `scripts/` | Gate validation |
| `docs/` | Architecture and operational decisions |
