# SwarmResearch replication harness

Instrumented control plane (`swarmctl.py`) for population-search experiments over LLM agents: git-worktree isolation per agent, append-only ledgers, locked evaluators, deterministic metric collection, and invalid-run exclusion. Companion paper: *Instrumented verification of adaptive fan-out in LLM multi-agent search* (`paper/draft_v1.md`, `paper/main.tex`).

## Layout

- `swarmctl.py` — control plane: `init / branch / spawn / collect / status / metrics`
- `eval/sim.py` + `eval/tasks*.json` — deterministic synthetic-landscape simulator and task configs; per-run outputs under `eval/runs*/`
- `skills/` — swarmresearch orchestrator/explorer/optimizer skills (canonical copies in `~/.agents/skills/`)
- `pilot-*/` (live, not tracked) — the five live pilot repos; public snapshots + full git bundles under `artifacts/`
- `artifacts/` — exported evidence: per-pilot ledgers/prompts/solutions/evaluators, per-sim-run ledgers, and `bundles/*.bundle` (clone with `git clone <bundle> <dir>` to recover full agent-commit history)
- `paper/` — manuscript, reviews, integrity reports
- `RESULTS.md`, `PILOT*.md`, `findings.md`, `progress.md`, `task_plan.md` — experiment reports and logs
- `reviews/` — internal peer-review rounds (R1, R2)

## Regenerating artifacts

```
./tools/export_artifacts.sh
```

## Reproducing

Sim: `python3 eval/sim.py --task eval/tasks-modes.json --policy adaptive --seed 1 --budget 30 --out eval/runs-smoke/`

Live pilots require LLM subagents and are documented in `PILOT.md`/`PILOT2.md`/`PILOT3.md`.
