# Module: outside tools and MCP servers
- These rules apply to every agent.
- Ask before adding any tool or server. Explain what it can read and where it sends data.
- Pin third-party tools as shallow git submodules in `Tools/<tool>/`. List the source, licence, commit and use in `Tools/README.md`.
- Never edit a submodule, run `npm install` inside one, or use a tool's hosted service without approval.
- Updating a tool is deliberate: review the changes, licence and network calls, test it, then follow "Change the toolkit".
- MCP servers are set up per person, outside the repo, with auto-approve empty.
- Queries leave the firm. Use generic terms only: no client names, document text or data.
