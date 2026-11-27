# Editorial Decision Package — Round 2 (Re-Review)

## Calibration Resolution

`calibration_status: NOT_CALIBRATED`

Narrative peer-review mode; no sprint-contract machine layer. Panel: EIC (Journal-Fit), R1 Methodology, R2 Domain, R3 Perspective, DA (fixed adversarial seat, findings only). No typed provenance artifact; no binary independence claim. All seats re-verified claims against code and committed artifacts rather than trusting revision prose.

**Post-review verification note (editor audit):** the five r2 seat reports were produced against a snapshot slightly older than the current tree. The editor re-verified the following patches directly and credits them below:

- `swarmctl.py` `cmd_collect` (L427-443): an explicitly supplied `--eval-cmd` that fails to yield a score now leaves `score_source="eval_cmd_failed"` and `score=None`; the commit/findings fallback is skipped (`if score is None and score_source != "eval_cmd_failed"`). The r2-flagged silent-degradation defect (Perspective gap #1, EIC new-defect #1) is **fixed**.
- `swarmctl.py` `cmd_spawn` (L309-311): spawn now refuses when `len(agents) >= budget` unless `--force`. Budget is enforced, not nominal (S4 partial, DA M3 residual partially closed).
- `RESULTS.md` (L49-53, L68-70): "statistical parity" replaced by "no significant difference detected ... absence of evidence for a difference, not evidence of parity"; p=0.0625 now annotated as "the minimum attainable two-sided p at n=5, so this design cannot reach conventional significance." DA r2 C1 and C2 wording defects **fixed**.
- `RESULTS.md` (L105-115): related-work/lineage paragraph added (MAP-Elites/QD lineage, FunSearch/AlphaEvolve, EvoX, CORAL, autoresearch). M11 substantially addressed.
- `PILOT.md` (L51-54, L60-63): findings 2 and 4 softened — "orchestrator context nudges changed the outcome; whether that generalizes is untested (n=1 task)"; "the keep/revert refinement loop described in the source skills" replaces the "exactly the paper's" phrasing. DA r2 M1 partially closed. `PILOT.md:6` "true parent-context inheritance" remains (C2/S-item).

---

## Part 1: Editorial Decision Letter

Dear Author(s),

Thank you for the revised verification packet (v2). The panel re-reviewed against code and data, not prose. Your revision was substantive: the Round-1 Critical (score provenance) is fixed and ledger-verified, verdict scoping is honest, sim steering is now behaviorally real, statistics exist in minimal correct form, and the negative result was re-analyzed into a more accurate picture.

### Decision: Minor Revision

### Reviewer Summary (Round 2)

| Reviewer | Role | R1 Rec | R2 Rec | Confidence |
|----------|------|--------|--------|------------|
| Journal-Fit Reviewer | Senior empirical SE / editorial | Major | Major Revision r2 | 4 |
| Reviewer 1 | Methodology | Major | Minor Revision | 4 |
| Reviewer 2 | Domain | Major | Major Revision (narrowed) | 4 |
| Reviewer 3 | Perspective | Major | Improved; not decision-grade (patches since applied) | 4-5 |
| Devil's Advocate | Fixed adversarial | findings | 3 CRITICAL, 4 MAJOR, 4 MINOR | per-finding |

### Consensus Analysis

**Agreement across all four scoring seats (verified independently):**

1. **B1 / M8 score provenance — ADDRESSED.** `--eval-cmd` is authoritative; all six pilot agents re-collected with `score_source="eval_cmd"`, `reported_score` preserved and identical; post-review the failure path no longer silently degrades to self-report. Verified by EIC, R1 (full recomputation), R2, R3.
2. **M2 verdict scoping — ADDRESSED.** Scope statement (RESULTS.md:7-15) names the deterministic-heuristic stand-in; verdicts carry "for our heuristic" / "says nothing about the paper's LLM Shepherd." DA C1's core harm (packet impersonating a paper verification) is remediated at the results layer.
3. **M4 sim steering — ADDRESSED (mechanism level).** `agent_experiment` consumes context; explorer fresh-mode excludes context-named families; context forwarded at spawn. R1 verified the parser directly; R2 confirmed code path.
4. **M5 inferential core — PARTIALLY, direction correct.** Exact two-sided sign test implemented (`sim.py:465-472`) and reported; arithmetic independently recomputed and exact by R1. "Best fixed" named ex-post oracle with winner's-curse caveat. Missing: CIs, per-task breakdowns, MDE, multiplicity note.
5. **M7 mechanism attribution — SUBSTANTIALLY ADDRESSED.** `improvements_by_type` computed (`swarmctl.py:511-518,537`) and reported; "late" remains unoperationalized (no depth/wave split of improvements).
6. **S1 budget under-use — ADDRESSED.** Partial final wave (`sim.py:259-276`); R1 verified `agents_done == budget` across all 112 fixed-policy records; plus post-review spawn-time budget enforcement.
7. **Post-review statistical-wording corrections** — verified by editor (see header): parity/equivalence and p-floor misdescriptions removed.

**Disagreements (r2):**

- **Overall severity of residual gaps.** R1: Minor ("no new experiments required"). EIC: Major, resting on M9 (no held-out rerun), M3 live-side, M5 completeness, and pre-patch M11. R2: Major narrowed — its own remaining list (related work, M3 live-side, M7 "late", M5/S5 residuals, C2) is entirely Minor-severity work; its Major rating predated the related-work paragraph now present. R3: "improved, not decision-grade," with its top residual (eval-failure fallback) since patched. **Editor's resolution:** the two Major ratings collapse once post-review patches and the narrowed domain list are accounted for; the surviving disagreement is whether M9 (evaluator-boundary validation rerun) remains a blocking must_fix — arbitrated below.
- **DA r2 C3 (family-metric circularity) vs. authors' verdict 2 "SUPPORTED".** DA argues family_count=5.0 is now doubly mechanically guaranteed (`need_explorers` until `len(fams) < len(MODES)` within 60% budget share, `sim.py:323`, plus context-exclusion `sim.py:122-126`), so "SUPPORTED" measures rule compliance. RESULTS.md:52-53 acknowledges the ceiling but verdict 2 still asserts SUPPORTED without the sim/live split or a compliance-vs-emergence caveat. **Resolution:** VALIDATED as a wording defect — the fix is a verdict-scope sentence, not new data (see OI-2).
- **Whether the pilot collapse narrative is failure or correct convergence.** Carried over from R1 Disagreement 3 as unresolved-dissent; PILOT findings are now softened but the correct-convergence alternative is still not explicitly engaged. Preserved as author-choice framing with the eval-design attribution now mandatory — satisfied.

### Devil's Advocate CRITICAL adjudications (Round 2)

- **DA-C1 (parity/equivalence wording) — FIXED post-review.** RESULTS.md now states absence-of-evidence, not parity; the equivalence caveat is explicit.
- **DA-C2 (p=0.0625 min-attainable misdescribed as "borderline-significant") — FIXED post-review.** Now labeled the design floor with "directional loss" framing.
- **DA-C3 (diversity verdict tautological under scheduler rules) — VALIDATED, open.** Mechanism confirmed by editor: `need_explorers` and context-exclusion both push family_count toward the 5-mode ceiling; `family_count=5.0` is saturated. R1 Methodology independently flagged the same circularity (r2 W1 residual c). Not fatal — the packet's own limitation notes the cap — but verdict 2 must carry the caveat before acceptance.
- **DA-M1 (PILOT scope tags) — MOSTLY FIXED post-review** (findings 2/4 softened; `PILOT.md:6` resume-vs-fork wording still open, minor).
- **DA-M3/M4/M5, m1-m4 — carried into open items below.**

### Decision Rationale

All three Round-1 blocking issues are resolved or reduced to bounded residue. **B1 (Critical, score provenance) is closed**: evaluator-first collection verified in code and in all six ledger records, and the failure path now hard-fails rather than silently self-reporting. **B2 (evaluator boundary / invalid exclusion)** is partially closed: the provenance defect is gone, mitigations are honestly labeled "asserted, not yet validated," and budget is now enforced at spawn; what remains is the threat-model statement and the validation question, arbitrated below. **B3 (verdict overreach)** is mostly closed: per-claim scoping, real steering, state-derived sim families, computed type attribution, and corrected statistical wording.

The Round-1 Major Revision was premised on a Critical measurement defect, an unscoped verdict layer, and absent inference. Two of three are repaired in code and verified by four independent seats; the third is repaired in wording. What survives is a short, well-specified list: one wording-level circularity caveat (DA-C3), one live-side labeling disclosure (M3 residual), inferential completeness items that are re-analysis of existing data (per-task table, CIs or paired test, MDE note, entropy column), front-matter polish (title/abstract), and the M9 question.

**Arbitration on M9 (the pivotal call):** the R1 roadmap required a held-out-eval validation rerun. The authors instead disclosed mitigations as unvalidated — which the packet now states plainly in both RESULTS and PILOT. For an *internal technical report* whose live-pilot quantitative claims are already downgraded to "anecdotal pipeline evidence only," a full new-data rerun is disproportionate **provided** the packet (a) states the threat model explicitly — readable deterministic evaluator + in-process `solution.py` execution + self-report fallback semantics — and (b) labels every mitigation as an untested hypothesis. Both are nearly present; the threat-model/validity-criterion sentence is the missing piece. If the authors instead wish to claim the mitigations *work*, or to keep any quantitative live-pilot claim, the rerun becomes mandatory — that is the author's choice, stated as a bounded consequence, not an editor-imposed experiment. This arbitration follows the unresolved-dissent principle: the panel split on severity, the evidence (disclosure + anecdote scoping + Critical fix) supports the lower obligation for this document type, and the heavier obligation remains available if claims are strengthened.

Minor Revision is chosen over Major because no remaining item requires new-scale experimentation under the scoped-claims reading, and every residual is sentence/table/code-comment scale except the optional M9 rerun. Accept is unavailable because DA-C3 is a VALIDATED open caveat on the packet's one positive scientific verdict, and several R1 must_fix items remain partially discharged. Reject is unwarranted — the harness, audit trail, and honest negative result are genuine contributions.

---

## Part 2: Revision Roadmap (Round 2 → 3)

> Source-traceability order preserved from the Round-1 roadmap; items are transport references, not a work order. Author triage (`will_address` / `wont_address` / `not_on_point`) happens in the author-adjudication checkpoint.

### Must Fix

| Ref | Item | R1 origin | R2 status | Residual work |
|-----|------|-----------|-----------|---------------|
| OI-1 | **Threat model + mitigation status statement.** Add a short section (RESULTS or PILOT) stating ex ante what counts as a valid solution, what the evaluator may see, the memorization threat (`gen_corpus(seed=1337)` readable, `solution.py` executes inside `score.py`'s trust boundary, eval-fail now hard-fails), and that all anti-hack mitigations are unvalidated hypotheses pending a held-out-eval rerun — which is required only if quantitative live claims or mitigation-effectiveness claims are retained. | M9 (arbitrated) | NOT ADDRESSED → rescoped | One section; no new data under the scoped-claims reading |
| OI-2 | **Verdict 2 circularity caveat + sim/live split.** Restate diversity verdict: family_count is capped at len(MODES)=5 and is mechanically driven by `need_explorers` + context-exclusion, so it measures scheduler-rule compliance; `dominant_family_share` is the informative statistic; split "SUPPORTED in sim (state-derived modes)" vs "inconclusive live (self-reported, granularity-dependent)." Resolve or explicitly annotate the PILOT family_count=4 vs. collapse-narrative tension (three "*-arithmetic-coding" labels). | M3 + DA-C3 | PARTIALLY | Verdict text + one labeling-rule sentence |
| OI-3 | **Inferential completeness (re-analysis only).** Add per-task means for the modes group (data already in summary.json), a CI or paired test on the W/L margins and ablation deltas (or state why sign-test-only is accepted), a one-line minimum-detectable-effect note, normalized `family_entropy` column, and "improvements" column definition. | M5, M6, S2, S5 | PARTIALLY | Tables/analysis from existing artifacts |
| OI-4 | **Front matter.** Add packet title and one-paragraph abstract stating simulated-vs-live scope and the honest negative result; fix stale `task_plan.md` status; resolve the v1/v2 version-term collision (packet revision vs. ablation arm — rename ablation arms e.g. "explore-share A/B"). | M1, M6, S5 | PARTIALLY | Prose edits |

### Should Fix / Consider

| Ref | Item | R1 origin | R2 status |
|-----|------|-----------|-----------|
| S-a | Seed-confound + 4-task/1-deceptive disclosure in limitations (shared landscape/agent RNG seed; pooled n mixes heterogeneous tasks) | S2 | NOT ADDRESSED |
| S-b | Temper remaining pilot generalization: engage the correct-convergence alternative explicitly in PILOT findings 2/5 | S3 | PARTIALLY |
| S-c | Cost telemetry: per-agent runtime/tokens/cost fields; separate code LOC from findings churn; single-agent or fixed-width cost-normalized comparison | S4 | PARTIALLY (budget now enforced at spawn; telemetry absent) |
| S-d | Oracle wording: "reference policy with landscape knowledge" not "upper bound" (RESULTS.md:21 still says upper bound); report deceptive std to nonzero precision (1.1293±0.000 vs true 0.0004) | C1 | NOT ADDRESSED |
| S-e | "True parent-context inheritance" → "session-resume approximation (no fork)" in PILOT.md:6; note divergence from `--fork-session` | C2 | NOT ADDRESSED (findings text softened post-review) |
| S-f | Invalid-run accounting: dual all-agent vs valid-only metric views; invalid-attempt rate as reported outcome; automated suspicious-score/corpus-overlap check or justification; invalid-run parent/budget policy | M10 | PARTIALLY (`invalid_agents` emitted; rest open) |
| S-g | Governance section: least-privilege worktrees, secret exclusion, evaluator isolation, human merge approval, invalid-run audit | C3 | NOT ADDRESSED |
| S-h | Mechanism "late": add improvements-by-wave/depth split or downgrade verdict 3 wording from "MECHANISM VERIFIED" | M7 residual | PARTIALLY |
| S-i | Optional: deduplicate/annotate `agents.jsonl` re-collection records (researcher-2/5 carry two eval_cmd lifecycle records with inconsistent intermediate family labels — label instability visible in ledger); `explored_modes_from_context` fails open on format drift — add warning; dead `family_hint` parameter; `eval_cmd` `shell=True` documentation; sim-vs-live score-provenance inconsistency note | r2 new defects | OPEN (minor) |

### What is explicitly NOT required for acceptance

- A live LLM-Shepherd arm, fixed-policy live control, or parameter sweep of the heuristic constants (DA-M5 / ignored-alternative 5). The packet's scoped contribution — an instrumented harness plus boundary conditions for its own heuristic — is defensible without them; they cap the contribution at instrumentation, which the scope statement now states.
- A held-out-eval validation rerun **if** OI-1's scoped-claims reading is adopted (see arbitration above).
- Venue-grade manuscript restructuring (formal abstract venue fit, etc.) beyond OI-4's minimal front matter — this is an internal technical report.

---

## Closing

The revision did what a major revision should: it converted a Critical measurement defect into verified provenance, replaced overclaiming verdicts with scoped ones, made the sim honest about what it tests, and re-ran the analysis with real (if minimal) statistics. The remaining work is one threat-model paragraph, one circularity caveat, table-level inferential completeness, and front-matter polish — plus optionally the validation rerun if stronger live claims are wanted. We invite a revised packet addressing OI-1 through OI-4 (and the should-fix items at the authors' discretion); given the bounded scope, re-review should be confirmatory rather than substantive.

*End of Editorial Decision Package — Round 2*
