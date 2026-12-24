# Workspace rules and map
For every AI agent (Claude Code, Codex, Cline and others) and every person. This is the only rules file. Files such as
`CLAUDE.md` just point here. On macOS, use `python3` wherever a command says `python`.

## Locations
Each person's paths are in `.workspace.json` (git-ignored).

| Key | Holds | Access |
|---|---|---|
| this repo | Generic rules, stage contracts, blank templates, scripts | Change only on request |
| `private_root` | Memory Bank, task logs, work and outputs | Read and write freely |
| `scratch_root` | Throwaway files on this machine | Read and write freely |
| `client_docs_root` | Client document library | Read only |
| `client_site_root` | Client's own site, if used | Read only, no exceptions |

## Rules
**1. Nothing private goes into this repo.** It is on GitHub.
- Never write client, personal or proprietary information here: names, facts, decisions, outputs, extracts,
  client-specific code, file names, branch names or commit messages. If unsure, treat it as private.
- Never save to the repo because another folder is missing. Stop and ask.
- Do not copy private facts into your own memory or settings files. The Memory Bank is the shared memory.

**2. Client locations are read only.**
- Never create, change, move or delete anything there, including through a script or terminal command.
- One exception: when asked to "copy to SharePoint", use `work.py share`. It writes only to `client_docs_root`.
- Cite client documents by relative path. To work on one, copy it to `scratch_root`.
- Never open recordings, or pricing, budget, invoice or KYC files. Never record fees or rates.
- Never put regulated personal data in prompts, logs or outputs.

**3. Each task has its own log.** This covers any task that changes a file or records a decision. Quick questions need no log.
- **Start:** run `python _tools/work.py list`. If another person has an open task on the same topic, ask before changing it.
  Then run `python _tools/work.py task "<title>" --topic NN --stage NN`.
- **Read:** `CONTEXT.md` and `Memory Bank/activeContext.md` in `private_root`, then any done logs on this topic.
- **Write only in your own log.** To continue another person's work, start a new task with `--continues <task id>`.
- **Never edit existing Memory Bank files during a task**, including `activeContext.md`. List the changes in your log.
  New files in `corpus/` and `decisions/` are fine. Only the roll-up updates the rest.
- **Finish:** complete the log and set `status: done`, or `blocked` with the reason. Never reopen a done log.

**4. Keep moving, and stop only where it matters.**
- Work in `private_root` and `scratch_root` without asking. Make sensible choices and note them in the log.
- Do the checks marked "agent" or "script" yourself. Stop for the ones marked "person", and never record a pass they did not give.
- Mark guesses *(inferred)* and unknowns `TBC`. Never turn a proposal into a decision.

**5. Ask first, once, in plain words, before you:**
- commit or push. Normal work never needs it. Show the file list, full diff and message. One yes covers both steps;
- delete, move or overwrite work outside `scratch_root`, apart from archiving logs in a roll-up;
- change these rules, the guard or permission settings, or add a tool, MCP server or outside service.

Never use `git add -A`, `git add .`, `--no-verify` or force-push. If the guard blocks something, fix the content.

## Where to go
Load only the row you need.

| Task | Read |
|---|---|
| Work on a topic | `stages/<stage>/CONTEXT.md` for the current stage only |
| Start a topic, share a file, roll up logs, check health, change the toolkit, close out | That section of `_shared/procedures.md` |
| Name, version, build or check a file | `_shared/conventions.md` |
| Write client-facing text | `_shared/style.md`, then `Memory Bank/systemPatterns.md` in `private_root` |
| Use a module listed in the engagement's `CONTEXT.md` | `_shared/modules/<module>.md` |

Stages: `01_intake` → `02_analysis` → `03_draft` → `04_review`. Each reads the previous stage's `output/`. Skip any a topic does not need.

Status: tasks are in `work.py list`, stages in each `output/` folder and its `check.md`, and deliverables in `Memory Bank/progress.md`.
