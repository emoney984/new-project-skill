---
name: new-project
description: Set up a workspace for a new consulting project (engagement), with a generic GitHub toolkit repo and a private folder for client work. Use when the user asks to set up a new project, engagement, client workspace or toolkit repo.
argument-hint: "[engagement code] [client library folder]"
disable-model-invocation: true
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/setup.py" *)
---

# New project

Set up a workspace for a consulting engagement. The toolkit files are bundled in `assets/toolkit/`, and
`scripts/setup.py` copies them. Never retype or rewrite them.

The user may have given details here: $ARGUMENTS

Skill folder: `${CLAUDE_SKILL_DIR}`. On macOS, use `python3` wherever a command says `python`.

## Non-negotiable: GitHub holds the generic toolkit only
- Never put client, personal or proprietary information in the repo, even though it is private. That covers contents,
  file names, branch names, commit messages and the repo's own name.
- Client information lives only in `private_root`: firm-only OneDrive or a local folder.
- Never commit or push without showing the file list, the full diff and the message, and getting a clear yes. One yes covers both.
- If unsure whether something is private, treat it as private.

## Other rules
- Never create, change, move or delete anything in a client location.
- Do not open pricing, budget, invoice or KYC files, or recordings. Never record fees or rates.
- Do not change global Git settings, use `--no-verify`, force-push or rewrite history.
- Keep client details out of your own memory files. They belong in the engagement's Memory Bank.
- Mark guesses *(inferred)* and unknowns `TBC`.

## 1. Look (change nothing)
1. Run `python "${CLAUDE_SKILL_DIR}/scripts/setup.py" check`. It shows saved defaults from earlier runs and what the toolkit repo holds.
2. If there are no defaults, get the GitHub details with `gh api user --jq '"\(.login) \(.id)"'`. The noreply address is
   `<id>+<login>@users.noreply.github.com`.
3. Find likely client libraries in the user's synced OneDrive and SharePoint folders. List folder names only.
4. Once you know the client library, list its names up to three levels deep. Look for draft and deliverable folders, transcripts,
   and AI files from an older setup (`_Cline/`, `.clinerules`, `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.git/`).

## 2. Ask once
Send **one message** with your best guess beside each item, so the user can reply "yes" or correct a few lines.

**Needed:**
- engagement code: neutral, such as `eng-001`. Suggest the next unused number in the repos folder
- client library folder, and the client's own synced site if there is one
- private folder. Ask the user to confirm that no client or outside guest can open it
- first run only: toolkit repo, initials, GitHub username and noreply address

**Use these unless the user says otherwise:**
- keeper (runs roll-ups): the user
- stages: `01_intake`, `02_analysis`, `03_draft`, `04_review`
- modules: those you found signs of, from `client-site`, `client-system`, `outside-tools`, `transcripts`
- drafts and deliverables folders: your best match in the client library
- data limits and retention terms: `TBC` until the sources show them

Do not ask for blocked terms in the chat. The user types them into a file in step 4.

**First run with no toolkit repo:** offer to create a private one with a neutral name, such as `consulting-toolkit`. After a yes, run
`gh repo create <owner>/<name> --private`. For a repo that exists, check that
`gh repo view <owner>/<name> --json visibility` says `PRIVATE`. If it does not, stop.

## 3. Create
```bash
python "${CLAUDE_SKILL_DIR}/scripts/setup.py" create --repo "<url>" --code "<code>" --user "<initials>" \
  --github-user "<name>" --email "<noreply address>" --private "<folder>" --client-docs "<folder>" [--client-site "<folder>"]
```
Use forward slashes. If it says `STOP`, explain it and fix the cause. Never work around it.

- **NEW TOOLKIT:** do every step below.
- **EXISTING TOOLKIT:** skip step 5. If files differ from the skill's copy, mention it at the end and offer to update them as a
  separate toolkit change. The repo's copy may hold deliberate team changes, so do not overwrite it.
- **OLDER TOOLKIT** or **NOT A TOOLKIT:** stop. Suggest a new, empty repo. An older repo's history may hold client information.

Run every later command from the new repo folder.

## 4. Blocked terms and permissions
1. Give the user the full path of `blocked-terms.txt` in the private folder. Ask them to add client names, acronyms, project and system
   names, domains, and the names of client people, their own team and partners. Wait until they say it is done.
   If a teammate has already filled it in, ask them only to check it.
2. Run `python _tools/work.py agents`. If you may not write agent settings, ask the user to run it.
3. Run `python _tools/work.py doctor`. Fix every `FIX` line. For a new toolkit, "Tracked files have problems" must also be clear.

## 5. Commit the toolkit (new toolkit only)
1. If the user changed the stages, update `stages/`, the stage list in `AGENTS.md` and the paths in each contract together. Keep the
   `NN_name` pattern and generic wording. Stage those files by name.
2. Run `python _tools/test_toolkit.py`. It takes about a minute, and every line must say `PASS`.
3. Run `python _tools/guard.py all`. It must print nothing.
4. Show the file list, the diff and the message `repo: add workspace toolkit`. The files are the skill's own, so point out anything
   that differs from `assets/toolkit/`. After a clear yes, commit and push to `main`.

## 6. Fill in the private folder
Write only to `private_root`.

1. Run `python _tools/work.py task "Set up workspace"`.
2. Read these sources in order, as far as they exist: signed SOW or approval, latest proposal, latest status report, RAID log, roles
   list, recent decision notes. Put text extracts in `scratch_root`.
3. Fill in `CONTEXT.md` and the six Memory Bank files. Cite a source for every fact. Record people by name and role only. If a teammate
   already filled them in, leave them alone.
4. Name the keeper in `activeContext.md`.
5. Complete the log, write "none" under "Memory Bank changes", and set `status: done`.

This is the only task that may edit the Memory Bank directly.

## 7. Check
- `python _tools/work.py doctor` says OK.
- `git status --short` shows nothing, and `main` matches `origin/main`.
- You changed nothing in a client location.
- **Cold start:** using only the files, starting at `AGENTS.md`, can you say what this engagement is, what is in progress, where a new
  draft goes and what must pass first? If not, fix the files.

## 8. Older setup (only if step 1 found one, and the user says yes)
Copy the old Memory Bank, outputs and build files to `private_root`, and compare counts and hashes. Never copy them into the repo.
Ask before removing each old item. If an old repo held client information, say that it is still in the GitHub history, give the
options (archive, delete, or have an administrator remove it) and leave that decision to the user.

## 9. Report
Keep it short:
- what was created and where, and the test results
- what is still inferred or `TBC`, and anything skipped or failed
- next step: open the new repo folder in the agent and start a new session there, so its rules and permissions load
- if others will join, a message to paste to them: the repo link, "follow Setup in the README", how to reach the private folder, and who
  the keeper is. Remind the user to send it through a firm channel.
