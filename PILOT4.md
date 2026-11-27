# PILOT-4 — typing/serial-depth ablation (`fixedw3-serial`)

Date: 2026-11-27. Preregistered in `paper/preregistration_pilot4.md` (committed
before any agent ran). Purpose: decompose the pilot-2 bundled-policy confound —
isolate agent typing + serial depth while holding width and parent-on-best
constant.

## Design

- Repo: `pilot4-serial/` — identical `prompt.md` and `task-eval/` (post-patch
  SHA-256 evaluator) to `pilot2-fixed`. Budget 9, maximize.
- Wave 1: 3 explorers on `main` (identical to fixedw3 wave 1).
- Waves 2–3: 3 optimizers each wave, **all** parented on the current best
  valid agent (serial chains on the leader). No steering context, no
  family-exclusion context, no collapse response, no shepherd judgment.
- Differs from `pilot2-fixed` (fixedw3) only in agent type after wave 1 —
  the mechanism observed driving pilot-2's +0.018. Differs from
- `pilot2-repo` (adaptive bundle) by removing steering, collapse response,
  and shepherd content.

## Results (all 9 valid, authoritative `--eval-cmd`)

| agent | type | wave | depth | score | mechanism (taxonomy) |
|---|---|---|---|---|---|
| r1 | explorer | 1 | 1 | 5.6438 | WRAPPER (pick-min bz2/lzma/zlib whole-stream) |
| r2 | explorer | 1 | 1 | 5.8405 | AC-WORD (segmented entropy portfolio + word-AC) |
| r3 | explorer | 1 | 1 | 5.8382 | LZ-DICT (adaptive dict + order-0 token AC) |
| r4 | optimizer | 2 | 2 | 5.8661 | AC-WORD refinement of r2 |
| r5 | optimizer | 2 | 2 | 5.8682 | AC-WORD refinement of r2 |
| r6 | optimizer | 2 | 2 | 5.8662 | AC-WORD refinement of r2 |
| r7 | optimizer | 3 | 3 | **5.8722** | AC-WORD refinement of r5 (piece-level mixed-block detection) |
| r8 | optimizer | 3 | 3 | 5.8694 | AC-WORD refinement of r5 |
| r9 | optimizer | 3 | 3 | 5.8692 | AC-WORD refinement of r5 |

Metrics: best **5.8722**, depth histogram {1:3, 2:3, 3:3}, improvements=7,
no invalid runs, no exploits. Family count under preregistered taxonomy:
1 dominant (AC-WORD, 8 agents) + WRAPPER + LZ-DICT singles.

## Comparison

| arm | best | vs ceiling (~5.885) | mechanism families (blind taxonomy) |
|---|---|---|---|
| fixedw3 (pilot2-fixed) | 5.8653 | −0.020 | 1 (AC-WORD ×9) |
| **fixedw3-serial (pilot4)** | **5.8722** | −0.013 | 1 dominant + 2 singles |
| adaptive bundle (pilot2-repo) | 5.8836 | −0.002 | 3 (AC-WORD 6, BWT-CM 1, LZ-DICT 1) |

## Preregistered interpretation

Rule: "serial between → partial attribution; report as such."

- Serial typing alone: fixedw3 → pilot4 = **+0.0069** of the bundle's
  +0.0183 total ≈ **38%** of the score gap.
- Remaining ~0.011: consistent with (a) better wave-1 launch points —
  adaptive's r2 base scored 5.8633 vs pilot4's best explorer 5.8405 —
  and (b) steering/shepherd effects we did not isolate.
- Serial chains compounded reliably without any steering: depth-3 chain
  r2(5.8405)→r5(5.8682)→r7(5.8722), +0.032 over the parent — the same
  mechanism that drove the adaptive arm's r2→r4→r7 chain.
- Diversity did NOT come from seriality: all six wave-2/3 optimizers
  refined one family. Family escapes in pilot-2 required explorer-side
  steering context — consistent with the pilot-3 finding.

## Disclosed asymmetries

- Pilot-4 ran entirely on the post-patch evaluator; pilot-2 had a 6/3
  pre/post-patch split per arm.
- Wave composition was still chosen by a human operator; only the
  *content* (steering/shepherd) was removed.
- Single task, n=9, unseeded stochasticity — directional, not significant.
- Family labels assigned post hoc by the author from agent summaries;
  mechanisms are unambiguous here (all optimizers refined r2's portfolio).
