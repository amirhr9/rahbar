# CLI commands

Use this skill's absolute `scripts/leader.py` as LEADER. Run paths are `.planning/leader/NAME`. Commands emit JSON, except guide prints installed instructions. Read `--help` for exact args.

```bash
python3 "$LEADER" doctor
python3 "$LEADER" init --project /absolute/project --name main --goal "Fix login crash" --profile quick --detail full
python3 "$LEADER" route --run /absolute/project/.planning/leader/main --bounded
python3 "$LEADER" task --run /absolute/project/.planning/leader/main --id repair --skill agent-skills --goal "Fix and test login" --criterion "regression passes"
python3 "$LEADER" guide --run /absolute/project/.planning/leader/main --skill agent-skills
python3 "$LEADER" adapter --run /absolute/project/.planning/leader/main --task repair --op list
python3 "$LEADER" run --run /absolute/project/.planning/leader/main --task repair -- python3 -m unittest
python3 "$LEADER" evidence --run /absolute/project/.planning/leader/main --task repair --file /absolute/project/fixed.py --repro "Source used by regression tests"
python3 "$LEADER" verify --run /absolute/project/.planning/leader/main --task repair --results /absolute/project/criteria.json
python3 "$LEADER" resume --run /absolute/project/.planning/leader/main
python3 "$LEADER" report --run /absolute/project/.planning/leader/main
```

| Command | Behavior |
|---|---|
| doctor | Read-only discovery and local readiness probes |
| init | New run only; hashed immutable inputs, goal/detail/profile |
| route | Record active/standby/excluded choices with reasons; flags bounded/map/milestone/memory/external/compress/lossless/exclude |
| task | Goal/criteria/dependencies/inputs/outputs/time/attempt budget |
| guide | Read currently selected specialist instructions |
| adapter | Execute builtin operation for the task's assigned skill |
| run | Execute authorized project tool argv in project cwd, no shell parsing |
| evidence | Read-only project-local evidence snapshot with SHA-256 |
| attach-case | Link an existing specialist case below the project |
| verify | Validate criteria/evidence/inputs/dependencies |
| blocked | Record concrete blocker |
| resume | Recover interruptions, detect changed outputs, identify next tasks |
| status | Read state and current integrity diagnostics |
| report | Save JSON/Markdown report with gaps |
| register | Add inspected installed skill manifest for this run, initially untested |
| supersede | Replace a task while preserving all its criteria/exit expectations; retain history, reroute dependencies |

Full detail omits Headroom even with compress requested. External flags describe needs, not provider authorization. Explicit exclusions win. Excluded/nonactive task specialists are rejected until deliberate rerouting. Cycles/unknown dependencies are rejected. Use direct run only for authorized tools after reading intent, not to circumvent routing. Long-lived device operations use their own persistent PTY lifecycle.

For a negative reproduction test, declare `--expected-exit 'baseline fails=1'` on the task with criterion `baseline fails`. A failed process cannot meet a default exit-zero criterion. Keep reproduction and final green regression checks distinct.

GSD `adapter --op init -- --workflow quick` selects quick context explicitly; profile quick selects it by default. Missing official workflow prerequisites remain visible; follow onboarding when a complete GSD setup is needed, and continue unrelated bounded work. Never invent a ROADMAP merely to claim a gate passed.

Replace a failed outdated contract with `supersede --task OLD --by NEW --reason TEXT`. The replacement must preserve its criteria; this does not mark unmet requirements passed. Historical uncheckpointed logs/snapshots remain visible and are never overwritten or accepted automatically.
