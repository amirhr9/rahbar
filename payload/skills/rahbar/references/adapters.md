# Specialist adapters

Resolve current frontmatter names. `guide` reads installed SKILL.md; `adapter` logs an actual task invocation. Read selected instructions before use. The leader invocation supplies explicit task-scoped composition while standalone independence remains unchanged.

| Specialist | Adapter operations | Boundary |
|---|---|---|
| gsd-core | workflow NAME; agent NAME; init; state; prepare | init is context, not completed planning |
| agent-skills | list; read PATH; prepare | select one relevant subskill, not all 25 |
| ponytail | list; read PATH; prepare | preserve complete behavior and explanation depth |
| task-observer | list; read PATH; prepare | retrospective; no silent skill changes |
| graphify | extract; cluster; mcp ARGS; prepare | project output, no semantic model labeling |
| claude-mem | list; read PATH; worker-status; prepare | no automatic capture/start; ingestion/search require configured upstream interface |
| headroom | help; prepare | real compression needs inspected SDK semantics, original retention and semantic verification |
| omniroute | health; prepare | health is not inference; provider operations use its legitimate selected-provider workflow |
| reverse-orchestrator | doctor; init; route; triage; guide; status; next; verify; report; review | attach a case; device operations stay in Android Test persistent PTY |
| mobile-app-orchestrator | doctor; detect; init; route; guide; catalog-search; status; next; verify; report | attach a `.planning/mobile-app/<case>/` case; owns design/RTL/QA/security/release gates |

`prepare` runs the selected specialist's doctor and may restore pinned caches. It is explicit and logged, unlike Rahbar doctor. All arguments are arrays; no shell interpolation. Never put credentials in argv/logs/evidence; use specialist private mechanisms and redacted observations.

Graphify parser coverage determines supported code; do not extract smali/DEX as supported AST source. Inferred edges require source assessment. Rebuild stale maps when sources change.

Reverse-case records stay authoritative. Android Test must use one persistent PTY; import stable case evidence afterward. Successful triage/review does not meet missing device-test criteria. Snack previews are only for compatible Expo prototypes, never APK/ADB.

Optional capabilities remain dormant. No hooks, external tunnels, implicit gateway/worker starts, key imports or background monitoring are introduced.
