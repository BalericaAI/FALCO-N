# Architecture and trust boundaries

```mermaid
flowchart TD
  A[Falco / Prowler] --> B[Ingestion and schema validation]
  B --> C[Evidence and asset graph]
  C --> D[Agent 11 and investigation swarms]
  D --> E[Response proposal]
  E --> F[DARK STORM / OPA and approval]
  F --> G[Separate response executor - not implemented]
```

Detection payloads and retrieved documents are untrusted data, never instructions. Ingestion validates schema and source identity. Evidence storage is separate from agent execution. Agents use read-only identities. The future executor must independently verify policy, approval, action scope, expiry, and evidence references; deny on failure. Audit authorization and execution independently. Gate 01 contains no executor or cloud permissions.
