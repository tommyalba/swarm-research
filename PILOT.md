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

## Post-review corrections (academic-paper-reviewer panel, Major Revision)

- All six agents were re-collected with `--eval-cmd 'python3 task-eval/score.py'`:
  scores are now `score_source="eval_cmd"` (authoritative), identical to the
  self-reported values — agents reported honestly this time, but the harness
  no longer trusts self-reports when an evaluator is supplied.
- `improvements_by_type` now recorded: explorer 2, optimizer 1.
- Family labels in this pilot remain agent/self-reported (inherent to live
  runs); sim runs now derive family from solution state instead.
- Peer review (`reviews/`) flagged: n=6 single task is anecdotal evidence for
  the pipeline, not a general capability claim; the corpus-memorization hack
  was a predictable artifact of a readable deterministic evaluator.

## Findings

1. **Pipeline works end-to-end**: branch/worktree isolation, spawn prompts,
   `run_subagent` background execution, `resume` for optimizer parent
   context, collect with locked `--eval-cmd`, metrics, invalid-run flag.
2. **Exploration collapsed without steering**: 3/3 explorers found the same
   family. On tasks with one dominant approach, fresh-context diversity is
   not enough — in this run, orchestrator context nudges changed the outcome;
   whether that generalizes is untested (n=1 task).
3. **Objective hacking is real and cheap**: reading the deterministic
   evaluator is allowed by the prompt; memorizing the corpus scored 2440.
   Fixes needed: (a) hide corpus generation / use held-out eval, (b) add
   explicit anti-memorization clause to worker prompts, (c) `invalid`
   flag now excludes hacked runs from metrics/parent selection.
4. **Optimizer resume worked**: researcher-4 inherited researcher-2's
   context, made 4 targeted iterations, kept 3, reverted 1 — the keep/revert
   refinement loop described in the source skills. Gain was small (+0.025) because parent was
   already near entropy bound; mechanism verified, magnitude task-dependent.
5. **Diversity context produced a real alternative**: researcher-6 built a
   dictionary+PPM portfolio (score 3.94, worse but genuinely different) —
   the mechanism for escaping collapse worked as intended.
