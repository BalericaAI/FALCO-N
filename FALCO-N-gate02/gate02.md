# FALCO-N Gate 02 — AWS networking and security

Jira: [FALCON-8](https://theowaf.atlassian.net/browse/FALCON-8). DEV only. No EKS, application IAM or remediation deployment in this gate.

## 1. Install and inspect

Extract this overlay outside the clone and copy its contents (including `.github`) into the existing repository root, not into a nested folder. Review the Git diff. The Terraform files use native Terraform JSON syntax (`.tf.json`); the existing `main.tf` files remain for Gate 01 compatibility. Gate 01 CI is upgraded to Terraform 1.10.5. Use Terraform >=1.10.5, AWS CLI v2, Python >=3.10, Git and Helm for Gate 01 regression. Do not use root credentials. Use an approved short-lived AWS SSO/assumed deployment role with permissions for the named infrastructure services; no application role receives those permissions.

Add these entries to the existing `.gitignore` without replacing it:

```gitignore
.DS_Store
*.zip
**/backend.hcl
*.tfplan
*.tfstate*
```

Never commit local plans, state, backend config, AWS credentials or actual evidence. Commit generated `.terraform.lock.hcl` files after reviewing provider checksums. Use `terraform providers lock -platform=darwin_arm64 -platform=darwin_amd64 -platform=linux_amd64` in each initialized root as appropriate.

```bash
python3 scripts/gate02_checker.py
python3 scripts/gate02_checker.py --full
```

## 2. Account and cost preflight

```bash
export AWS_PROFILE=falcon-dev  # replace with your configured profile
export AWS_REGION=us-east-1
aws sso login --profile "$AWS_PROFILE"  # if using SSO
aws sts get-caller-identity
aws ec2 describe-availability-zones --filters Name=state,Values=available --query 'AvailabilityZones[?ZoneType==`availability-zone`].ZoneName'
aws ec2 describe-vpcs --query 'Vpcs[].CidrBlockAssociationSet[].CidrBlock'
```

Set `ACCOUNT` to the independently verified DEV account ID from your account inventory, not automatically to whatever identity happens to be active. Check overlap against connected networks. Default CIDRs: DEV 10.60/16, STAGE 10.61/16, PROD 10.62/16. Public /24s: .0, .1, .2; private /20s: .16, .32, .48. Configure three valid AZs if changing regions. NAT, public IPv4, KMS, Secrets Manager, CloudWatch ingestion/storage, S3 and optional interface endpoints incur costs. Establish a budget before applying. DEV has one NAT and a free-of-hourly-charge S3 gateway endpoint; interface endpoints default off. HTTPS egress to the internet is allowed via NAT; it is not destination allowlisting. STAGE/PROD are configuration only, not authorized to deploy in this gate.

## 3. Bootstrap state

From repository root:

```bash
export ACCOUNT=REPLACE_WITH_EXPECTED_DEV_ACCOUNT_ID
export TF_VAR_expected_account_id="$ACCOUNT"
export TF_VAR_region="$AWS_REGION"
terraform -chdir=infra/terraform/bootstrap init
terraform -chdir=infra/terraform/bootstrap plan -out=bootstrap.tfplan
terraform -chdir=infra/terraform/bootstrap apply bootstrap.tfplan
BUCKET=$(terraform -chdir=infra/terraform/bootstrap output -raw bucket)
```

Bootstrap creates a versioned, TLS-only, SSE-S3 encrypted, private bucket with prevent_destroy. Bootstrap local state must be stored in approved encrypted storage and backed up; do not lose it. Use independent bootstrap state for each account/environment (separate working directories or separately configured backend), never reuse this local state for another account. State IAM should allow ListBucket scoped to the state key prefix, GetObject/PutObject on `dev/network.tfstate`, and GetObject/PutObject/DeleteObject on `dev/network.tfstate.tflock`. Bootstrap/deployment role permissions must be separately reviewed; this gate does not create a broad administrator role. Native lockfile requires Terraform >=1.10.

## 4. Initialize and deploy DEV

```bash
cd infra/terraform/environments/dev
cp backend.hcl.example backend.hcl
# Replace placeholder bucket and region with verified bootstrap outputs.
# For example, macOS/Linux portable substitution:
python3 -c 'import pathlib,sys; p=pathlib.Path("backend.hcl"); p.write_text(p.read_text().replace("REPLACE_WITH_BOOTSTRAP_OUTPUT",sys.argv[1]))' "$BUCKET"
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars: expected_account_id, region, AZs, optional endpoints.
# Ensure backend region and provider region are correct.
terraform init -backend-config=backend.hcl
terraform validate
terraform plan -out=gate02.tfplan
terraform show gate02.tfplan
# Apply only after reviewing account, resources, security and costs:
terraform apply gate02.tfplan
terraform output
cd ../../../..
```

If this root already has local state, stop and review it before using `terraform init -migrate-state`; never discard existing infrastructure state. If backend settings change, investigate before using `-reconfigure`. Never force-unlock an active writer.

## 5. Verify

```bash
python3 scripts/gate02_checker.py --live --region "$AWS_REGION" --account "$ACCOUNT"
```

Flow log delivery can take several minutes; rerun after AWS reports delivery success. The live checker uses read-only AWS CLI queries and never retrieves a secret value. Manually review default SG, endpoint SG, state bucket encryption/versioning/TLS policy, evidence bucket TLS policy, NAT availability, IAM role trust and scope, and account IDs. Verify flow log events in CloudWatch once traffic exists; CloudWatch logs use service-managed encryption at rest, not the evidence CMK. The Flow Logs role uses resource-scoped write permissions and a wildcard DescribeLogGroups permission. The application secret is an empty encrypted container; populate later via approved secrets workflow, not Terraform. S3 endpoint policy defaults to AWS full endpoint access subject to IAM/bucket policies; narrow it in later workload gates. No application or remediation IAM permissions are created. Account isolation is a documented strategy, not automated Organizations/SCP creation: separate accounts for DEV/STAGE/PROD and future log archive/security account, no shared role or state access, cross-account delivery explicitly authorized later. Verify existing account separation manually before claiming compliance.

## 6. Troubleshooting

- Account guard failure: check SSO profile/role and independently verified account ID.
- AZ unavailable: change tfvars to three supported standard AZs in the selected region.
- Backend access denied: review the bucket policy, lockfile path, role and region; do not disable locking.
- NAT pending: check EIP quotas, IGW and route table association; do not place workloads in public subnets.
- Flow log delivery failed: inspect IAM trust and permissions, log group and service status.
- Bucket already exists: confirm ownership and existing state before import; never overwrite another environment.
- `terraform fmt` does not reformat JSON configuration; use Terraform validate for schema checking.

## 7. Teardown

Only in approved DEV and before dependent Gate 03 resources exist: inspect `terraform plan -destroy -out=destroy.tfplan`, then `terraform apply destroy.tfplan` if authorized. Evidence bucket versioning and force_destroy=false intentionally block deletion if objects remain. Preserve required evidence and backups; do not blindly empty buckets. KMS and Secrets Manager deletion have recovery windows. Keep bootstrap bucket and local bootstrap state; never destroy state as part of routine teardown.

## 8. Git and acceptance

Review `git status` and `git diff --cached` before push. Never stage generated plans/state. Commit and push source, then verify Gate 01 and Gate 02 Actions runs. CI uses no AWS credentials; it proves syntax/schema, not live AWS controls. Record commit, CI URL, sanitized live checker output, IAM review and account separation review in FALCON-8. Do not close the gate until live checks and manual review pass. Gate 03 consumes VPC and private subnet outputs from this root; do not deploy EKS yet.

References: https://developer.hashicorp.com/terraform/language/backend/s3 ; https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/flow_log
