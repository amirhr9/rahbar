---
name: claude-mem
description: Use the independent Claude-Mem runtime and integration resources for explicit memory tasks or host setup.
---

# claude-mem

Read `references/work-adapter.md` first. This installation is independent and explicitly invoked; automatic cross-project activation is disabled.

Use `python3 scripts/tool.py doctor` to check integrity and readiness. Use `python3 scripts/tool.py source` to restore the pinned upstream tree, or `python3 scripts/tool.py read README.md` to read the primary guide. Preserve upstream relative paths. Read only resources needed for the task.

Use `python3 scripts/tool.py list` to discover bundled skills. Run the isolated executable with `python3 scripts/tool.py run -- --help` and consult its actual CLI help before work. Installation evidence is in `references/verification.json`; inspect it before claiming a feature was tested.

The pinned npm CLI and upstream integration resources are installed. Do not run its interactive installer by default: it changes host hooks and provider settings. Automatic session capture is not enabled. Claude Code/editor lifecycle hooks are not native ChatGPT Work hooks. Provider/model setup and any worker activation must be assessed when requested; do not claim automatic memory is active.

Bun 1.4.2 is installed independently. Use `python3 scripts/tool.py worker -- status` for the local worker. Start only for an explicitly requested memory task; the worker has no session hooks here. The isolated worker health and SQLite creation test passed; model-driven memory ingestion has not been tested.
