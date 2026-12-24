# 01 Intake: agree what is being made and from which sources
Paths are relative to `private_root`. `{topic}` is the topic folder.

## Inputs
- This run: the user's request, and the client documents they name
- Every run: `Memory Bank/projectbrief.md`

## Process
1. Write the question to answer, the audience, the deliverable, the deadline and what "done" means.
2. List the sources to use, newest first. Note gaps and sources that disagree.
3. Pull out only the facts the work needs, each with its citation.

## Outputs
- `work/{topic}/01_intake/output/brief.md`
- `work/{topic}/01_intake/output/sources.md`

## Check
**Agent.** The brief names the question, audience, deliverable and what "done" means, and every source opens. Ask the user only
about gaps or conflicts that would change the work, all in one message. Record it in `check.md`.
