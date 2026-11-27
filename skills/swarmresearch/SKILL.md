---
name: swarmresearch
description: "Orchestrate a population of explorer/optimizer search agents for open-ended discovery with adaptive fan-out, git-branch isolation, local context, and instrumented verification. Use for autoresearch-style optimization, open-ended research loops, or when the user asks for swarm/adaptive fan-out rather than fixed-N parallel coverage."
confidence: high
last_verified: 2026-11-27
---

# SwarmResearch

Organize a population of search agents toward multiple breakthroughs on an open-ended problem. This is the instrumented local adaptation of arXiv:2607.02807 / github.com/SwarmResearch/SwarmResearch.

## When to activate

- Long-running open-ended optimization or discovery where a single agent would converge prematurely.
- The user wants adaptive parallelism depth, not a fixed number of workers.
- Work needs branch-per-agent versioning so competing high-level approaches survive.

Do not activate for fixed-N coverage/races (`swarm`, `arena`), sequential stage contracts (`stage-workspace`), ordinary task decomposition, or one-off edits.

## Invariants

- Initialize a diverse population of ideas.
- Maintain diversity; avoid idea collapse.
- Prioritize effort on promising ideas without discarding promising non-best branches.
- Make consistent progress and break plateaus with new families, not only more polishing.
- Search agents decide their own experiments. The shepherd selects parents, agent type, concurrency, and minimal non-prescriptive context; it does not prescribe specific ideas.

## Runtime mapping

Primary runtime is Devin `run_subagent`; headless long runs can use `agy` through `swarmctl`.

- Explorer: fresh context. Devin `run_subagent` with `profile: subagent_general`, `is_background: true`; or `swarmctl spawn --runtime agy --run`.
- Optimizer: inherits parent context when the runtime supports it. Prefer Devin `run_subagent` `resume` on the parent agent id, or `agy --conversation <session_id>` via `swarmctl`. If unavailable, spawn fresh with parent summary and record `optimizer_mode=summary` in context; do not claim forked history.
- Aider/local/cloud wrappers are fallback executors only; they do not provide session forking.

## Instrumented workflow

Work inside the target git repo. All state lives under `swarm/` and branches/worktrees under `.worktrees/`.

1. Initialize once: `python3 ~/projects/swarmresearch/swarmctl.py init --budget <N> --direction maximize|minimize`.
2. Ensure the task has `prompt.md`, a locked evaluator or explicit judge protocol, and an optional baseline commit.
3. For every search agent:
   - `swarmctl.py branch --name researcher-N --parents <baseline-or-tip>`
   - `swarmctl.py spawn --agent-id researcher-N --type explorer|optimizer --branch researcher-N --parents <same> --parent-agent <id-or-empty> --family <label-if-known> --wave <w> --depth <d> --runtime devin --run`
   - For Devin, use the printed prompt in `run_subagent`; after it finishes run `swarmctl.py collect --agent-id researcher-N --session-id <subagent-id> --exit-code <0|1> --eval-cmd '<locked evaluator>'`.
   - For agy, `--runtime agy --run` executes and waits; then collect the same way.
4. After each wave, run `swarmctl.py metrics --json` and append the decision rationale to `swarm/shepherd-log.md`: observed best, families, plateau signal, chosen width/depth, why.

Never let search agents edit `prompt.md`, evaluator code, or `swarm/` ledgers. `findings.md` is agent-writable lineage memory; it is not a locked surface.

## Adaptive fan-out policy

Do not use a fixed N unless the user explicitly requests a fixed-scaling baseline.

- Initial phase: spawn a small diverse explorer wave from baseline (default 3–6, bounded by budget). No optimizers until clear bests exist.
- Width heuristic: `width = clamp(1 + competitive_family_count + plateau_bonus, min_width, max_width)`. Use larger fan-out for plateaus and family discovery; use width 1–2 for serial refinement of a clear winner.
- Depth: explorers usually depth 1 from baseline or diverse parents; optimizers/serial explorers increment depth from their parent. Record `wave`, `depth`, `family`, `parent_agent`, and `parents` for every agent.
- Plateau response: if best score has not improved for `patience` completions, increase explorers from baseline and underexplored families; add only non-prescriptive context (explored families, strengths/weaknesses, complementary findings). Never prescribe the next idea.
- Collapse guard: if one family dominates (>~70% of completed agents) while best score stalls, force new-family explorers from baseline before more optimizers.
- Budget: keep spawning until the user budget is exhausted or the user stops the run. Progress is always possible via new families or serial chains.

## Minimal context guardrail

Search agents see only their worktree plus any prompt context you add. Add context only when necessary and keep it non-prescriptive.

- Good: "Already explored families: X, Y. Current leader is strong on speed but fails edge constraints; another family improved validity but lost accuracy. Decide your own experiment."
- Bad: "Implement beam search with width 16 and a learned scorer." That assigns the idea.
- Better plateau context: "Leading family fails hard constraint satisfaction; constraint-first alternatives improved validity but lost answer quality. Look for a different tradeoff without assuming the current repair step is right."

## Verification and robustness

- Locked evaluator: keep scoring outside the editable surface when possible. `swarmctl collect` flags changes to `task-eval`, `evaluator/`, and `prompt.md`; treat those runs as invalid.
- Commit contract: agents commit with `{experiment} | score = {score}` or a failure reason. Collect parses score, LOC changed, files changed, family, and dirty state.
- Metrics to report: best score, family count/entropy, dominant-family share, depth histogram, mean/median LOC per attempt, best-score improvement count, locked-file violations, dirty agents.
- Robustness: one run is not evidence. For claims, run multiple seeds/tasks and report mean/variance and win/loss/tie vs fixed scaling. Use `eval/sim.py` for deterministic harness checks before live runs.
- Do not claim the paper's 13/15 or 4/5 results locally; those depend on frontier models, budgets, and tasks. Report what this harness measured.

## Worker skills

- `swarmresearch-explorer`: fresh-context one-idea search agent.
- `swarmresearch-optimizer`: parent-refining agent with bounded iterations.

## References

- Paper: arXiv:2607.02807, `~/papers/2607.02807v1-SwarmResearch.pdf`
- Official skills/repo: https://github.com/SwarmResearch/SwarmResearch
- Local harness: `~/projects/swarmresearch/swarmctl.py`, `~/projects/swarmresearch/eval/sim.py`
