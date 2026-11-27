# Findings

## Source material

- Paper: `~/papers/2607.02807v1-SwarmResearch.pdf` (arXiv:2607.02807v1).
- Official repo: https://github.com/SwarmResearch/SwarmResearch cloned to `/tmp/SwarmResearch`.
- Skills found: `.claude/skills/{swarmresearch,swarmresearch-explorer,swarmresearch-optimizer}` and `.codex/skills/*`.
- Reproduction repo `SwarmResearch/swarmresearch-paper-reproduce` exists but clone failed with early EOF; not required for first implementation.

## Current local state

- `~/.config/local-agent/program.md` line 28 already states the adaptive fan-out directive, but no implementation exists.
- Installed `~/.agents/skills/swarm` and `arena` are fixed-N fan-out/candidate patterns, not Shepherd/Search-Agent population search.
- `run_subagent` supports background agents and `resume`, but not true forked conversation histories or per-subagent model selection.
- `agy` CLI supports `--print`, `--output-format json`, `--conversation/--resume`, `--model`, `--project`, so it is the best local headless runtime for Explorer/Optimizer sessions.
- `local-aider`/`cloud-aider` are single-shot aider wrappers; usable for cheap workers but no session forking.

## Paper details that matter for implementation

- Shepherd manages a population; Search Agents get local context only (worktree + findings.md; optimizers also parent history).
- Every Search Agent gets a new git branch/worktree; parent selection is the main steering lever.
- Explorer budget example was 25; paper Shepherd behavior used waves of ~4-8 agents.
- Fixed-scaling baseline: n concurrent agents × k serial iterations under fixed total budget; optimal fixed varied by task.
- Paper admits one run per task and between-run variance is a known limitation; robustness testing must measure seeds/tasks rather than claim certainty.

## Simulation findings (see RESULTS.md for tables)

- On smooth synthetic landscapes, narrow fixed scaling (width 1-2, deep serial) beats adaptive on best score; adaptive loses to best-fixed 3-6 (modes) and 1-4 (deceptive).
- Adaptive preserves diversity: family_count ~4.2-4.8, dominant_share ~0.62-0.69 vs fixedw1 collapse (1.0/1.0). Score cost vs best fixed is small (~0.02-0.05) and within seed noise.
- Oracle headroom is ~0.1-0.13 above all policies: synthetic agents are far from optimal; live LLM agents required for paper-level claims.
- Adaptive heuristic is sensitive: an exploitation-heavier ablation wins on smooth tasks but loses on the deceptive task. Diversity-first (v1) retained.

## Post-review harness corrections (v2)

- `collect --eval-cmd` is now authoritative over commit/findings self-reported scores; `reported_score` field preserves the self-report for audit. Pilot re-collected: all scores verified identical.
- Sim family labels now come from solution state (`--family` passed explicitly), fixing lineage-inherited label collapse (v1 fixedw1 family_count=1.0 was a measurement artifact).
- Orchestrator context is now behaviorally active: explorer fresh-mode choice excludes families named in context.
- Fixed-policy leftover budget now spent in a partial final wave (fixedw8 on b30 was using only 24/30 agents).
- Sign test (exact two-sided binomial) added to adaptive-vs-fixed comparisons.
- `improvements_by_type` and `invalid_agents` added to metrics.

## v2 sim results (see RESULTS.md)

- Modes: adaptive 0.7996 vs best-fixed parity (4W-5L, p=1.0); beats task-fixed 6W-3L (p=0.51). family_count 5.0, lowest dominant_share.
- Deceptive: adaptive loses to fixedw2 0W-5L (p=0.0625 borderline); beats task-fixed 3W-2L (p=1.0).
- Verdicts re-scoped: results apply to our deterministic heuristic + synthetic agents only, NOT to arXiv:2607.02807's LLM Shepherd.
