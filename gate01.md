# FALCON-7 | Gate 01 — Repository and project structure

## Scope
Establish independent monorepo, architecture, threat model, trust boundaries, Terraform/Helm layout, CI and environment strategy. No AWS resources or response tools are deployed.

## Steps
1. Create a private empty GitHub repository `BalericaAI/FALCO-N` (proposed name; verify availability). Do not initialize with extra files.
2. Extract this package, open FALCO-N in VS Code, and inspect `README.md`, `directory.md`, and `docs/`.
3. Install Git, Python 3.10+, Terraform 1.9.8 and Helm 3.16.4 (example reproducible baseline; review approved versions).
4. From the root execute:

```bash
python3 scripts/gate01_checker.py
python3 -m unittest discover -s tests -v
python3 scripts/gate01_checker.py --full
```

5. Review `.gitignore` and ensure no secrets or state are staged. Initialize and publish only to your confirmed empty repository:

```bash
git init -b main
git add .
git diff --cached --stat
git diff --cached
git commit -m "FALCON-7: establish Gate 01 foundation"
git remote add origin https://github.com/BalericaAI/FALCO-N.git
git push -u origin main
```

6. Confirm GitHub Actions passes. Set branch protection, require CI and review before merging subsequent changes. Review CI action versions and pin audited full commit SHAs before production use.
7. Clone into a separate directory and rerun full validation. Attach commit SHA and CI run URL to FALCON-7.

## Acceptance checklist
- [ ] Independent remote repository and clean clone
- [ ] Architecture, threat model and trust boundaries reviewed
- [ ] Terraform fmt/init/validate pass for all three roots
- [ ] Helm lint passes
- [ ] Python tests pass
- [ ] CI green and evidence recorded in Jira
- [ ] No mutation tools or cloud credentials present

See `docs/runbooks/gate01.md` for troubleshooting. Gate 02 is FALCON-8; do not apply infrastructure in this Gate.
