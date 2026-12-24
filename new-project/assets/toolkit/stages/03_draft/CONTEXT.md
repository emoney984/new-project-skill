# 03 Draft: build the deliverable
Paths are relative to `private_root` unless they start with `_shared/`. `{topic}` is the topic folder.

## Inputs
- This run: `work/{topic}/02_analysis/output/`. If that stage was skipped, use the user's request.
- Every run: `_shared/conventions.md`, `_shared/style.md`, `Memory Bank/systemPatterns.md`
- Do not load: other topics

## Process
1. Write or update the source in `work/{topic}/_build/`.
2. Build the next version. Open or render it and look at the result.
3. Run the check script if there is one. Otherwise compare the draft with the outline line by line.

## Outputs
- `work/{topic}/03_draft/output/<Short name> - <Title> vN.<ext>`

## Check
**Script or agent.** The check script passes, or the line-by-line comparison finds no gaps. Record it in `check.md`.
