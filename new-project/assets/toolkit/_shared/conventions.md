# File conventions

## Where things go in `private_root`
| What | Where |
|---|---|
| Stage outputs | `work/NN - <Topic>/<stage>/output/` |
| Build scripts and content for a topic | `work/NN - <Topic>/_build/` |
| Task logs | `Tasks/`, then `Tasks/archive/` after roll-up |
| Topic notes used by several tasks | `Memory Bank/corpus/<topic>.md` |
| Decisions, one per file | `Memory Bank/decisions/YYYY-MM-DD-<title>.md` |

Probes, text dumps, renders and copies of client files go in `scratch_root`. Never keep the only copy of anything there.

## Versions
- Name outputs `<Short name> - <Title> vN.<ext>`. Each iteration is a new file. Never overwrite an earlier version.
- Numbers on topic folders never change, even when a topic is retired.

## Builds
- Change the source in `_build/` and rebuild. Never edit a generated file by hand.
- Scripts read folder paths from `.workspace.json`. Never write a machine path into a script.
- A script stops if its output version already exists.
- Where possible, add a check script that prints PASS or FAIL lines, including wording the client must not see.
- A script useful to every client can move to `_tools/`, with all client content removed. See "Change the toolkit".

## Check files
Save `check.md` beside the output:

```text
pass
files: <exact file names and versions checked>
by: <person, script or agent>, <date>
notes: <anything to carry forward>
```

The first line is `pass` or `fail: <why>`. A new version needs a new check.

## Sources
Cite every fact with its source path and page, slide or sheet. Use `client_docs:` or `client_site:` and a relative path.
