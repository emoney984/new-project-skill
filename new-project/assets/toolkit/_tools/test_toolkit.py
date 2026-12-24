#!/usr/bin/env python3
"""Test the guard and the task-log commands in a temporary folder with made-up data.

    python _tools/test_toolkit.py          run every part at the same time
    python _tools/test_toolkit.py PART     run one part: guard-a, guard-b, guard-c, push or work
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
SKIP = shutil.ignore_patterns(".git", ".workspace.json", ".claude", ".codex", "__pycache__", "Tools")
PARTS = ("guard-a", "guard-b", "guard-c", "push", "work")
# Made-up names, split so that this file never matches its own blocked terms.
CLIENT, CODE, PERSON = "Zorb" + "latt Bank", "QZ" + "X", "Quil" + "lon Marsh"
failed = 0
cases = 0

part = sys.argv[1] if len(sys.argv) > 1 else ""
if not part:
    jobs = [(n, subprocess.Popen([sys.executable, __file__, n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, encoding="utf-8", errors="replace")) for n in PARTS]
    for name, job in jobs:
        print(f"== {name}\n{job.communicate()[0].strip()}\n")
    bad = [n for n, j in jobs if j.returncode]
    print("ALL PASS" if not bad else f"FAILED: {', '.join(bad)}")
    sys.exit(bool(bad))
if part not in PARTS:
    sys.exit(__doc__)


def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n     {detail.strip()}"))


def force_remove(func, path, _):
    os.chmod(path, stat.S_IWRITE)
    func(path)


tmp = Path(tempfile.mkdtemp(prefix="toolkit-test-"))
try:
    repo, private, scratch, client, remote = (tmp / n for n in ("repo", "private", "scratch", "client", "remote.git"))
    shutil.copytree(KIT, repo, ignore=SKIP)
    for d in (private, scratch, client / "Drafts"):
        d.mkdir(parents=True)

    def run(*args):
        p = subprocess.run(args, cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout + p.stderr

    def git(*args):
        return run("git", *args)

    def work(*args):
        return run(sys.executable, "_tools/work.py", *args)

    def blocked(name, path=None, text="", msg="test: change", binary=None, setup=()):
        """Force-add one file, try to commit, and expect the guard to stop it."""
        global cases
        cases += 1
        if part != f"guard-{'abc'[cases % 3]}":
            return
        if path:
            f = repo / path
            old = f.read_bytes() if f.exists() else None
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(binary if binary is not None else text.encode("utf-8"))
            git("add", "-f", "--", path)
        before = git("rev-parse", "HEAD")[1]
        code, out = git(*setup, "commit", "--allow-empty", "-m", msg)
        check(f"blocks {name}", code != 0 and "BLOCKED" in out and git("rev-parse", "HEAD")[1] == before, out)
        git("reset", "-q", "--hard")
        if path and old is None and (repo / path).exists():
            (repo / path).unlink()

    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    git("init", "-q")
    git("symbolic-ref", "HEAD", "refs/heads/main")
    for k, v in (("core.hooksPath", ".githooks"), ("user.name", "tester"), ("commit.gpgsign", "false"),
                 ("user.email", "tester@users.noreply.github.com"), ("remote.origin.url", str(remote)),
                 ("remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")):
        git("config", k, v)
    git("add", ".")
    git("update-index", "--chmod=+x", ".githooks/pre-commit", ".githooks/commit-msg", ".githooks/pre-push")

    code, out = git("commit", "-m", "repo: first")
    check("blocks every commit when .workspace.json is missing", code != 0 and "BLOCKED" in out, out)
    (repo / ".workspace.json").write_text(json.dumps({
        "user": "ab", "private_root": private.as_posix(), "scratch_root": scratch.as_posix(),
        "client_docs_root": client.as_posix(), "client_site_root": ""}), encoding="utf-8")
    code, out = git("commit", "-m", "repo: first")
    check("blocks every commit when blocked-terms.txt is missing", code != 0 and "BLOCKED" in out, out)
    code, out = work("init")
    check("init creates the engagement folder", code == 0 and (private / "CONTEXT.md").is_file(), out)
    code, out = git("commit", "-m", "repo: first")
    check("blocks every commit when blocked-terms.txt is empty", code != 0 and "BLOCKED" in out, out)
    (private / "blocked-terms.txt").write_text(f"{CLIENT}\n{CODE}\n{PERSON}\n", encoding="utf-8")
    code, out = git("commit", "-m", "repo: first")
    check("allows the toolkit itself", code == 0, out)
    if code:
        raise SystemExit("FAILED: the toolkit itself did not commit, so the other tests were not run.")
    code, out = git("push", "-q", "origin", "main")
    check("allows a clean push", code == 0, out)

    blocked("a client name", "_shared/x.md", f"Work for {CLIENT}")
    blocked("a client name in another spelling", "_shared/x.md", "see " + CLIENT.lower().replace(" ", "_"))
    blocked("a client name split over two lines", "_shared/x.md", "for " + CLIENT.replace(" ", "\n"))
    blocked("a client name in a file name", "_shared/" + CLIENT.replace(" ", "") + ".md", "text")
    blocked("a client name in a commit message", msg="repo: for " + CLIENT.lower().replace(" ", "-"))
    blocked("a person's name", "_shared/x.md", f"Ask {PERSON}")
    blocked("a short code as a whole word", "_shared/x.md", f"the {CODE} team")
    blocked("a client link", "_shared/x.md", "https://x.share" + "point.com/sites/a")
    blocked("an email address", "_shared/x.md", "someone" + "@" + "company.test")
    blocked("a local user path", "_shared/x.md", "/Us" + "ers/someone/file")
    blocked("a path from the config", "_shared/x.md", private.as_posix() + "/work")
    blocked("a key", "_tools/x.py", "AKI" + "A" + "B" * 16)
    blocked("a money amount", "_shared/x.md", "fee is $" + "85,000")
    blocked("the local config", ".workspace.json", '{"user": "ab"}')
    (repo / ".workspace.json").write_text(json.dumps({
        "user": "ab", "private_root": private.as_posix(), "scratch_root": scratch.as_posix(),
        "client_docs_root": client.as_posix(), "client_site_root": ""}), encoding="utf-8")
    blocked("per-person agent settings", ".claude/settings.local.json", "{}")
    blocked("an Office file", "_templates/x.docx", binary=b"PK\x03\x04data")
    blocked("a data file", "_shared/x.csv", "a,b")
    blocked("a file in an unknown folder", "Outputs/x.md", "text")
    blocked("a binary file with a text name", "_shared/x.md", binary=b"\xff\xfe\x00a")
    blocked("a real email in the commit identity", setup=("-c", "user.email=someone" + "@" + "company.test"))

    if part == "push":
        (repo / "_shared/x.md").write_text(CLIENT, encoding="utf-8")
        git("add", "_shared/x.md")
        git("-c", "core.hooksPath=none", "commit", "-q", "-m", "test: hooks were off")
        code, out = git("push", "origin", "main")
        check("push check stops a commit made with the hooks off", code != 0 and "BLOCKED" in out, out)
        git("reset", "-q", "--hard", "origin/main")
        branch = CLIENT.lower().replace(" ", "-")
        git("branch", branch)
        code, out = git("push", "origin", branch)
        check("push check stops a client name in a branch name", code != 0 and "BLOCKED" in out, out)

    if part == "work":
        code, out = work("topic", "Test topic")
        check("topic makes numbered folders", code == 0 and (private / "work/01 - Test topic/_build").is_dir(), out)
        code, out = work("task", "First job", "--topic", "01", "--stage", "01")
        first = private / out.strip()
        check("task makes one log", code == 0 and first.is_file() and "{{" not in first.read_text(encoding="utf-8"), out)
        code, out = work("task", "Second job")
        second = private / out.strip()
        check("a second task gets its own log", code == 0 and second.is_file() and second != first, out)
        code, out = work("archive", first.stem)
        check("an open task cannot be archived", code != 0 and first.is_file(), out)
        first.write_text(re.sub(r"(?m)^status: open", "status: done", first.read_text(encoding="utf-8")), encoding="utf-8")
        code, out = work("archive", first.stem)
        check("a done task can be archived", code == 0 and (private / "Tasks/archive" / first.name).is_file(), out)
        copy = second.with_name(second.stem + "-LAPTOP.md")
        shutil.copyfile(second, copy)
        code, out = work("list")
        check("list warns about a OneDrive conflict copy", "conflict copy" in out, out)
        copy.unlink()
        output = private / "work/01 - Test topic/03_draft/output/Draft v1.md"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text("draft", encoding="utf-8")
        rel = output.relative_to(private).as_posix()
        code, out = work("share", rel, "Drafts")
        check("share makes a dated copy", code == 0 and len(list((client / "Drafts").glob("Draft v1 *.md"))) == 1, out)
        code, out = work("share", rel, "../private")
        check("share refuses a folder outside the client library", code != 0, out)
        mine = repo / ".claude/settings.local.json"
        mine.parent.mkdir()
        mine.write_text('{"permissions": {"allow": ["Bash(my-tool)"]}, "other": 1}', encoding="utf-8")
        first_run = work("agents")
        text = mine.read_text(encoding="utf-8")
        again = work("agents")
        rules = json.loads(text)["permissions"]
        edits = [r for r in rules["allow"] if r.startswith("Edit(")]
        check("agents keeps existing settings and can be rerun", first_run[0] == again[0] == 0 and "Bash(my-tool)" in
              rules["allow"] and json.loads(text)["other"] == 1 and mine.read_text(encoding="utf-8") == text, again[1])
        check("agents allows edits only in private and scratch, and denies them in client folders", len(edits) == 2
              and all(r.endswith(("/private/**)", "/scratch/**)")) for r in edits)
              and [r.endswith("/client/**)") for r in rules["deny"]] == [True], text)
        codex = (repo / ".codex/config.toml").read_text(encoding="utf-8")
        check("Codex can write to private and scratch only", "/private\"" in codex and "/scratch\"" in codex
              and "/client" not in codex, codex)
        code, out = git("status", "--short")
        check("agent settings stay out of git", out.strip() == "", out)
        code, out = work("doctor")
        check("doctor passes on a healthy setup", code == 0, out)
finally:
    if sys.version_info >= (3, 12):
        shutil.rmtree(tmp, onexc=force_remove)
    else:
        shutil.rmtree(tmp, onerror=force_remove)

print(f"\n{'ALL PASS' if not failed else f'{failed} FAILED'}")
sys.exit(bool(failed))
