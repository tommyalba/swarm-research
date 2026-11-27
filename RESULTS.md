# RESULTS — adaptive fan-out verification (v3, post-round-2-review)

**Threat model / trust boundary (added per Round-2 review):** the locked
evaluator is authoritative only when `--eval-cmd` is supplied and succeeds;
a failed eval now yields `score_source="eval_cmd_failed"` with NO silent
fallback to self-reported scores. Self-reported scores remain possible only
when no evaluator is configured — treat those as unverified. Excluding
`invalid` runs is manual/post-hoc shepherd judgment, not an automated
control; a determined exploiter can still probe evaluator leakage (the
corpus-memorization run demonstrated this). Budget is enforced at spawn
(`--force` overrides). These are guardrails for a single-operator harness,
not a security boundary for adversarial agents.

**Metric circularity caveat:** `family_count=5.0` is partly guaranteed by
construction — `need_explorers` keeps spawning explorers until `min_families`
distinct modes appear, and context-exclusion pushes away from seen modes.
Diversity verdicts therefore measure the scheduler's own rules as much as
search behavior; interpret dominant_share/entropy comparatively, not
absolutely.

Harness: `swarmctl.py` + `eval/sim.py` (deterministic synthetic landscapes, real git
worktrees/branches per agent, append-only ledgers, locked-metric collection).
Skills installed: `~/.agents/skills/swarmresearch{,-explorer,-optimizer}`.

**Scope statement (revised after peer review):** "adaptive" here is *our*
deterministic scheduling heuristic (`adaptive_width`, plateau/family rules in
`eval/sim.py`), NOT the paper's LLM-driven Shepherd Agent. Sim agents are
synthetic (Gaussian landscape + random/local mutations), not LLMs. These
experiments test the *control plane, scheduler mechanics, metrics, and
robustness protocol* — they do not reproduce, refute, or even simulate the
paper's frontier-model results (13/15 tasks, 4/5 scaling wins, speculative-
decoding case study). Any statement below is scoped to this heuristic and
these synthetic agents.

## Setup

- Tasks: `modes-easy` (dim5,b30), `modes-hard` (dim8,b40), `modes-wide` (dim6,b36),
  `modes-deceptive` (dim3,b30, wide trap optimum + narrow true optimum).
- Policies: `adaptive` (our heuristic), `oracle` (upper bound),
  `fixedw{1,2,3,5,8}` + task `fixed` (fixed n×k scaling grid; leftover budget
  now spent in a partial final wave — fixed in v2).
- Seeds: modes tasks s1-3 (n=9/policy), deceptive s1-5 (n=5/policy).
- Family labels are derived from solution state (`mode` field), not from
  agent-writable findings text (fixed in v2 — v1 let lineage-inherited
  findings lines masquerade as the agent's own family).
- Steering context is now behaviorally active in sim: explorer fresh-mode
  choice excludes families named in orchestrator context (fixed in v2 —
  v1 recorded context but never read it).
- Sign test (two-sided exact binomial) added to all W/L comparisons.
- Raw data: `eval/runs2-modes/summary.json`, `eval/runs2-deceptive/summary.json`
  (v1 data preserved in `eval/runs-grid*/`, `eval/runs-dec*/`).

## Modes tasks (seeds 1-3, n=9/policy)

| policy | best_score mean±std | family_count | dominant_share | improvements |
|---|---:|---:|---:|---:|
| oracle | 0.9957±0.075 | 5.00 | 0.885 | 7.67 |
| fixedw1 | 0.7979±0.077 | 4.67 | 0.629 | 7.78 |
| **adaptive** | **0.7996±0.072** | **5.00** | **0.552** | 5.89 |
| fixed (task) | 0.7787±0.073 | 4.78 | 0.524 | 5.44 |
| fixedw5 | 0.7789±0.074 | 4.67 | 0.571 | 5.56 |
| fixedw8 | 0.7761±0.076 | 4.89 | 0.479 | 4.44 |
| fixedw2 | 0.7749±0.074 | 4.67 | 0.661 | 6.44 |
| fixedw3 | 0.7592±0.081 | 4.22 | 0.660 | 5.78 |

adaptive vs task-fixed: **6W-3L**, mean margin +0.021, sign-test p=0.51 (n.s.).
adaptive vs best fixed per task/seed: **4W-5L**, margin −0.005, **p=1.0 (n.s.)** —
no significant difference detected vs the best fixed (n,k), i.e. fixedw1.
(Caveat: a sign test cannot establish equivalence — this is absence of
evidence for a difference, not evidence of parity. Also, family_count is
capped at 5 modes, so diversity metrics saturate.)

## Deceptive task (seeds 1-5, n=5/policy)

| policy | best_score mean±std | family_count | dominant_share |
|---|---:|---:|---:|
| oracle | 1.1293±0.000 | 5.00 | 0.867 |
| fixedw2 | 1.0118±0.072 | 4.00 | 0.753 |
| fixedw1 | 0.9792±0.165 | 2.60 | 0.900 |
| **adaptive** | **0.9728±0.041** | **5.00** | **0.567** |
| fixedw8 | 0.9657±0.036 | 4.80 | 0.440 |
| fixedw5/fixed | 0.9519±0.036 | 4.20 | 0.527 |
| fixedw3 | 0.9204±0.107 | 3.40 | 0.840 |

adaptive vs task-fixed: 3W-2L, p=1.0 (n.s.). adaptive vs best fixed:
**0W-5L**, margin −0.085, **p=0.0625** — the minimum attainable two-sided
p at n=5, so this design cannot reach conventional significance; treat as a
directional loss to fixedw2 on the deceptive task only.

## Claim verdicts (re-scoped)

1. **"Adaptive beats optimal fixed (n,k)" — NOT SUPPORTED for our heuristic.**
   No significant difference on smooth tasks (p=1.0, equivalence not
   established), directional loss on deceptive (0W-5L, p=0.0625 = min
   attainable at n=5). This says nothing about the paper's LLM Shepherd.
2. **Diversity/anti-collapse — SUPPORTED, with a circularity caveat.** Adaptive
   holds family_count=5.0 (all modes) and the lowest dominant_share in both
   groups — but see the metric-circularity caveat above: part of this is
   guaranteed by the scheduler's own stopping rules. Note v1's "serial fixed collapses to 1 family" was partly a
   measurement artifact (lineage-inherited family labels); corrected, fixedw1
   still shows higher dominant_share (0.63-0.90 vs 0.55-0.57) but real
   family diversity via mode-switching.
3. **Explorer/optimizer separation — MECHANISM VERIFIED, attribution now
   measured.** `improvements_by_type` is recorded; pilot showed explorer 2 /
   optimizer 1 best-score improvements. Sim claim "optimizers produce most
   late improvements" is partially supported (fixedw1 improvements 7.8-8.8
   are mostly optimizer-driven by construction).
4. **Steering via parent/type/minimal context — NOW FUNCTIONAL IN SIM.**
   Context family-exclusion actually changes explorer mode choice (v2);
   family_count rose to 5.0 across the board. Still untested: whether an
   LLM shepherd's *semantic* steering helps — that requires live runs.
5. **Robustness — MEASURED.** Seed std 0.04-0.16; sign tests now reported;
   heuristic ablation (v1 vs v2 exploration share) flipped winners per task
   in v1 runs — policy conclusions are landscape-dependent.

## Live pilot (see PILOT.md)

6 real `run_subagent` agents, budget 6, compressor task, locked evaluator.
Post-review: all scores re-collected via `--eval-cmd` (authoritative;
self-reported values were identical). Best valid 6.7569 vs zlib 2.7295.
One objective hack caught and invalidated. n=6 single task = anecdotal
pipeline evidence only.

## Related work / lineage (added post-review)

Our harness sits in the quality-diversity / evolutionary-search lineage the
source paper also draws on: MAP-Elites-style niching and population archives,
LLM-guided evolution (FunSearch/AlphaEvolve-lineage: Novikov et al. 2025,
Sharma 2025), EvoX (Liu et al. 2026, generates parent-selection programs),
CORAL (Qu et al. 2026, shared-filesystem multi-agent memory), and
autoresearch-style single-agent loops (Karpathy 2026). SwarmResearch's
distinctive mechanism is lineage-local context + branch-per-agent isolation
under an LLM Shepherd — our `swarmctl` implements the plumbing, not the
Shepherd's semantic judgment.

## Known limitations (peer-review-driven)

- No claim about arXiv:2607.02807 itself; our adaptive is a heuristic proxy.
- Synthetic agents ≠ LLM agents; landscape is Gaussian, not code search.
- "Best fixed" comparator is ex-post (oracle over the grid) — biases
  AGAINST adaptive; reported for completeness, not as the paper's protocol.
- Live pilot family labels are agent-reported; sim labels are state-derived.
- n=9/n=5 per cell; sign test is the only inferential statistic.
- Objective-hacking mitigations (invalid flag, anti-memorization clause)
  are asserted, not yet validated by a second attack attempt.
