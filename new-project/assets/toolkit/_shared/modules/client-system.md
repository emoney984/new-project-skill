# Module: read-only client system
The written examples are for the Salesforce CLI (`sf`). For another system, agree an equivalent list first.

- Use the neutral alias in `Memory Bank/techContext.md`. Usernames and tokens stay in the tool's own store.
- **Allowed:** list orgs, log in through the browser, query setup metadata, and run `COUNT()` or `GROUP BY` on business objects.
- **Never:** deploy, create, update, delete, import, run Apex, change users or passwords, or make any call that writes.
- Never select names, contact details, free text or other record-level data.
- Raw extracts go in `scratch_root`. Outputs hold findings only.
