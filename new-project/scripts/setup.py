#!/usr/bin/env python3
"""Set up one project from the toolkit files bundled with this skill. Standard library only.

    setup.py check [--repo URL]     show saved defaults and what the repo holds (changes nothing)
    setup.py create --repo URL --code project-001 --user ab --github-user NAME --email NOREPLY
                    --private DIR --client-docs DIR [--client-site DIR] [--scratch DIR] [--parent DIR]

create clones the repo, adds the toolkit files if the repo is new, and makes the private folders.
It never commits or pushes. It checks everything it can before it creates anything.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1] / "assets" / "toolkit"
DEFAULTS = Path(os.environ.get("AGENT_WORKSPACE_DEFAULTS", Path.home() / ".agent-workspace.json"))
SAVED = ("repo", "user", "github_user", "email", "parent")
HOOKS = [".githooks/pre-commit", ".githooks/commit-msg", ".githooks/pre-push"]
STATES = {"new": "NEW TOOLKIT: the repo is empty, so the toolkit files are needed",
          "existing": "EXISTING TOOLKIT: only a clone and private folders are needed",
          "older": "OLDER TOOLKIT: it needs an upgrade before it can be used",
          "other": "NOT A TOOLKIT: the repo holds something else, so do not use it"}


def git(*args, cwd=None):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if p.returncode:
        sys.exit(f"STOP: git {args[0]} failed.\n{p.stderr.strip()}")
    return p.stdout


def kit_files():
    return sorted(p.relative_to(KIT).as_posix() for p in KIT.rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts)


def state(files):
    if {"AGENTS.md", ".workspace.example.json", "_tools/guard.py", "_tools/work.py"} <= files:
        return "existing"
    if "_tools/guard.py" in files:
        return "older"
    return "new" if files <= {"README.md", "LICENSE", ".gitignore"} else "other"


def remote_state(url):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        git("clone", "-q", "--depth", "1", "--no-checkout", url, tmp + "/r")
        has_commit = git("ls-remote", "--heads", url).strip()
        return state(set(git("ls-tree", "-r", "--name-only", "HEAD", cwd=tmp + "/r").splitlines()) if has_commit else set())


def defaults():
    try:
        return json.loads(DEFAULTS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def check(a):
    d = defaults()
    print("Saved defaults:", json.dumps(d, indent=2, ensure_ascii=False) if d else "none")
    repo = a.repo or d.get("repo")
    print(f"Repo {repo}: {STATES[remote_state(repo)]}" if repo else "Repo: none given")


def inside(a, b):
    return a == b or b in a.parents


def create(a):
    parent = Path(a.parent or ("C:/repos" if os.name == "nt" else "~/repos")).expanduser().resolve()
    scratch_parent = Path("C:/agent-scratch" if os.name == "nt" else "~/agent-scratch").expanduser()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.code):
        sys.exit("STOP: use a neutral code with lower-case letters, numbers and hyphens, such as project-001.")
    if not a.email.endswith("@users.noreply.github.com"):
        sys.exit("STOP: --email must be a GitHub noreply address.")
    repo = parent / a.code
    scratch = Path(a.scratch).expanduser() if a.scratch else scratch_parent / a.code
    own = {"private_root": Path(a.private).expanduser().resolve(), "scratch_root": scratch.resolve()}
    client = {"client_docs_root": Path(a.client_docs).expanduser().resolve()}
    if a.client_site:
        client["client_site_root"] = Path(a.client_site).expanduser().resolve()

    bad = []
    if repo.exists():
        bad.append(f"{repo} already exists.")
    for name, path in (("The repo folder", repo), ("scratch_root", own["scratch_root"])):
        if re.search(r"onedrive|cloudstorage", str(path), re.I):
            bad.append(f"{name} must be outside OneDrive.")
    bad += [f"{k} does not exist: {p}" for k, p in client.items() if not p.is_dir()]
    if own["private_root"].is_file() or own["scratch_root"].is_file():
        bad.append("private_root and scratch_root must be folders.")
    everything = [("repo", repo), *own.items(), *client.items()]
    for i, (k1, p1) in enumerate(everything):
        for k2, p2 in everything[i + 1:]:
            if {k1, k2} <= set(client):
                continue
            if inside(p1, p2) or inside(p2, p1):
                bad.append(f"{k1} and {k2} must not be inside one another.")
    if bad:
        sys.exit("STOP: nothing was created.\n" + "\n".join(f"- {b}" for b in bad))
    kind = remote_state(a.repo)
    if kind not in ("new", "existing"):
        sys.exit(f"STOP: nothing was created. {STATES[kind]}")

    parent.mkdir(parents=True, exist_ok=True)
    git("clone", "-q", a.repo, str(repo))
    if not git("ls-remote", "--heads", a.repo).strip():
        git("symbolic-ref", "HEAD", "refs/heads/main", cwd=repo)
    for key, value in (("core.hooksPath", ".githooks"), ("user.name", a.github_user), ("user.email", a.email)):
        git("config", key, value, cwd=repo)
    if kind == "new":
        for f in kit_files():
            (repo / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(KIT / f, repo / f)
        git("add", "--", *kit_files(), cwd=repo)
        git("update-index", "--chmod=+x", *HOOKS, cwd=repo)
    for path in own.values():
        path.mkdir(parents=True, exist_ok=True)
    config = {"user": a.user, **{k: p.as_posix() for k, p in {**own, "client_site_root": Path(), **client}.items()}}
    if not a.client_site:
        config["client_site_root"] = ""
    (repo / ".workspace.json").write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    p = subprocess.run([sys.executable, "_tools/work.py", "init"], cwd=repo, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"STOP: the private folder was not set up.\n{p.stdout}{p.stderr}")

    saved = {**defaults(), "repo": a.repo, "user": a.user, "github_user": a.github_user, "email": a.email,
             "parent": parent.as_posix()}
    DEFAULTS.write_text(json.dumps({k: v for k, v in saved.items() if k in SAVED}, indent=2) + "\n", encoding="utf-8")
    print(STATES[kind])
    print(f"repo: {repo.as_posix()}\nprivate_root: {config['private_root']}\nscratch_root: {config['scratch_root']}")
    if kind == "new":
        print(f"{len(kit_files())} toolkit files are staged. Nothing is committed.")
    else:
        old = [f for f in kit_files() if not (repo / f).is_file()
               or (repo / f).read_bytes().replace(b"\r\n", b"\n") != (KIT / f).read_bytes().replace(b"\r\n", b"\n")]
        print("Files that differ from this skill's copy: " + (", ".join(old) or "none"))
    print("NEXT: the user fills in blocked-terms.txt in private_root.")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("--repo"); c.set_defaults(fn=check)
    c = sub.add_parser("create"); c.set_defaults(fn=create)
    for name in ("repo", "code", "user", "github-user", "email", "private", "client-docs"):
        c.add_argument(f"--{name}", required=True)
    for name in ("client-site", "scratch", "parent"):
        c.add_argument(f"--{name}")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
