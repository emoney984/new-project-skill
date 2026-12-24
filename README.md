# new-project

A Claude Code skill that sets up a workspace for a consulting project. Type `/new-project`, answer one message of questions,
and it creates the folders, rules and templates your team and its AI agents work from.

**Client information stays off GitHub.** The skill splits the workspace in two:

| Location | Holds |
|---|---|
| **Toolkit repo** (private, on GitHub) | Generic rules, stage instructions, blank templates and scripts. Reused for every project. |
| **Private folder** (your firm's OneDrive, or your computer) | Client facts, task logs, drafts and deliverables |

## What you get
- **One set of rules for every agent.** Claude Code, Codex and Cline all read the same `AGENTS.md`, so a team can mix tools.
- **One log per task.** Teammates never edit the same log. One person rolls finished logs up into the shared project notes.
- **Four stages with checks:** intake, analysis, draft and review. A person approves the outline and the final version.
- **A commit guard.** It checks every commit and push for client names, links, email addresses, local paths, keys, money amounts
  and unexpected file types. It blocks everything if it cannot run.
- **Fewer approval prompts.** It writes settings that let Claude Code and Codex work freely in the private folder, and tells
  them to keep client folders read only.

**The guard cannot recognize a client fact that is not on your blocked-terms list.** Always read the diff before you approve a commit.

## Install
You need Claude Code, Git, Python 3.9 or later, and the [GitHub CLI](https://cli.github.com), signed in with `gh auth login`.

**macOS or Linux**
```bash
git clone https://github.com/emoney984/new-project-skill.git
mkdir -p ~/.claude/skills
cp -r new-project-skill/new-project ~/.claude/skills/
```

**Windows (PowerShell)**
```powershell
git clone https://github.com/emoney984/new-project-skill.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse new-project-skill\new-project "$HOME\.claude\skills\"
```

Start a new Claude Code session and type `/new-project`. To update later, pull this repo, delete the installed `new-project` folder
and copy it again.

## Use
```text
/new-project
/new-project project-001
```

- **First run:** it also sets up your toolkit repo, and can create a private one for you.
- **Later runs:** it reuses that repo and remembers your GitHub details in `~/.agent-workspace.json` on your computer.
- **Teammates** do not need the skill. They follow the README in the toolkit repo.

## Status
Early version. The scripts are tested on Windows, but not yet on macOS or Linux. To run the toolkit's tests, which use made-up data:

```bash
python new-project/assets/toolkit/_tools/test_toolkit.py
```

## Credit
The structure builds on the Interpretable Context Methodology by Van Clief and McDermott:
[paper](https://arxiv.org/abs/2603.16021) and [icm-architect](https://github.com/RinDig/icm-architect). This is a separate project
and is not affiliated with theirs.

## License
MIT. See [LICENSE](LICENSE).
