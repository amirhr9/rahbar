---
name: headroom
description: Use Headroom to compress and manage context in user-owned LLM applications when explicitly invoked.
---

# headroom

Read `references/work-adapter.md` first. This installation is independent and explicitly invoked; automatic cross-project activation is disabled.

Use `python3 scripts/tool.py doctor` to check integrity and readiness. Use `python3 scripts/tool.py source` to restore the pinned upstream tree, or `python3 scripts/tool.py read README.md` to read the primary guide. Preserve upstream relative paths. Read only resources needed for the task.

Use `python3 scripts/tool.py list` to discover bundled skills. Run the isolated executable with `python3 scripts/tool.py run -- --help` and consult its actual CLI help before work. Installation evidence is in `references/verification.json`; inspect it before claiming a feature was tested.

Use the isolated Python CLI or SDK. Core, code and MCP extras are installed. Proxy, ML and embeddings extras are optional and not installed. This adapter cannot alter the internal context or billing of this ChatGPT session. No proxy, MCP registration or API traffic is enabled automatically.
