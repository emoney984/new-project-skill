# Procedures
Read only the section you need.

## Start a topic
1. Check `work/` in `private_root` for a topic that already fits.
2. Agree which stages it needs. Small jobs may need only `03,04`.
3. Run `python _tools/work.py topic "<name>" --stages 01,02,03,04`.

## Copy to SharePoint
"Copy" and "move" both mean copy. The original stays in `private_root`.
1. Confirm the file has passed its check. If it has not, tell the user and ask whether to share it as a draft.
2. Use the drafts folder named in the engagement's `CONTEXT.md`. Use the deliverables folder only when the user says it is final.
3. Run `python _tools/work.py share "<file>" "<folder>"`.
4. Record the path of the copy in the task log.

## Roll up the task logs
The keeper runs this, usually weekly or when several logs are waiting. Only one person may run it at a time.
1. Confirm the user is the keeper named in `activeContext.md`, and that OneDrive has finished syncing.
2. Run `python _tools/work.py list`. Resolve any conflict copies first.
3. Read every log with `status: done`, oldest first. Leave open and blocked logs alone.
4. Apply the routine edits. Each fact goes in one file only. Keep text outside the `ai-managed` markers unchanged.
5. Ask once, as one list, about logs that disagree and changes to scope, deliverables or approved decisions. Never choose for the user.
6. Read the edits back and show a short summary. Then run `python _tools/work.py archive <task id>` for each log that is fully applied.
7. Keep `activeContext.md` under 80 lines. The archived logs are the history.

The roll-up needs no task log of its own.

## Check the workspace health
Run `git pull --ff-only` to get toolkit updates. If it fails, say so and carry on. Then run
`python _tools/work.py doctor` and `python _tools/work.py list`. Report OK, Watch or Fix for each finding. Also flag
done logs older than a week and topics with an output but no `check.md`. Fix nothing without a yes.

## Change the toolkit
1. Write the change in generic words. A rule for one client belongs in `private_root` instead.
2. Run `python _tools/test_toolkit.py` if a script or hook changed.
3. Show the file list, the full diff and the commit message. Ask the user to check that nothing identifies a client or person.
4. After a clear yes, stage the files by name, commit and push. If anything changes after the yes, ask again.

## Close out the engagement
Only with the engagement lead's approval.
1. Roll up all finished logs, and list any that are still open.
2. Follow the retention terms recorded in `Memory Bank/systemPatterns.md`.
3. List exactly what would be deleted and wait for a yes. OneDrive keeps deleted files in its recycle bin, so mention that too.
4. Report what was deleted and what remains.
