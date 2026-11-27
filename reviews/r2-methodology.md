# Re-Review Report (Round 2) — Methodology

**Reviewer**: Peer Reviewer 1 (Methodology), same seat as `reviews/methodology.md`.
**Scope**: Verify each Major/Minor weakness (W1–W8) and each consensus/roadmap item touching methodology against the revised `RESULTS.md` (v2), `eval/sim.py`, `swarmctl.py`, and new data `eval/runs2-modes/summary.json`, `eval/runs2-deceptive/summary.json`. All statistics below were independently recomputed from the `results` arrays, not copied from the `aggregate` blocks.

## Recomputation audit (all exact matches)

- runs2-modes (n=9/policy): every policy mean±std matches RESULTS.md table (adaptive 0.7996±0.0722, oracle 0.9957±0.0751, fixedw1 0.7979±0.0771, …). `adaptive_vs_fixed` = 6W-3L, margin +0.0209, p=0.5078. `adaptive_vs_best_fixed` = 4W-5L, margin −0.0046, p=1.0. Recomputed independently from per-run `best_score` fields — identical.
- runs2-deceptive (n=5/policy): all means match (adaptive 0.9728±0.0411, fixedw2 1.0118±0.0724, oracle 1.1293±0.0004). `adaptive_vs_fixed` = 3W-2L p=1.0; `adaptive_vs_best_fixed` = 0W-5L margin −0.0845 p=0.0625 — all recomputed, all match.
- `sign_test_p` verified against hand computation: two-sided exact binomial via tail-doubling. 6W-3L→0.5078, 4W-5L→1.0, 0W-5L→0.0625, 9W-0L→0.0039. Correct. Ties excluded from n (standard; ties=0 in all reported comparisons anyway).
- Budget fairness: every fixed* policy in both runs2 summaries has `agents_done == budget` (asserted programmatically over all 112 records). fixedw8/modes-easy now shows depth histogram {1:8, 2:8, 3:8, 4:6} = 30 agents — remainder wave works as intended.
- Pilot provenance: `pilot-repo/swarm/agents.jsonl` now shows all six agents re-collected with `score_source="eval_cmd"` and `reported_score` populated; eval scores identical to self-reported values; researcher-5 remains `invalid=True`. The `--eval-cmd`-first precedence in `cmd_collect` (swarmctl.py:424-435) is correctly implemented.

## Weakness-by-weakness verdicts

### W1 (Major) — Steering/context inert in sim → **ADDRESSED, with residual caveats**
`agent_experiment` now takes `context` (sim.py:115) and `explored_modes_from_context` (sim.py:108-112) parses the orchestrator string. I tested the parser directly on `context_for_explored` output: `"Already explored families (do not repeat these exact approaches): baseline, ensemble. Explore a different mechanism."` → `{baseline, ensemble}` — works. `run_adaptive` passes context only to explorers (sim.py:349); fresh-mode choice excludes listed modes (sim.py:121-127). Claim 4 is correctly re-scoped: "semantic steering requires live runs."
Residuals (minor, not blocking):
- (a) Exclusion applies only to the explorer fresh-mode branch. Optimizers retain an 8% uniform mode-switch (`sim.py:134-135`) that can re-enter excluded families, and explorer local-mutation (25% of draws) keeps the parent mode. Steering is partial, not absolute.
- (b) `family_hint` remains a dead parameter — every call site passes `None`; `--family` at spawn is overridden at collect by solution-state mode anyway. Vestigial.
- (c) **New circularity worth flagging**: context-exclusion mechanically pushes `family_count` toward 5.0 once enough explorer waves run — the diversity metric now partly measures the steering rule's compliance, echoing the panel's DA-C2 concern. `dominant_family_share` (0.55 vs 0.48-0.90) is the less mechanically-forced number and still favors adaptive. RESULTS.md should say this explicitly; "family_count rose to 5.0 across the board" is consistent with rule-driven coverage, not purely emergent diversity.
- (d) Parser fails open: any format drift in `context_for_explored` silently yields `set()` and disables steering with no error. Acceptable for a sim, worth a comment.

### W2 (Major) — Ablation "trade-off confirmed" overclaim → **PARTIALLY**
The phrase "trade-off confirmed" is gone. Verdict 5 now reads "heuristic ablation (v1 vs v2 exploration share) flipped winners per task in v1 runs — policy conclusions are landscape-dependent." I recomputed the v1 (`runs-grid`, `runs-dec-a`) vs v2 (`runs-ad2-*`) per-(task,seed) adaptive scores: deltas are mixed-sign within and across tasks (e.g., modes-easy s2 +0.080, deceptive s5 −0.138), consistent with "landscape-dependent." However: no new ablation runs were added, no paired test or CI was computed on the ablation delta itself, and "flipped winners" is asserted without a shown winner table. The minimal ask (downgrade the language) is met; the evidentiary ask is not. Severity reduced to Minor-equivalent.

### W3 (Major) — Pooled heterogeneous means, no inference → **PARTIALLY**
Sign tests are now reported for both W/L comparisons in both task groups — the cheapest and most important fix. But: the modes table still pools three heterogeneous tasks (dim 5/8/6, budget 30/40/36, different tuned hyperparameters) into one n=9 mean±std with no stated pooling rationale; no per-task breakdown appears in RESULTS.md even though the data supports it (I computed per-task means: adaptive 0.7875/0.8151/0.7961 across modes-easy/hard/wide — heterogeneity is real and visible); no CIs or paired bootstrap; ± remains unstated as sample sd (n−1, correct but undocumented). The negative headline verdict is robust to this; the diversity claim still rests on pooled comparisons.

### W4 (Minor) — Fixed grid budget under-use → **ADDRESSED**
`run_fixed` now spawns a partial remainder wave (sim.py:259-276): `remainder = budget − width×depth_count` optimizers parented on current top agents. Verified: zero budget mismatches across all fixed* records in runs2-modes and runs2-deceptive; fixedw8/modes-easy depth histogram confirms 24 grid + 6 remainder = 30.

### W5 (Minor) — Post-hoc best-fixed selection → **ADDRESSED**
RESULTS.md Setup and Known-limitations now explicitly call it "ex-post (oracle over the grid) — biases AGAINST adaptive; reported for completeness, not as the paper's protocol." Correct characterization of the winner's-curse direction.

### W6 (Minor) — Seed confound, 4 tasks/1 deceptive → **NOT ADDRESSED**
`Landscape(task, seed)` still shares the seed with agent RNG offsets; no remark on the confound; still one deceptive task. Acceptable as a stated limitation only if acknowledged — it is not mentioned anywhere in RESULTS.md. Remains Minor.

### W7 (Minor) — Oracle "upper bound" wording, std rounding → **NOT ADDRESSED**
Setup still says `oracle` ("upper bound"); `run_oracle` still refines only the argmax mode. Deceptive oracle row still reports `1.1293±0.000` while the true sample sd is 0.0004 — nonzero variance still hidden by rounding. Trivial fix, still unfixed.

### W8 (Minor) — Pilot n=1, post-hoc family labels → **ADDRESSED**
RESULTS.md now states "n=6 single task = anecdotal pipeline evidence only" and discloses "Live pilot family labels are agent-reported; sim labels are state-derived." Matches the suggestion.

## Consensus / roadmap items (methodology-relevant)

- **[SC-2b] Verdict scoping** — **ADDRESSED**: prominent v2 scope statement correctly disclaims that "adaptive" is a deterministic heuristic, not the paper's Shepherd, and that sim agents are synthetic.
- **[SC-4] Steering inert** — **ADDRESSED** (see W1; residuals noted).
- **[SC-3a] Inferential treatment** — **PARTIALLY**: sign test added; no CIs, no per-task inference, no multiplicity handling.
- **[SC-3b] Best-fixed naming** — **ADDRESSED** (see W5).
- **[SC-5] Ablation overclaim** — **PARTIALLY** (see W2).
- **[SC-7a] Seed confound / task count** — **NOT ADDRESSED** (see W6).
- **[SC-7b] Oracle bound / std rounding** — **NOT ADDRESSED** (see W7).
- **[SC-19] Report hygiene** — **PARTIALLY**: `improvements` column now backed by `improvements_by_type` in metrics (present in every runs2 record); `family_entropy` still computed but unreported; LOC conflation unaddressed.
- **[B1] Score provenance (Critical, R3-led)** — **ADDRESSED**: `--eval-cmd` is now authoritative (runs before self-reported scores), `reported_score` preserves the agent claim, `invalid_agents` is a first-class metric, and the pilot ledger confirms re-collection with identical values.
- **[B2] Invalid-exclusion sensitivity / memorization threat model** — **PARTIALLY/OUT-OF-SCOPE**: invalid flag and `invalid_agents` metric exist; no sensitivity analysis (metrics with researcher-5 included) and no held-out corpus. Primarily R3's lane; noted for completeness.

## New issues introduced in v2

1. **Steering-induced metric circularity** (moderate): family_count=5.0 across all adaptive runs is now partly a mechanical consequence of context-exclusion plus the scheduler's `min_families` explorer forcing — the diversity "SUPPORTED" verdict should be hedged to note the metric partially measures rule compliance. `dominant_family_share` remains the informative statistic.
2. **`explored_modes_from_context` fails open** (minor): regex silently returns `set()` on format drift; a `logging.warning` or assertion would prevent silent disablement.
3. **`improvements_by_type` ordering fragility** (minor): `compute_metrics` sorts by `finished_at` at seconds precision; simultaneous finishes fall back to stable ledger (spawn) order. Fine for sequential sim, could misattribute in parallel live runs.
4. **Dead `family_hint` plumbing** (cosmetic): parameter threaded through `spawn_sim_agent` but always `None`; either wire it or remove it.

## Overall re-review recommendation

The two Major weaknesses are resolved or substantially mitigated: steering is now behaviorally real (W1), inference exists in minimal form (sign tests), scoping is honest, budget fairness is exact, and the Critical score-provenance defect is fixed and verified in the ledger. Remaining gaps are the pooled-mean presentation (W3), the untested ablation delta (W2), and three Minor items (W6, W7, plus the new circularity caveat). **Recommendation: Minor Revision** — no new experiments required; per-task table, oracle wording/std precision, seed-confound note, and one sentence on steering-driven family_count would close it.
