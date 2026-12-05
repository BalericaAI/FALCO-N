#!/usr/bin/env python3
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["README.md", "directory.md", "gate01.md", ".gitignore", "docs/architecture.md", "docs/threat-model.md", "docs/environments.md", ".github/workflows/gate01.yml", "deploy/helm/falcon-foundation/Chart.yaml", "deploy/helm/falcon-foundation/values.yaml"] + [f"infra/terraform/environments/{e}/main.tf" for e in ("dev", "stage", "prod")]

def check(root=ROOT):
    return [p for p in REQUIRED if not (root / p).is_file()]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    missing = check()
    for p in missing:
        print(f"FAIL missing {p}")
    if missing:
        return 1
    print("PASS repository structure")
    if not args.full:
        print("SKIP Terraform/Helm checks (use --full)")
        return 0
    for tool in ("terraform", "helm"):
        if not shutil.which(tool):
            print(f"FAIL missing executable: {tool}")
            return 1
    cmds = [["terraform", "fmt", "-check", "-recursive", "infra/terraform"], ["helm", "lint", "deploy/helm/falcon-foundation"]]
    for e in ("dev", "stage", "prod"):
        prefix = ["terraform", f"-chdir=infra/terraform/environments/{e}"]
        cmds.extend([prefix + ["init", "-backend=false", "-input=false"], prefix + ["validate"]])
    for cmd in cmds:
        if subprocess.run(cmd, cwd=ROOT, check=False).returncode:
            print("FAIL", " ".join(cmd))
            return 1
    print("PASS full infrastructure validation")
    return 0

if __name__ == "__main__":
    sys.exit(main())
