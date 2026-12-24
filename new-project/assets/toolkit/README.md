# Consulting workspace toolkit
A generic, reusable setup for working with AI agents. Claude Code, Codex, Cline and others share the same folders, rules
and task logs, so people on one team can use different tools.
**It never holds client information, even though the repo is private.**

| Location | Holds |
|---|---|
| This repo (GitHub) | Rules, stage instructions, blank templates, scripts |
| Private folder (firm-only OneDrive, or your machine) | Client facts, task logs, outputs |
| Client library (OneDrive) | Client documents, which agents only read |

All the rules are in `AGENTS.md`.

## Setup (once per person, per engagement)
You need Git, Python 3.9 or later, and your AI agent. On Windows, type `python`; on macOS, type `python3`.

1. **Clone the repo to a local folder outside OneDrive.** Use one clone per engagement and a neutral folder name:
   `git clone <toolkit repo URL> eng-001`
2. **Turn on the guard and hide your email address** (find your noreply address in GitHub under Settings > Emails):
   ```bash
   git config core.hooksPath .githooks
   git config user.name "<your GitHub username>"
   git config user.email "<your GitHub noreply address>"
   ```
3. **Install the libraries:** `python -m pip install --user -r requirements.txt`
4. **Copy `.workspace.example.json` to `.workspace.json`** and fill in your paths. Use forward slashes, even on Windows.
5. **First person on the engagement only:** run `python _tools/work.py init`, then fill in `blocked-terms.txt` in the
   private folder.
6. **Cut the approval prompts:** run `python _tools/work.py agents`, then follow the table below.
7. **Check it:** `python _tools/work.py doctor` should say OK.
8. **Open the repo folder in your agent and start a new session.** Always open the repo folder, not the OneDrive folder.

### Approval prompts by agent
Step 6 lets Claude Code and Codex work freely in your private and scratch folders. The settings stay on your machine.

| Agent | What to do | What still asks |
|---|---|---|
| **Claude Code** | Accept the trust prompt for the folder | Repo edits, commits, pushes, copies to SharePoint, unfamiliar commands |
| **Codex** | Trust the project when asked | Writing outside the repo, private and scratch folders; commits; network access |
| **Cline** | Turn on auto-approve for reading. Leave editing and commands off. | Every edit and command |
| **Others** | Pre-approve the private and scratch folders only, if the tool can | Depends on the tool |

**Cline cannot limit auto-approved edits to chosen folders.** If you turn editing on, it can also change client files without
asking. Use Claude Code or Codex for long tasks if the prompts slow you down. Never use a "skip all approvals" mode here.

## Daily use
Tell the agent what you need. It logs the task, works in the private folder and stops when it needs a decision.

| Say | What happens |
|---|---|
| "Start a topic called ..." | Creates a numbered topic folder |
| "What's open?" | Lists tasks that are open or waiting for roll-up |
| "Copy to SharePoint" | Puts a dated copy of an output in the client library |
| "Roll up the task logs" | Updates the Memory Bank from finished logs (keeper only) |
| "Check the workspace health" | Checks your setup and gets toolkit updates |
| "Change the toolkit: ..." | Proposes a generic change, and commits only after you approve the diff |

## Working as a team
- **Each task has one log and one owner.** Two people never edit the same log.
- **One keeper updates the shared Memory Bank.** The keeper is named in `activeContext.md`.
- **One person works on a topic at a time.** The agent checks open logs first, but it only sees what OneDrive has synced.

## What the guard does
It checks every commit and push, and stops if it cannot run. It blocks unknown file types and folders, blocked terms,
local paths, client links, email addresses, keys and money amounts.

**It cannot spot a client fact that is not on the blocked list. Always read the diff before you approve it.**

## Problems
| Problem | Fix |
|---|---|
| The agent ignores the rules | Open the repo folder itself. If it still does, say "read AGENTS.md first". |
| Too many approval prompts | Run `python _tools/work.py agents` again, then restart the agent |
| Your folder paths changed | Update `.workspace.json`, remove the old paths from `.claude/settings.local.json`, then run `agents` again |
| `STOP` or `FIX` message | Follow the message, then run `doctor` again |
| `BLOCKED` message | Move the private content out of the repo. Never bypass the guard. |
| "May be a OneDrive conflict copy" | Compare the two logs, keep everything needed in the original, then delete the copy |
| Something private reached GitHub | Tell the engagement lead now. Deleting the file does not remove it from the history. |
