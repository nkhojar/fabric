"""Publish a trusted, clean checkout's test result against its exact GitHub commit."""

import json
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "nkhojar/fabric"
CONTEXT = "Local synthetic sales tests"


def run(*args, check=True, input_text=None):
    executable = shutil.which(args[0])
    if not executable:
        raise RuntimeError(f"Required command not found: {args[0]}")
    return subprocess.run(
        [executable, *args[1:]], cwd=ROOT, text=True, input=input_text,
        capture_output=True, check=check,
    )


def publish(sha, state, description):
    payload = json.dumps({
        "state": state, "context": CONTEXT, "description": description,
        "target_url": f"https://github.com/{REPOSITORY}/commit/{sha}",
    })
    run("gh", "api", "--method", "POST", f"repos/{REPOSITORY}/statuses/{sha}",
        "--input", "-", input_text=payload)


def main():
    if run("git", "status", "--porcelain").stdout.strip():
        raise RuntimeError("Commit or remove local changes before validating an exact commit.")
    sha = run("git", "rev-parse", "HEAD").stdout.strip()
    remote = json.loads(run("gh", "api", f"repos/{REPOSITORY}/commits/{sha}").stdout)
    if remote["sha"] != sha:
        raise RuntimeError("The local commit does not match the remote commit.")
    publish(sha, "pending", "Running tests locally on the exact clean commit")
    result = run(sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v", check=False)
    print(result.stdout, end="")
    print(result.stderr, end="", file=sys.stderr)
    if run("git", "rev-parse", "HEAD").stdout.strip() != sha or run(
            "git", "status", "--porcelain").stdout.strip():
        publish(sha, "error", "Checkout changed during validation; result rejected")
        raise RuntimeError("Checkout changed during validation.")
    if result.returncode:
        publish(sha, "failure", "Synthetic sales tests failed locally")
        return result.returncode
    publish(sha, "success", "Synthetic sales tests passed locally on this exact commit")
    print(f"Published {CONTEXT}: success for {sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
