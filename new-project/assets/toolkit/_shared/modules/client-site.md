# Module: client site
The client's own site, synced to `client_site_root`.

- Read only, with no exceptions. OneDrive sends any change straight back to the client.
- "Copy to SharePoint" never means this site.
- Files may be cloud-only, and opening one downloads it. Open only what the task needs.
- From workbooks that may hold real records, take the structure only: fields, types and IDs of requirements.
- If the folder is empty, ask the user to sync it.
