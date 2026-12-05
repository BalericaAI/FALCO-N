# Environment strategy

Dev, stage and prod use independent Terraform roots and will use separate AWS accounts or explicitly isolated accounts/roles and state. Gate 01 roots have no providers or resources. Local state must never be committed. Gate 02 establishes remote state, encryption, locking, IAM and network controls before deployment. No promotion or apply is permitted in Gate 01. Use pull requests, review plans, and require approval for later environments.
