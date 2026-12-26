---
name: rahbar
description: Lead software projects and specialist orchestrators through task-scoped selection of GSD Core, Agent Skills, Graphify, Ponytail, Task Observer, Claude-Mem, Headroom, OmniRoute, Reverse Orchestrator and Mobile App Orchestrator (اپ‌ساز). Use when the user invokes رهبر, اورکستریتور رهبر, rahbar, asks to build/redesign/audit/release a mobile or Android app under the leader, or asks to run مهندسی معکوس or اپ‌ساز under the leader. Preserve requested detail, resume checkpoints, execute selected adapters and accept evidence-supported results.
---

# رهبر — Rahbar

Interpret «رهبر» as this skill. A conceptual question does not authorize project action. Complete the current user task within existing authorization; do not ask again for routine work. This is a current-host workflow with a deterministic CLI, not a permanent autonomous service or a replacement for the hosted model.

Resolve `LEADER` to this installation's absolute `scripts/leader.py`. Run `python3 "$LEADER" doctor` to discover installations by frontmatter name. Installed instructions, runtime readiness and verified task results are distinct. Doctor is read-only; it starts no runtime, worker, gateway or device.

Read [workflow.md](references/workflow.md) for authority and execution; [commands.md](references/commands.md) before CLI use; [adapters.md](references/adapters.md) for selected integrations; [contracts.md](references/contracts.md) for task acceptance. Use [capabilities.json](references/capabilities.json) as the builtin registry, not a claim that every capability passed a live test.

## Execute

1. Establish goal, project, observable acceptance, detail, immutable inputs and allowed changes. Inspect existing `.planning/` and specialist cases. Ask only for missing correctness-critical information. Choose quick/software/reverse/mobile/explain explicitly. For any request to build, redesign, audit, or release a mobile/Android app (Flutter, React Native/Expo, Kotlin/Compose, or hybrid), choose `mobile` so `mobile-app-orchestrator` («اپ‌ساز») is activated automatically.
2. Initialize or resume `.planning/leader/RUN/`. This is a delegation/evidence ledger, not a competing roadmap. GSD owns project planning; each specialist owns its technical case. Preserve user changes.
3. Route using task attributes; do not activate all eight skills. Full detail disables Headroom; explain/deep reverse omit Ponytail. Minimal implementation never authorizes incomplete explanations. Excluded skills stay excluded; missing optional tools do not stop unrelated work.
4. Read selected installed SKILL.md and necessary references before using it. The user's leader invocation authorizes the selected task-scoped composition. Standalone skills remain independent. Follow current host/user instructions over upstream prompts; no global hooks or service activation.
5. Use official GSD workflows: quick for bounded changes, onboard/new-project for larger work, resume-work/progress for existing projects. CLI init supplies context, not completed planning. Maintain GSD PROJECT/REQUIREMENTS/ROADMAP/STATE and phase files through its workflows, not a second planner.
6. Create bounded tasks with inputs, goal, expected outputs, acceptance and dependencies. Execute actual tools; loading instructions or exit zero does not prove application correctness. Require relevant behavior tests. Task Observer is retrospective, not a technical verifier.
7. Register immutable evidence and tests against the final relevant source revision. Mark unavailable device execution blocked, not passed. Retry/replan within budgets. Verify each contract and report complete/partial/blocked/failed plus gaps; skipped requirements remain unmet.
8. Checkpoint before stopping; resume interrupted work and check integrity first. Clean up owned resources through their specialist. Persist project deliverables under host storage rules; skill changes use Skill Creator commit/push.

## Precision and delegation

- Carry user detail through every handoff. Preserve raw logs/source. Graph inference and memory are hints, never substitutes for current evidence.
- Keep OmniRoute and Headroom off unless concretely needed. Use only task-authorized external provider/model/data/budget; gateway health is not model access. Headroom applies to user-owned external requests, never this hosted conversation. Do not compress protected exact evidence or full-detail work.
- Claude-Mem is optional recall, not automatic ChatGPT session capture. Essential decisions stay in project files even if its worker fails. Do not claim model-driven ingestion verified.
- Delegate reverse work to `reverse-orchestrator` / «مهندسی معکوس». Link its case and evidence IDs; preserve its hashes/state. Android runs use Android Test's persistent PTY; Snack does not validate APK/ADB.
- Delegate mobile/Android app work to `mobile-app-orchestrator` / «اپ‌ساز» (`--profile mobile`). Link its `.planning/mobile-app/<case>/` state and `report.json`; preserve visual, Persian/RTL, real-device, OWASP security, and release gates. Missing device or Xcode runtime remains `blocked`, never `passed`.
- Inspect other references/plugins before run-local registration. Metadata is not execution readiness. Bound delegation depth and keep it acyclic. Children cannot change parent goal/detail/acceptance.
- Use parallel agents only when authorized by the user or an applicable selected workflow. Separate write ownership. Otherwise execute roles sequentially and disclose same-agent review where material. Do not substitute paid providers for host collaboration.

Examples: «رهبر، این پروژه را بساز؛ توضیحات کامل بده»، «رهبر، این اپ اندروید را بساز»، «این اپ را با مهندسی معکوس تحت نظر رهبر تحلیل کن»، «رهبر، همین باگ را اصلاح کن»، «رهبر، از محل توقف ادامه بده».

Read [verification.json](references/verification.json) for measured tests and limits. Fixture results never prove the user's current app works.
