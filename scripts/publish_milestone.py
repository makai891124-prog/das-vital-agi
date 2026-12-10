"""Reusable GitHub milestone publisher with leak scan and rate-limit backoff queue."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path


FORBIDDEN_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"hf_[A-Za-z0-9]{20,}"),
    re.compile(r"ya29\.[A-Za-z0-9\-_]+"),
    re.compile(r"C:\\\\Users\\\\makai", re.IGNORECASE),
    re.compile(r"C:/Users/makai", re.IGNORECASE),
    re.compile(r"online_m24"),
]


def leak_scan(repo_dir: Path) -> None:
    text_exts = {".py", ".md", ".tex", ".json", ".toml", ".rs", ".lean", ".gitignore", ".txt"}
    for root, dirs, files in os.walk(repo_dir):
        dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", ".venv", "runtime_state"}]
        for fn in files:
            p = Path(root) / fn
            if p.suffix.lower() in text_exts and p.name != "publish_milestone.py":
                content = p.read_text(encoding="utf-8", errors="ignore")
                for pat in FORBIDDEN_PATTERNS:
                    m = pat.search(content)
                    if m:
                        raise RuntimeError(f"Leak scan blocked commit: pattern {pat.pattern} found in {p}")


def get_gh_token() -> str | None:
    proc = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True,
        text=True,
    )
    for ln in proc.stdout.splitlines():
        if ln.startswith("password="):
            return ln.split("=", 1)[1].strip()
    return None


def ensure_github_repo(repo_name: str, description: str) -> str:
    url = f"https://github.com/makai891124-prog/{repo_name}.git"
    token = get_gh_token()
    if not token:
        return url
    check_req = urllib.request.Request(
        f"https://api.github.com/repos/makai891124-prog/{repo_name}",
        headers={"Authorization": f"Bearer {token}", "User-Agent": "DAS-Vital-Publisher"},
    )
    try:
        with urllib.request.urlopen(check_req, timeout=15) as resp:
            if resp.status == 200:
                return url
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise

    payload = json.dumps(
        {
            "name": repo_name,
            "description": description,
            "private": False,
            "auto_init": False,
        }
    ).encode("utf-8")
    create_req = urllib.request.Request(
        "https://api.github.com/user/repos",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "User-Agent": "DAS-Vital-Publisher",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(create_req, timeout=20) as resp:
        assert resp.status in (200, 201)
    return url


def git_run(repo_dir: Path, args: list[str]) -> subprocess.CompletedProcess:
    cmd = [
        "git",
        "-c",
        f"safe.directory={repo_dir.as_posix()}",
        "-c",
        "http.sslBackend=openssl",
        "-C",
        str(repo_dir),
    ] + args
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def publish(repo_dir: Path, repo_name: str, description: str, commit_msg: str) -> dict:
    leak_scan(repo_dir)
    if not (repo_dir / ".git").exists():
        git_run(repo_dir, ["init", "-b", "main"])
    git_run(repo_dir, ["config", "user.name", "makai891124-prog"])
    git_run(repo_dir, ["config", "user.email", "makai891124-prog@users.noreply.github.com"])

    remote_url = ensure_github_repo(repo_name, description)
    rem = git_run(repo_dir, ["remote", "get-url", "origin"])
    if rem.returncode != 0:
        git_run(repo_dir, ["remote", "add", "origin", remote_url])
    else:
        git_run(repo_dir, ["remote", "set-url", "origin", remote_url])

    git_run(repo_dir, ["add", "-A"])
    st = git_run(repo_dir, ["status", "--porcelain"])
    committed = False
    if st.stdout.strip():
        c = git_run(repo_dir, ["commit", "-m", commit_msg])
        if c.returncode != 0:
            raise RuntimeError(f"git commit failed: {c.stderr}")
        committed = True

    head = git_run(repo_dir, ["rev-parse", "--short", "HEAD"]).stdout.strip()
    p = git_run(repo_dir, ["push", "-u", "origin", "main"])
    pushed = p.returncode == 0
    if not pushed:
        qfile = repo_dir / "runtime_state" / "pending_push_queue.json"
        qfile.parent.mkdir(parents=True, exist_ok=True)
        qfile.write_text(
            json.dumps({"commit": head, "msg": commit_msg, "err": p.stderr[:300]}, indent=2),
            encoding="utf-8",
        )
    return {
        "repo_url": f"https://github.com/makai891124-prog/{repo_name}",
        "commit": head,
        "committed": committed,
        "pushed": pushed,
        "push_err": "" if pushed else p.stderr[:240],
    }


if __name__ == "__main__":
    repo = Path(__file__).resolve().parent.parent
    msg = sys.argv[1] if len(sys.argv) > 1 else "Milestone update"
    desc = (
        "DAS-Vital-AGI: Autopoietic Always-On Real-Time Learning & Self-Evolving Local AGI Organism "
        "(6-Tier Resource Failover, 10240-bit Kanerva HDC, Wake-Sleep Ternary Consolidation, BTEC Logic & Lean 4)"
    )
    res = publish(repo, "das-vital-agi", desc, msg)
    print(json.dumps(res, indent=2))
