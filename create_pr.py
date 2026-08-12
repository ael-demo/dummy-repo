#!/usr/bin/env python3
"""Push the current feature branch and open a real PR via the GitHub REST API,
using a PAT from .env. No gh CLI required.

Usage:
    python create_pr.py "PR title" [path/to/PR_DESCRIPTION.md]
"""
import base64
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path


def load_env(path: Path) -> dict:
    env = {}
    if not path.exists():
        sys.exit(f"Missing {path} — copy .env.template to .env and fill it in first.")
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        env[key.strip()] = value.strip()
    return env


def run(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.strip()


def main() -> None:
    env = load_env(Path(".env"))
    token = env.get("GITHUB_TOKEN")
    repo = env.get("GITHUB_REPO")
    api_base = env.get("GITHUB_API_BASE", "https://api.github.com").rstrip("/")
    base_branch = env.get("GITHUB_BASE_BRANCH", "main")
    if not token or not repo:
        sys.exit("GITHUB_TOKEN and GITHUB_REPO must be set in .env")

    title = sys.argv[1] if len(sys.argv) > 1 else "Add customer FAQ / user guide page"
    body_file = Path(sys.argv[2] if len(sys.argv) > 2 else "PR_DESCRIPTION.md")
    body = body_file.read_text() if body_file.exists() else ""

    branch = run("git", "rev-parse", "--abbrev-ref", "HEAD")
    if branch == base_branch:
        sys.exit(f"You're on {base_branch} — check out your feature branch first.")

    # Derive the git host from the API base (api.github.com -> github.com;
    # GitHub Enterprise api/v3 base -> same host).
    api_host = api_base.split("//", 1)[1].split("/", 1)[0]
    git_host = "github.com" if api_host == "api.github.com" else api_host

    basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    print(f"Pushing {branch} to {git_host}/{repo} ...")
    run(
        "git",
        "-c",
        f"http.extraHeader=Authorization: Basic {basic}",
        "push",
        "-u",
        f"https://{git_host}/{repo}.git",
        branch,
    )

    payload = json.dumps({"title": title, "head": branch, "base": base_branch, "body": body}).encode()
    req = urllib.request.Request(
        f"{api_base}/repos/{repo}/pulls",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.load(resp)
        print(f"PR opened: {result['html_url']}")
    except urllib.error.HTTPError as e:
        sys.exit(f"GitHub API error {e.code}: {e.read().decode()}")


if __name__ == "__main__":
    main()
