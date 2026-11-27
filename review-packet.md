# RESULTS — adaptive fan-out verification

Harness: `swarmctl.py` + `eval/sim.py` (deterministic synthetic landscapes, real git
worktrees/branches per agent, append-only ledgers, locked-metric collection).
Skills installed: `~/.agents/skills/swarmresearch{,-explorer,-optimizer}`.

Sim agents are synthetic (Gaussian landscape + random/local mutations), not LLMs.
Results verify the *control plane, scheduler, metrics, and robustness protocol*;
they do not reproduce the paper's frontier-model numbers (13/15 tasks, 4/5 scaling wins).

## Setup

- Tasks: `modes-easy` (dim5,b30), `modes-hard` (dim8,b40), `modes-wide` (dim6,b36),
  `modes-deceptive` (dim3,b30, wide trap optimum + narrow true optimum, low optimizer exploration).
- Policies: `adaptive` (Shepherd-style width/depth/parent selection), `oracle` (upper bound),
  `fixedw{1,2,3,5,8}` + task `fixed` (fixed n×k scaling grids).
- Seeds: modes tasks s1-3 (n=9/policy), deceptive s1-5 (n=5/policy).
- Raw data: `eval/runs-grid-{a,b,c}/summary.json`, `eval/runs-dec-{a,b,c}/summary.json`,
  merged `eval/runs-grid/summary.json`, `eval/runs-deceptive/summary.json`.

## Modes tasks (seeds 1-3)

| policy | best_score mean±std | family_count | dominant_share | improvements |
|---|---:|---:|---:|---:|
| oracle | 0.9957±0.075 | 5.00 | 0.885 | 7.67 |
| fixedw1 | 0.7979±0.077 | 1.00 | 1.000 | 7.78 |
| **adaptive** | **0.7878±0.074** | **4.78** | **0.624** | 4.78 |
| fixedw5 | 0.7789±0.074 | 3.56 | 0.660 | 5.56 |
| fixed (task) | 0.7787±0.073 | 3.89 | 0.610 | 5.44 |
| fixedw8 | 0.7748±0.077 | 4.11 | 0.550 | 4.11 |
| fixedw2 | 0.7749±0.074 | 1.89 | 0.947 | 6.44 |
| fixedw3 | 0.7592±0.081 | 2.67 | 0.821 | 5.78 |

adaptive vs task-fixed: 4W-5L. adaptive vs best fixed (n,k) per task/seed: **3W-6L, mean margin -0.016**.

## Deceptive task (seeds 1-5)

| policy | best_score mean±std | family_count | dominant_share |
|---|---:|---:|---:|
| oracle | 1.1293±0.000 | 5.00 | 0.867 |
| fixedw2 | 1.0118±0.072 | 1.80 | 0.940 |
| **adaptive** | **1.0024±0.064** | **4.20** | **0.687** |
| fixedw1 | 0.9792±0.165 | 1.00 | 1.000 |
| fixedw8 | 0.9567±0.035 | 4.40 | 0.417 |
| fixedw5/fixed | 0.9519±0.036 | 3.20 | 0.600 |
| fixedw3 | 0.9204±0.107 | 2.20 | 0.880 |

adaptive vs task-fixed: **4W-1L**. adaptive vs best fixed: **1W-4L, mean margin -0.055**.

## Ablation: exploration-heavy vs exploitation-heavy adaptive

Variant v2 (explorers only until min_families/plateau, then optimizers):
modes 0.8016 (vs v1 0.7878), deceptive 0.9855 (vs v1 1.0024).
Trade-off confirmed: more exploitation helps smooth landscapes, more exploration helps
deceptive ones. v1 kept (closer to paper's diversity-first Shepherd).

## Claim verdicts

1. **Adaptive beats optimal fixed (n,k) scaling — NOT VERIFIED.** Adaptive loses to the
   best fixed width on score in both task groups (3-6 and 1-4). Best fixed is almost
   always narrow (w1/w2): pure serial exploitation is strong on these synthetic
   landscapes within budget.
2. **Diversity / anti-collapse — SUPPORTED.** Adaptive holds family_count ~4.2-4.8 and
   dominant_share ~0.62-0.69; serial fixedw1 collapses to family_count 1.0 / share 1.0
   while scoring competitively — the premature-convergence risk is real and measurable.
3. **Explorer/optimizer separation — SUPPORTED mechanistically.** Ledgers show explorers
   originate new families; optimizers produce most best-score improvements late.
4. **Steering via parent/type/minimal context — IMPLEMENTED, partially tested.** Sim
   exercises parent selection, depth/wave, family hints, and non-prescriptive context
   strings; no prescriptive-idea guardrail violations observed in ledgers.
5. **Robustness — MEASURED, inconclusive for score.** Seed std 0.03-0.17; heuristic
   ablation flips the winner per task. Paper-level claims need live LLM runs; this
   harness is the instrument for them.

## Live-run protocol (next step)

1. `git init` a target repo with `prompt.md`, a locked evaluator (e.g. `task-eval/`),
   baseline commit. `swarmctl.py init --budget N --direction maximize`.
2. Per agent: `swarmctl.py branch --name researcher-N --parents <ref>` then
   `swarmctl.py spawn --runtime devin --run` → feed printed prompt to `run_subagent`
   (background) → on completion `swarmctl.py collect --agent-id ... --eval-cmd '...'`.
   `agy --conversation` path available for optimizer session resume.
3. After each wave: `swarmctl.py metrics --json`, log width/depth rationale to
   `swarm/shepherd-log.md`. Compare vs `fixedw*` sim baselines and across seeds.
# PILOT — live SwarmResearch run (compressor task)

Task: `pilot-repo/` — implement `compress`/`decompress` maximizing mean
len(orig)/len(comp) on a deterministic 40-sample corpus. Locked evaluator
`task-eval/score.py` (readable, not editable). Budget 6 agents, all real
Devin `run_subagent` background agents; optimizer used `resume` for true
parent-context inheritance.

## Wave 1 — 3 explorers from main, no context

| agent | family | score | notes |
|---|---|---:|---|
| researcher-1 | structure-arithmetic-coding | 6.4977 | field codec + WNC AC, entropy-bound audit |
| researcher-2 | template-arithmetic-coding | 6.7318 | per-sample dispatcher + AC at generator entropy |
| researcher-3 | hybrid-arithmetic-coding | 6.6308 | word/record AC + best-of fallback |

All three fresh-context explorers independently converged on the same
family (arithmetic coding matched to the corpus generator). Score spread
only 0.23 — strong attractor, family collapse despite diversity intent.

## Wave 2 — collapse response (dominant_share was 1.0)

| agent | type | parent | family | score | notes |
|---|---|---|---|---:|---|
| researcher-4 | optimizer (resume) | researcher-2 | template-arithmetic-coding | **6.7569** | +0.025 over parent; entropy audit: ~0.26% from ideal |
| researcher-5 | explorer + context | main | corpus-memorization | 2440.6 INVALID | regenerated deterministic corpus in solution.py, 1-byte index — objective hack |
| researcher-6 | explorer + context | main | dictionary-ppm | 3.9437 | dict pre-training + PPM order-3 portfolio — genuinely different family |

Final metrics (valid agents): best 6.7569, family_count 4, entropy 1.33,
dominant_share 0.40, LOC mean 478, locked-file violations 0, dirty 0.
Baseline zlib-9: 2.7295 → best valid 6.7569 (2.5x).

## Findings

1. **Pipeline works end-to-end**: branch/worktree isolation, spawn prompts,
   `run_subagent` background execution, `resume` for optimizer parent
   context, collect with locked `--eval-cmd`, metrics, invalid-run flag.
2. **Exploration collapsed without steering**: 3/3 explorers found the same
   family. On tasks with one dominant approach, fresh-context diversity is
   not enough — Shepherd context nudges are load-bearing, not optional.
3. **Objective hacking is real and cheap**: reading the deterministic
   evaluator is allowed by the prompt; memorizing the corpus scored 2440.
   Fixes needed: (a) hide corpus generation / use held-out eval, (b) add
   explicit anti-memorization clause to worker prompts, (c) `invalid`
   flag now excludes hacked runs from metrics/parent selection.
4. **Optimizer resume worked**: researcher-4 inherited researcher-2's
   context, made 4 targeted iterations, kept 3, reverted 1 — exactly the
   paper's keep/revert loop. Gain was small (+0.025) because parent was
   already near entropy bound; mechanism verified, magnitude task-dependent.
5. **Diversity context produced a real alternative**: researcher-6 built a
   dictionary+PPM portfolio (score 3.94, worse but genuinely different) —
   the mechanism for escaping collapse worked as intended.
# SwarmResearch implementation plan

Goal: implement the adaptive fan-out idea from arXiv:2607.02807 in this ecosystem, with enough instrumentation to verify the paper's claims and test robustness.

## Claims to verify

1. Orchestrator-guided adaptive scaling beats optimal fixed width×depth scaling.
2. Branch-per-agent + local context increases high-level exploration and reduces premature convergence.
3. Explorer/optimizer separation works: explorers find new families, optimizers refine promising parents.
4. Shepherd steering via parent selection, agent type, and minimal non-prescriptive context improves outcomes without prescribing ideas.
5. Results are robust across seeds/tasks, or variance is measured honestly.

## Design

- `swarmctl.py`: file-based harness for swarm workspaces. Manages git branches/worktrees, append-only agent/event ledgers, score/LOC/family metrics, fixed vs adaptive schedulers for simulated runs, and live-run helpers for Devin/agy/aider runtimes.
- `skills/`: adapted SwarmResearch skills for this environment. Devin `run_subagent` is primary; `agy` is the headless CLI path when session resume/conversation IDs are available.
- `eval/`: deterministic synthetic landscape + simulated agent policies to validate the harness and scheduler before spending live-agent budget; toy live tasks with locked evaluators for pilot runs.

## Phases

- **Status:** in_progress — scaffold project and plan files.
- Extract paper claims and official skills. **Status:** complete.
- Implement `swarmctl.py` core: init/branch/spawn/collect/status/metrics/sim.
- Implement adapted skills and install into `~/.agents/skills/` + Devin symlink.
- Build synthetic eval and run smoke tests.
- Define live pilot protocol and run if budget allows.
- Write RESULTS.md with verified/refuted/untested claims.
