# PILOT-5 — steering-channel ablation (`fixedw3-steered`)

Date: 2026-11-27. Preregistered in `paper/preregistration_pilot5.md` (committed
before any agent ran). Completes the 2×2 decomposition of the pilot-2
bundled-policy confound: this arm has steering context but **no optimizer
typing** — all 9 agents are explorers.

## Design

- Repo: `pilot5-steered/` — identical `prompt.md` and `task-eval/` (post-patch
  SHA-256 evaluator) to `pilot2-fixed`. Budget 9, maximize.
- Waves 1–3: 3 explorers each, parented on current best — same structure as
  fixedw3.
- Waves 2–3 explorers received `--context` naming mechanism families already
  in the ledger (same mechanism as sim `context_for_explored`). Wave 1 got
  none. Deterministic rule, no collapse-response judgment, no shepherd
  decisions per agent.

## Results (9/9 valid, authoritative `--eval-cmd`)

| agent | wave | score | mechanism (taxonomy) |
|---|---|---|---|
| r1 | 1 | 5.8667 | AC-WORD portfolio (block-bypass + best-of stream) |
| r2 | 1 | 5.8474 | AC-WORD portfolio (block-classified + word/run AC) |
| r3 | 1 | 5.8550 | AC-WORD portfolio (per-2048B min raw/bz2/word-stream) |
| r4 | 2 | 5.8694 | AC-WORD refinement (priors; ignored steer, stayed in family) |
| r5 | 2 | 5.8668 | AC-WORD refinement (codec candidates; stayed) |
| r6 | 2 | 5.7441 | **ESCAPE: single-stream token AC** (no segmentation/portfolio) |
| r7 | 3 | 5.8694 | AC-WORD (two-pass dict codec candidate; never won) |
| r8 | 3 | 5.3780 | **ESCAPE: sparse-context PPM byte coder** |
| r9 | 3 | **5.8810** | AC-WORD (embedded English vocab prior + two-pass dict codec) |

Metrics: best **5.8810**, depth {1:3,2:3,3:3} (all explorer type),
improvements=4, no invalid runs, no exploits. Blind preregistered-taxonomy
relabel (`paper/reviews/blind_relabel_p5.md`): **2 families** — AC-WORD 8
(single-stream token AC counts as AC-WORD; two-pass dict codec is a
parameterization, not LZ-DICT) + OTHER 1 (r8 sparse-context PPM byte cascade
with AC backend — ambiguous taxonomy call, flagged by relabeler).

## 2×2 final comparison (pilot-2 task, blind-taxonomy families)

| arm | typing | steering | shepherd | best | families |
|---|---|---|---|---|---|
| fixedw3 | no | no | no | 5.8653 | 1 |
| fixedw3-serial | yes | no | no | 5.8722 | 1 dominant + 2 singles |
| **fixedw3-steered** | **no** | **yes** | no | **5.8810** | **2** (AC-WORD ×8, PPM-OTHER ×1) |
| adaptive bundle | yes | yes | yes | 5.8836 | 3 |

## Preregistered interpretation

Rule: "steered ≈ adaptive >> others → steering is the main driver."

**Result: steering ≈ adaptive on score; near-parity on diversity.** Steered-best
5.8810 vs adaptive 5.8836 (Δ=0.0026, noise-level at n=9); families 2 vs 3 under
the strict taxonomy (the token-AC escape collapses into AC-WORD; only the PPM
byte cascade counts separately). The family-exclusion steering context alone
reproduced nearly the entire bundle effect. Typing/seriality added +0.0069
over fixedw3 in pilot-4 but contributes ~nothing once steering is present.

## Mechanism notes

- **Steering produced escapes without typing**: r6 (token-AC, wave 2) and r8
  (PPM byte coder, wave 3) are genuine family escapes — the pilot-2 pattern
  reproduced with zero optimizer agents.
- **But steering is permissive, not deterministic**: r4/r5/r7 received the
  same context and stayed in-family (refinement is rational when the parent
  is near ceiling — the context says "non-prescriptive"). 2/6 steered
  explorers escaped vs ~2/3 in the adaptive arm.
- **Typing's unique residual**: optimizer *prompting* ("refine, don't
  pivot") is what keeps serial chains in-family — useful for exploitation,
  harmful for escape. Explorer+steering escapes; explorer+best-parent still
  compounds score (r9 +0.012 over parent).
- **Confound disclosure**: "parented on current best" already creates serial
  lineage regardless of agent type — pilot-4's typing ablation was not
  perfectly clean; explorer-on-best chains implicitly.

## Disclosed asymmetries

- All-post-patch evaluator; pilot-2 arms had 6/3 pre/post split.
- Wave-1 launch quality was luck: steered arm's best explorer hit 5.8667
  (vs 5.8405 pilot-4, ~5.83 adaptive) — part of the final gap is stochastic.
- r9's 5.8810 is ~0.004–0.008 below estimated ceiling; adaptive's 5.8836
  ~0.002–0.007 below — both effectively at ceiling.
- n=9, single task, unseeded — directional, not significant.
