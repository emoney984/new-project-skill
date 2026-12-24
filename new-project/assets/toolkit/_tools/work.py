#!/usr/bin/env python3
"""Create and track private work. Everything is written to private_root, never to the repo.

    work.py init                                  copy the blank engagement folder (skips what exists)
    work.py topic "Topic name" [--stages 01,03]   make the next numbered topic folder
    work.py task "Short title" [--topic NN] [--stage NN] [--continues TASK_ID]
    work.py list                                  tasks that are open or waiting for roll-up
    work.py archive TASK_ID                       move a rolled-up log to Tasks/archive/
    work.py share FILE FOLDER                     dated copy of an output into the client library
    work.py agents                                let Claude Code and Codex work in the private folders
    work.py doctor                                check this machine's setup
"""
import argparse
import filecmp
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import workspace as ws

STATUSES = ("open", "blocked", "done")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50].strip("-") or "task"


def header(path):
    """Read the simple 'key: value' lines between the first two --- lines."""
    parts = path.read_text(encoding="utf-8-sig").split("---", 2)
    pairs = (line.split(":", 1) for line in parts[1].splitlines() if ":" in line) if len(parts) == 3 else ()
    return {k.strip(): v.split("#")[0].strip() if k.strip() == "status" else v.strip() for k, v in pairs}


def init(private, _):
    src = ws.ROOT / "_templates" / "engagement"
    for f in sorted(p for p in src.rglob("*") if p.is_file()):
        dest = private / f.relative_to(src)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            print(f"kept     {dest.relative_to(private)}")
        else:
            shutil.copyfile(f, dest)
            print(f"created  {dest.relative_to(private)}")
    for d in ("Memory Bank/corpus", "Memory Bank/decisions", "Tasks/archive", "work"):
        (private / d).mkdir(parents=True, exist_ok=True)


def topic(private, a):
    name = re.sub(r'[<>:"/\\|?*]', "", a.name).strip(" .")
    if not name:
        sys.exit("Give the topic a name.")
    work = private / "work"
    used = [int(m[1]) for p in work.iterdir() if (m := re.match(r"(\d+) - ", p.name))]
    stages = sorted(p.name for p in (ws.ROOT / "stages").iterdir() if p.is_dir())
    if a.stages:
        wanted = [s.strip() for s in a.stages.split(",")]
        stages = [s for s in stages if s.split("_")[0] in wanted]
        if len(stages) != len(set(wanted)):
            sys.exit("One of those stages does not exist in stages/.")
    folder = work / f"{max(used, default=0) + 1:02d} - {name}"
    folder.mkdir()
    (folder / "_build").mkdir()
    for s in stages:
        (folder / s / "output").mkdir(parents=True)
    print(folder.relative_to(private).as_posix())


def task(private, a):
    now = datetime.now()
    who = slug(ws.load()["user"]).replace("-", "")
    task_id = f"{now:%Y-%m-%d-%H%M}-{who}-{slug(a.title)}"
    text = (ws.ROOT / "_templates" / "task-log.md").read_text(encoding="utf-8")
    values = {"id": task_id, "owner": who, "title": " ".join(a.title.split()), "topic": a.topic or "none",
              "stage": a.stage or "none", "continues": a.continues or "none", "started": f"{now:%Y-%m-%d %H:%M}"}
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], text)
    path = private / "Tasks" / f"{task_id}.md"
    try:
        with open(path, "x", encoding="utf-8", newline="\n") as f:  # x: never overwrite another log
            f.write(text)
    except FileExistsError:
        sys.exit("That task log already exists. Use a different title.")
    print(path.relative_to(private).as_posix())


def problems(private):
    """OneDrive conflict copies keep the original id but get a new file name."""
    bad = []
    for p in sorted((private / "Tasks").glob("*.md")):
        h = header(p)
        if h.get("id") != p.stem:
            bad.append(f"Tasks/{p.name}: name and id differ, so this may be a OneDrive conflict copy.")
        if h.get("status") not in STATUSES:
            bad.append(f"Tasks/{p.name}: status must be one of {', '.join(STATUSES)}.")
    return bad


def list_tasks(private, _):
    logs = sorted((private / "Tasks").glob("*.md"))
    for p in logs:
        h = header(p)
        print(f"{h.get('status', '?'):8} topic {h.get('topic', '?'):5} stage {h.get('stage', '?'):5} {p.stem}")
    if not logs:
        print("No tasks are open or waiting for roll-up.")
    for b in problems(private):
        print(f"WATCH: {b}")


def archive(private, a):
    src = private / "Tasks" / f"{Path(a.task_id).name.removesuffix('.md')}.md"
    dest = private / "Tasks" / "archive" / src.name
    if not src.is_file():
        sys.exit("No such task log in Tasks/.")
    if header(src).get("status") != "done":
        sys.exit("Only a task with status: done can be archived.")
    if dest.exists():
        sys.exit("That log is already in the archive. Compare the two copies by hand.")
    src.rename(dest)
    print(f"archived {src.stem}")


def share(private, a):
    client = ws.roots(ws.load())["client_docs_root"]
    src = Path(a.file)
    src = (src if src.is_absolute() else private / src).resolve()
    folder = (client / a.folder).resolve()
    if not src.is_file() or not ws.inside(src, private / "work"):
        sys.exit("FILE must be an existing output under private_root/work/.")
    if not folder.is_dir() or not ws.inside(folder, client):
        sys.exit("FOLDER must be an existing folder inside the client library.")
    dest = folder / f"{src.stem} {datetime.now():%Y-%m-%d %H%M}{src.suffix}"
    with open(src, "rb") as r, open(dest, "xb") as w:  # x: never overwrite a client file
        shutil.copyfileobj(r, w)
    if not filecmp.cmp(src, dest, shallow=False):
        sys.exit("FAIL: the copy does not match the original.")
    print(f"copied and verified: {dest.relative_to(client).as_posix()}")


def agents(private, _):
    """Write per-person, git-ignored settings: free use of private and scratch, no edits in client folders."""
    r = ws.roots(ws.load())
    own = [r["private_root"], r["scratch_root"]]
    client = [r[k] for k in ("client_docs_root", "client_site_root") if k in r]
    if any(c in str(p) for p in own + client for c in "*?[]!#"):
        sys.exit("STOP: a folder path contains one of * ? [ ] ! # so a safe rule cannot be written for it.")

    def rule(path):  # Claude Code writes C:/x as //c/x and /x as //x
        p = path.as_posix()
        p = f"/{p[0].lower()}{p[2:]}" if p[1:2] == ":" else p
        return f"Edit(/{p}/**)"

    def commands(*tails):
        return [f"{shell}({t})" for shell in ("Bash", "PowerShell") for t in tails]

    tool = [f"{py} _tools/work.py" for py in ("python", "python3")]
    new = {"additionalDirectories": [p.as_posix() for p in own + client],
           "allow": [rule(p) for p in own] + commands(*(f"{t} {c}" for t in tool for c in (
               "list", "task *", "topic *", "archive *", "doctor"))),
           "ask": commands("git commit *", "git push *", *(f"{t} share *" for t in tool)),
           "deny": [rule(p) for p in client]}
    path = ws.ROOT / ".claude" / "settings.local.json"
    try:
        settings = json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else {}
        perms = settings.setdefault("permissions", {})
        for key, values in new.items():
            have = perms.setdefault(key, [])
            have += [v for v in values if v not in have]
    except (ValueError, AttributeError, TypeError):
        sys.exit("STOP: .claude/settings.local.json is not valid. Fix it, then run this again.")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("Claude Code: wrote .claude/settings.local.json")

    mark = "# Written by _tools/work.py agents."
    text = (f'{mark} Run it again after changing .workspace.json.\napproval_policy = "on-request"\n'
            f'sandbox_mode = "workspace-write"\n\n[sandbox_workspace_write]\n'
            f"writable_roots = {json.dumps([p.as_posix() for p in own], ensure_ascii=False)}\n")
    path = ws.ROOT / ".codex" / "config.toml"
    if path.is_file() and not path.read_text(encoding="utf-8-sig").startswith(mark):
        print(f"Codex: .codex/config.toml already exists, so it was not changed. Add this to it:\n\n{text}")
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        print("Codex: wrote .codex/config.toml")
    print("Cline: auto-approve reading only. It cannot limit edits to chosen folders. See README.")


def doctor(private, _):
    cfg, bad = ws.load(), []

    def git(*args):
        return subprocess.run(["git", *args], cwd=ws.ROOT, capture_output=True, text=True).stdout.strip()

    bad += ws.check_roots(cfg)
    if re.search(r"onedrive|cloudstorage", str(ws.ROOT), re.I):
        bad.append("The repo is inside OneDrive. Clone it to a local folder instead.")
    if git("config", "core.hooksPath") != ".githooks":
        bad.append("The guard is off. Run: git config core.hooksPath .githooks")
    if not git("config", "user.email").endswith("@users.noreply.github.com"):
        bad.append("Set git user.email to your GitHub noreply address (README setup step 2).")
    try:
        ws.blocked_terms(cfg)
    except ws.SetupError as e:
        bad.append(str(e))
    scan = subprocess.run([sys.executable, str(ws.ROOT / "_tools" / "guard.py"), "all"], capture_output=True,
                          text=True, encoding="utf-8")
    if scan.returncode:
        bad.append("Tracked files have problems. Run: python _tools/guard.py all")
    active = private / "Memory Bank" / "activeContext.md"
    if not active.is_file():
        bad.append("The engagement folder is not set up. Run: python _tools/work.py init")
    elif len(active.read_text(encoding="utf-8-sig").splitlines()) > 80:
        bad.append("activeContext.md is over 80 lines. Trim it at the next roll-up.")
    bad += problems(private)
    for b in bad:
        print(f"FIX: {b}")
    if bad:
        sys.exit(1)
    print("OK: setup is healthy.")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("init", init), ("list", list_tasks), ("agents", agents), ("doctor", doctor)):
        sub.add_parser(name).set_defaults(fn=fn)
    t = sub.add_parser("topic"); t.set_defaults(fn=topic)
    t.add_argument("name"); t.add_argument("--stages")
    t = sub.add_parser("task"); t.set_defaults(fn=task)
    t.add_argument("title")
    for o in ("--topic", "--stage", "--continues"):
        t.add_argument(o)
    t = sub.add_parser("archive"); t.set_defaults(fn=archive); t.add_argument("task_id")
    t = sub.add_parser("share"); t.set_defaults(fn=share); t.add_argument("file"); t.add_argument("folder")
    a = p.parse_args()
    try:
        private = ws.roots(ws.load())["private_root"]
        if not private.is_dir():
            raise ws.SetupError("private_root does not exist on this machine.")
        if a.cmd != "doctor" and ws.check_roots(ws.load()):
            raise ws.SetupError(" ".join(ws.check_roots(ws.load())))
        a.fn(private, a)
    except ws.SetupError as e:
        sys.exit(f"STOP: {e}")


if __name__ == "__main__":
    main()
