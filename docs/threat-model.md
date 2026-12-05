# Initial threat model

| Threat | Planned mitigation | Gate |
|---|---|---|
| Forged telemetry | Authenticated sources, schema validation, replay controls | 07-08 |
| Prompt injection in evidence | Treat evidence as data, restricted tools, typed outputs | 12-15 |
| Excessive privileges | Separate service identities, least privilege, no mutation grants to agents | 02-04, 16 |
| Evidence alteration | Immutable retention where required, hashes, access logs | 10 |
| Unauthorized remediation | Independent deny-by-default policy and approval | 16-18 |
| Secret leakage | External secret storage, no credentials in Git, redaction | 02-04 |
| Supply chain compromise | Reviewed dependencies, pinned CI actions, artifact verification | 01 onward |
| Resource exhaustion | Quotas, bounded queues, timeouts and rate limits | 04, 19 |

These are design requirements, not implemented controls. Gate 01 has no deployed attack surface. Revisit after each Gate.
