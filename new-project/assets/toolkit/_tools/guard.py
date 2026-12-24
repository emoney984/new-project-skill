#!/usr/bin/env python3
"""Stop private information from reaching GitHub. Run by .githooks/; standard library only.

    guard.py pre-commit | commit-msg FILE | pre-push | all

It fails closed: with no config or no blocked terms, nothing can be committed. Only known file
types in known folders are allowed. It prints line numbers, never the private value it found.
It cannot recognise a client fact that is not on the blocked list, so a person still reads the diff.
"""
import re
import subprocess
import sys
import unicodedata

import workspace as ws

MAX_BYTES = 200 * 1024
ROOT_FILES = {"README.md", "AGENTS.md", "LICENSE", "requirements.txt", "CLAUDE.md", "GEMINI.md",
              ".gitignore", ".gitattributes", ".gitmodules", ".workspace.example.json"}
OTHER_FILES = {".vscode/settings.json", ".githooks/run.sh", ".githooks/pre-commit", ".githooks/commit-msg",
               ".githooks/pre-push", "_templates/engagement/blocked-terms.txt"}
FOLDERS = {"stages": {".md"}, "_shared": {".md"}, "_templates": {".md", ".html", ".css"},
           "_tools": {".py", ".sh", ".ps1", ".md"}}
PATTERNS = [
    ("a SharePoint/OneDrive or client system link", re.compile(
        r"sharepoint\.com|1drv\.ms|onedrive\.live\.com|(my\.salesforce|lightning\.force|my\.site)\.com", re.I)),
    ("a local user path", re.compile(r"([/\\]Users[/\\]+|/home/)[A-Za-z0-9]", re.I)),
    ("a key or token", re.compile(
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----|force:/{2}[^\s]+@|00D[A-Za-z0-9]{12,15}![\w.]{20,}"
        r"|gh[pousr]_[A-Za-z0-9]{36}|github_pat_\w{40,}|AKIA[0-9A-Z]{16}|\bsk-[\w-]{20,}")),
]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
EMAIL_OK = re.compile(r"^git@|@users\.noreply\.github\.com$|^noreply@|@example\.(com|org)$", re.I)
MONEY = re.compile(r"[$€£]\s?\d[\d,.]*(\d|\s?[kmb]\b)", re.I)


def git(*args, raw=False):
    out = subprocess.run(["git", *args], cwd=ws.ROOT, capture_output=True, check=True).stdout
    return out if raw else out.decode("utf-8", "replace")


def norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def term_regex(term):
    """'Acme Bank' also matches acme-bank, acme_bank and AcmeBank. Short terms match whole words only."""
    words = re.findall(r"[^\W_]+", norm(term))
    body = r"[\W_]*".join(map(re.escape, words))
    if sum(map(len, words)) < 5:
        body = rf"(?<![^\W_]){body}(?![^\W_])"
    return re.compile(body)


class Guard:
    def __init__(self):
        cfg = ws.load()
        self.terms = [(n, term_regex(t)) for n, t in ws.blocked_terms(cfg)]
        self.paths = [norm(str(v)).replace("\\", "/").rstrip("/") for k, v in cfg.items()
                      if k.endswith("_root") and v]
        self.problems = []

    def add(self, text):
        if text not in self.problems:
            self.problems.append(text)

    def text(self, label, text, money=False):
        # Whole text, not line by line, so a term split over two lines is still found.
        clean = norm(text)
        for n, rx in self.terms:
            m = rx.search(clean)
            if m:
                self.add(f"{label}: line {clean.count(chr(10), 0, m.start()) + 1} matches blocked-terms.txt line {n}")
        for i, line in enumerate(text.splitlines(), 1):
            flat = norm(line).replace("\\\\", "/").replace("\\", "/")
            if any(p in flat for p in self.paths):
                self.add(f"{label}: line {i} has a path from .workspace.json")
            for what, rx in PATTERNS:
                if rx.search(line):
                    self.add(f"{label}: line {i} has {what}")
            if any(not EMAIL_OK.search(m) for m in EMAIL.findall(line)):
                self.add(f"{label}: line {i} has an email address")
            if money and MONEY.search(line):
                self.add(f"{label}: line {i} has a money amount")

    def file(self, mode, sha, path):
        self.text(f"file name {path}", path)
        if mode == "160000":
            if not path.startswith("Tools/"):
                self.add(f"{path}: submodules are only allowed in Tools/")
            return
        if mode == "120000":
            self.add(f"{path}: symbolic links are not allowed")
            return
        top, _, rest = path.partition("/")
        ext = "." + path.rsplit(".", 1)[-1].lower() if "." in path.rsplit("/", 1)[-1] else ""
        known = path in ROOT_FILES | OTHER_FILES or path == "Tools/README.md" or (
            rest and ext in FOLDERS.get(top, ()))
        if not known:
            self.add(f"{path}: this file type or location is not allowed in the toolkit repo")
            return
        data = git("cat-file", "blob", sha, raw=True)
        if len(data) > MAX_BYTES:
            self.add(f"{path}: larger than {MAX_BYTES // 1024} KB")
            return
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = "\0"
        if "\0" in text:
            self.add(f"{path}: not a plain UTF-8 text file")
            return
        self.text(path, text, money=ext in (".md", ".txt", ".html"))

    def raw_diff(self, *args):
        """Check every file added or changed, reading modes and blob ids from git's raw output."""
        parts = git(*args, "--raw", "-z", "--no-renames", "--no-abbrev", "--diff-filter=ACMT").split("\0")
        for meta, path in zip(parts[::2], parts[1::2]):
            _, mode, _, sha, _ = meta.split()
            self.file(mode, sha, path)

    def person(self, label, name, email):
        self.text(f"{label} name", name)
        if not EMAIL_OK.search(email):
            self.add(f"{label}: use your GitHub noreply address (README setup step 2)")

    def pre_commit(self):
        self.text("branch name", git("rev-parse", "--symbolic-full-name", "HEAD")
                  if subprocess.run(["git", "rev-parse", "-q", "--verify", "HEAD"], cwd=ws.ROOT,
                                    capture_output=True).returncode == 0 else "")
        for var in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
            name, _, rest = git("var", var).partition(" <")
            self.person("commit identity", name, rest.partition(">")[0])
        self.raw_diff("diff", "--cached")

    def commit_msg(self, path):
        with open(path, encoding="utf-8", errors="replace") as f:
            self.text("commit message", f.read(), money=True)

    def pre_push(self, lines):
        for line in lines:
            if not line.strip():
                continue
            local_ref, sha, remote_ref, _ = line.split()
            if not sha.strip("0"):
                continue  # deleting a remote branch sends no content
            self.text("branch or tag name", f"{local_ref} {remote_ref}")
            if git("cat-file", "-t", sha).strip() == "tag":
                self.text("tag message", git("cat-file", "tag", sha).partition("\n\n")[2], money=True)
            for commit in git("rev-list", sha, "--not", "--remotes").split():
                an, ae, cn, ce, msg = git("show", "-s", "--format=%an%x00%ae%x00%cn%x00%ce%x00%B", commit).split("\0", 4)
                self.person(f"commit {commit[:8]}", an, ae)
                self.person(f"commit {commit[:8]}", cn, ce)
                self.text(f"commit {commit[:8]} message", msg, money=True)
                self.raw_diff("diff-tree", "--root", "-m", "-r", "--no-commit-id", commit)

    def all(self):
        for entry in git("ls-files", "-s", "-z").split("\0"):
            if entry:
                meta, path = entry.split("\t", 1)
                mode, sha, _ = meta.split()
                self.file(mode, sha, path)


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    mode = argv[0] if argv else ""
    try:
        g = Guard()
        if mode == "pre-commit":
            g.pre_commit()
        elif mode == "commit-msg" and len(argv) == 2:
            g.commit_msg(argv[1])
        elif mode == "pre-push":
            g.pre_push(sys.stdin)
        elif mode == "all":
            g.all()
        else:
            print(__doc__)
            return 2
    except Exception as e:  # any failure must stop the commit or push
        detail = str(e) if isinstance(e, ws.SetupError) else type(e).__name__
        print(f"BLOCKED: the guard could not run: {detail}")
        return 1
    for p in g.problems:
        print(f"BLOCKED: {p}")
    if g.problems:
        print("\nNothing was sent. Move private content to private_root. Never use --no-verify.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
