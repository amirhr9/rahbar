# Work host mapping

Use this mapping before executing official instructions. Upstream documents target several different hosts; this personal integration preserves their source while applying the current Work contracts.

| Upstream construct | Work implementation |
|---|---|
| Read / Glob / Grep | exec_command with explicit paths; rg / rg --files |
| Write / Edit / Bash | apply_patch or exec_command within authorized scope |
| AskUserQuestion | Available request_user_input for optional clarifications; otherwise a concise final question for essential missing requirements. Session-provided answers and authorization take precedence. |
| Agent / Task(subagent_type) | Load `gsd.py agent NAME`; use collaboration.spawn_agent with task-local request and the role text when explicitly needed by the workflow. Do not infer that TOML roles registered themselves. |
| Read an `@path` include | Read the actual file; `@` is notation, not automatic injection in this host. |
| ~/.codex/gsd-core/... or ~/.claude/gsd-core/... | Resolve under the `host` path returned by doctor, then `.codex/gsd-core/...`; for unconverted upstream references, use the `package` path, then `gsd-core/...`. |
| ~/.codex/agents/gsd-ROLE.toml | Use `gsd.py agent ROLE` to obtain the actual generated file. |
| gsd_run / node .../gsd-tools.cjs | `python3 SKILL_DIR/scripts/gsd.py tools --cwd PROJECT_DIR -- ARGS`; keep tool arguments unchanged. |
| /gsd-... / $gsd-... | Load `gsd.py workflow NAME`; apply the selected instructions to the current task. No automatic slash-command registration is claimed. |
| model-profile labels | Planning preferences only until an available provider accepts the specified model. Never fabricate a model switch. |
| Hook configuration | Generated for upstream compatibility, not active Work session hooks. |

Run doctor to obtain current paths after cache eviction or skill-directory reconciliation. Do not edit the upstream archive to replace absolute paths. The adapter translates host calls at use time, so rebuilding the cache restores the same upstream resources.

The archive contains upstream dependencies declarations, but optional MCP/standalone autonomous entrypoints are not activated. The state/planning tools and official installer tested for this integration run without those services. If a future selected command requires another dependency, check it explicitly and report the actual readiness.

Local installs run inside a dedicated cache host directory, avoiding overwriting other personal skills or the live host configuration. The saved personal skill, license and checksum-locked official distribution are the durable installation; generated runtime cache is recoverable. Project artifacts need their own durable project storage.
