# PILOT-3 — live A/B on an UNSATURATED-HEADROOM task (discrete optimum)

Date: 2026-11-27. Budget: 9 agents/arm. Task: near-duplicate document
retrieval — `prepare(docs)` + `query(index, q, k)` over a hidden 20k-doc
corpus; score = `10 × precision@5 × sqrt(min(1, 20s/elapsed))`.
Anti-memorization: hidden corpus seeded by `sha256(solution.py)` — each
submission faces a unique corpus. Baseline (naive brute force) = 8.3056.
Ceiling = 10.0 (perfect precision + any elapsed ≤20s).

Repos: `pilot3-repo` (adaptive, shepherded) vs `pilot3-fixed` (fixedw3:
waves of 3 explorers on current-best parent, no steering).

## Headline

**Score: TIE — every agent that produced a working solution scored 10.0.**
The task has a discrete optimum (exact retrieval) that every competent
agent found. Orchestration differences are invisible in the score metric.

## What differed

| | Adaptive | Fixed |
|---|---|---|
| Best score | 10.0 | 10.0 |
| Mechanisms found | **5** (index, bitset, matvec, LSH+rescore, dense-bitpack) | **3** (index, bitset, matvec) |
| No-op / re-verify agents | 1 (optimizer correctly refused churn) | **2** (r5, r8 idled on ceiling) |
| Depth | {1:7, 2:2} — optimizer chains used | {1:9} — never went serial |
| Fastest | ~0.81s (scipy matvec, steered explorer) | 0.58s (numpy bincount) |
| Steered diversity escapes | 2/2 successful (matvec, LSH) | n/a (no steering) |

## Mechanism-level family accounting (consistent relabeling)

Family labels in agents.jsonl are mechanism-level for adaptive but
variant-level for fixed (same granularity caveat as pilot reviews).
Consistent relabeling:

- **Adaptive**: INDEX (r1,r2,r4,r6), BITSET (r3), MATVEC (r5,r7),
  LSH+RESCORE (r8), DENSE-BITPACK (r9) → 5 mechanisms
- **Fixed**: INDEX (r2,r3,r5,r7,r9), BITSET (r1,r6), MATVEC (r4,r8) → 3 mechanisms

Note: fixed found 3 mechanisms *without* steering — wave-1 fresh explorers
vary naturally. Adaptive's edge was waves 2–3: steering produced the two
most distinct mechanisms (LSH approximate-then-verify, dense bitpack)
that fixed never attempted.

## Findings

1. **Discrete-optimum tasks saturate score for BOTH policies.** When an
   exact method exists and is findable, orchestration can't differentiate
   on score — pilot-3 complements pilot-2 (asymptotic saturation) by
   showing saturation also occurs at a discrete ceiling.

2. **Steering still produced diversity under saturation.** Both steered
   explorers escaped the exact-index consensus: scipy matvec (fastest
   solution overall) and MinHash LSH + exact rescore. Fixed's wave-2/3
   agents mostly re-verified or made variant-level changes.

3. **Fixed policy wastes budget on saturated tasks.** 2/9 no-ops
   (re-verify only) + never exploited serial depth. Adaptive's Shepherd
   judgment allocated the same slots to diversity attempts.

4. **Anti-memorization corpus worked.** Zero exploits across both pilots'
   worth of attempts on this task — the per-solution corpus seed made
   precomputation pointless by construction.

5. **Speed was the only live axis and both arms reached ~0.6-1.2s** —
   20-30x under budget. Even the "slow" exact methods (bigint bitmask
   9.8s) scored 10.0. The budget was too loose to differentiate speed.

## Caveats

- Single task, n=9/arm, no statistical claims. Speed differences (0.58s
  vs 0.81s) are within noise and both max the speed factor anyway.
- Family labels remain shepherd-assigned (same limitation as before);
  consistent relabeling applied post-hoc here.
- "Fixed" is one specific policy (fixedw3), not the paper's baselines.

## Pilot-2 + pilot-3 combined reading

| Task type | Score differentiation | Diversity differentiation |
|---|---|---|
| pilot-2: asymptotic ceiling (~5.885) | adaptive +0.018 via serial opt chains | adaptive 5 fam vs fixed 1 |
| pilot-3: discrete optimum (10.0) | none — both saturate | adaptive 5 mech vs fixed 3 mech |

Orchestration value appears where the optimum is NOT trivially reachable:
serial refinement compounds (pilot-2) and steering escapes consensus
(both). On trivially-saturated tasks the difference shrinks to budget
efficiency — which still favors adaptive (fewer wasted no-ops) but is a
weaker claim.
