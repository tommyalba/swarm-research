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

## Human-in-the-loop verification (~2 min per claim)

Every number in the paper traces to on-disk ledgers you can inspect directly — no trust required.

1. **Scores**: each pilot repo has `swarm/agents.jsonl` (append-only ledger, one record per agent state change; last record wins). Check any score:
   ```bash
   cd pilot2-repo && python3 ../swarmctl.py metrics   # authoritative re-scoring via task-eval/score.py
   grep '"agent_id": "researcher-7"' swarm/agents.jsonl | tail -1
   ```
   `score.py`/`dev_eval.py` in `task-eval/` is the locked evaluator; `--eval-cmd` re-runs it on the agent's committed worktree, so reported scores are reproducible, not self-reported.
2. **Code**: every agent worked on its own git branch inside the pilot repo (isolation is the experiment). `git -C pilot2-repo log researcher-7 --oneline` shows its commits; `.worktrees/` holds the actual code.
3. **Family labels**: mechanism families come from the preregistered blind taxonomy (`paper/preregistration_pilot4.md`), applied by an independent agent that never saw prior counts — reports in `paper/reviews/blind_relabel_*.md`.
4. **Invalid runs**: exploit/hack attempts are marked `"invalid": true` with `--invalid-reason` (e.g. the MT19937 evaluator exploit) — they are excluded from all reported numbers but kept in the ledger for audit.
5. **Being the shepherd**: wave-composition decisions (which agent type, which parent, what context) are the human role the paper studies. To sit in that seat on a future run: I run `swarmctl status/metrics`, show you the ledger, and you decide each wave per the skill rules — I only execute spawns and collect scores.
