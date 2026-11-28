# Preregistration: pilot-6 `fixedw3-steered` on the retrieval task

Written **before** pilot-6 runs. Timestamp: 2026-11-28. Cross-task
replication of the pilot-5 steering-channel ablation on the pilot-3 retrieval
task (Jaccard top-k, score = 10·precision·√(min(1,20/elapsed)), per-solution
sha256 corpus seed).

## Motivation

Pilot-5 showed on the compression task that the deterministic
family-exclusion steering context alone ≈ reproduced the adaptive bundle's
score and diversity. Pilot-6 tests whether that result replicates on a
structurally different task — discrete optimum (all agents can hit 10.0),
where the measurable signal is mechanism diversity and budget efficiency,
not peak score.

## Arm spec

- Repo: `pilot6-steered/` — `prompt.md` and `task-eval/` from `pilot3-fixed`
  master (commit 92dd8f6, tightened budgets). Budget 9, maximize.
- All 9 agents are **explorers** (no optimizer typing), 3 waves of 3,
  parented on current best — same structure as pilot3-fixed's fixedw3.
- Waves 2–3 explorers receive `--context` naming mechanism families already
  in the ledger (same `context_for_explored`-style rule as pilot-5).
  Wave 1 gets none. No collapse-response judgment, no shepherd decisions.

## Comparison arms (existing, same task)

| arm | repo | policy | best | taxonomy families |
|---|---|---|---|---|
| adaptive bundle | pilot3-repo | typing+steering+shepherd | 10.0 | 5 |
| fixedw3 | pilot3-fixed | explorer-only | 10.0 | 3 |
| **fixedw3-steered** | **pilot6-steered** | **explorers + steer ctx** | TBD | TBD |

## Preregistered analysis

Primary: mechanism-family count under the preregistered retrieval taxonomy
(blind relabel by independent agent after completion) and no-op rate —
score is expected to saturate at 10.0 for all arms.
Secondary: best score (sanity), elapsed-time distribution, depth histogram
(expected all depth-1 explorer lineage via parent-on-best).

Interpretation (decided now):
- steered families ≈ adaptive (5) >> fixedw3 (3) → steering replicates as the
  diversity driver cross-task.
- steered ≈ fixedw3 → compression finding was task-specific; steering's value
  is task-contingent (report boundary condition).
- Intermediate → partial replication; report counts exactly.

## Disclosed asymmetries

- All-post-patch-era evaluator; pilot-3 arms ran same evaluator throughout.
- Deterministic always-on steering (waves 2–3) vs adaptive's reactive
  collapse-response — same simplification as pilot-5.
- n=9, single task — directional; family counts are the primary signal.
- Retrieval taxonomy from `preregistration_pilot4.md` (EXACT-INDEX,
  BITSET, MATVEC, LSH, DENSE-BITPACK, OTHER).
