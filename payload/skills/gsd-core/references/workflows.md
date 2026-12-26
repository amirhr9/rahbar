# Workflow routing

Read selected entrypoints with `python3 SKILL_DIR/scripts/gsd.py workflow NAME`; doctor returns all installed names. Do not load all 72 workflows into context.

| Request | Entrypoint |
|---|---|
| New project | new-project |
| Existing codebase without GSD | onboard |
| Continue / recover interrupted work | resume-work |
| Current state / next action | progress |
| Small bounded task | quick |
| Capture phase decisions | discuss-phase |
| Plan phase | plan-phase |
| Execute verified plans | execute-phase |
| Verify user-visible behavior | verify-work |
| Ship completed phase | ship |
| Record checkpoint before stopping | pause-work |
| Inspect command catalogue | help |

Use the official templates under the generated `host/.codex/gsd-core/templates/` and linked workflow resources. Inspect `package/docs/CLI-TOOLS.md` or `package/docs/reference/cli-tools.md` if present, and `package/gsd-core/bin/gsd-tools.cjs` for the exact installed tool commands.

Prefer `.planning/PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md`, phase plans and summaries. Preserve original files and match each task's verification criteria to the actual behavior. Do not mark a requirement complete merely because the implementation file exists.
