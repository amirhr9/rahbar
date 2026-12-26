---
name: task-observer
description: Observe completed work and propose evidence-backed improvements when TaskObserver is explicitly invoked.
---

# task-observer

Read `references/work-adapter.md` first. This installation is independent and explicitly invoked; automatic cross-project activation is disabled.

Use `python3 scripts/tool.py doctor` to check integrity and readiness. Use `python3 scripts/tool.py source` to restore the pinned upstream tree, or `python3 scripts/tool.py read SKILL.md` to read the primary guide. Preserve upstream relative paths. Read only resources needed for the task.

Use `python3 scripts/tool.py list` to discover bundled skills. Installation evidence is in `references/verification.json`; inspect it before claiming a feature was tested.

Review observations and propose skill improvements. Never start recording every turn merely because the upstream prompt requests it. Before changing personal skills, follow the host skill-creator workflow. Do not modify system skills.
