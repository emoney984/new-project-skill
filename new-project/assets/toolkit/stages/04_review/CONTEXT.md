# 04 Review: make it ready to send
Paths are relative to `private_root` unless they start with `_shared/`. `{topic}` is the topic folder.

## Inputs
- This run: the latest file in `work/{topic}/03_draft/output/`, and `brief.md` and `sources.md` from intake if they exist
- Every run: `_shared/style.md`, `Memory Bank/systemPatterns.md`

## Process
1. Read it as the audience would. Does it answer the question in the brief?
2. Check every fact and number against its source.
3. Look for internal remarks, fees, personal data, file paths and hidden notes or metadata.
4. List problems by importance. Fix them in `_build/`, build a new version and repeat the draft check.

## Outputs
- `work/{topic}/04_review/output/review.md`
- `work/{topic}/04_review/output/<approved file>`, copied unchanged from the draft stage

## Check
**Person.** The engagement lead approves the exact version. Record it in `check.md`. Sending it to the client is a separate request.
