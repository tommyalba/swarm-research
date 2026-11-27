# Re-Review Report (Round 2) — EIC seat

- **Manuscript**: SwarmResearch verification packet, revised to v2
- **Review Date**: 2026-11-27
- **Basis**: `RESULTS.md` (v2 rewrite), `PILOT.md` (post-review corrections), `swarmctl.py`, `eval/sim.py`, `eval/runs2-{modes,deceptive}/summary.json`, `pilot-repo/swarm/agents.jsonl`, `task_plan.md`, `reviews/editorial_decision.md`
- **Method**: every claim verified against code and committed data artifacts; nothing taken on faith.

---

## Part 1 — Verification of my original weaknesses

### W1 (Major): Packet positioned as project documentation, not a manuscript — **PARTIALLY ADDRESSED**
- Added: explicit v2 scope statement (RESULTS.md:7-15) naming the sim policy a "deterministic scheduling heuristic... NOT the paper's LLM-driven Shepherd Agent"; "Known limitations (peer-review-driven)" section (RESULTS.md:100-109); PILOT post-review corrections section.
- Still absent: no title page/abstract/article-type statement, no venue framing, no related work (see M11 below). The packet is now honest about what it is, but still does not say what kind of paper it is.

### W2 (Major): Negative result's attribution ambiguous — **ADDRESSED**
- Verdict 1 rescoped correctly (RESULTS.md:70-72): "NOT SUPPORTED for our heuristic... This says nothing about the paper's LLM Shepherd." The scope statement (lines 7-15) preempts the misreading the editorial decision flagged as DA-C1. The "best fixed" comparator is now disclosed as ex-post oracle (line 104-105). New data actually *softened* the negative result: adaptive is now at statistical parity on modes (p=1.0) and only borderline-loss on deceptive (p=0.0625), which is a more accurate picture than v1's blanket "loses in both groups."

### W3 (Major): No inferential treatment; ex-post comparator unjustified — **PARTIALLY ADDRESSED**
- Added and verified in code: two-sided exact binomial sign test (`sim.py:465-472`), reported for both comparisons in both task groups (RESULTS.md:48-50, 64-66). Arithmetic verified: 4W-5L→p=1.0, 0W-5L→p=0.0625 are correct. Full per-policy table now lets readers compare adaptive against each fixed policy individually. "Best fixed" is named an oracle-over-grid in limitations.
- Still missing (M5 acceptance criteria unmet): no confidence intervals on margins, no Wilcoxon/paired test (sign test discards margin magnitude), no per-task breakdowns — pooled n=9 still mixes three heterogeneous tasks; no multiplicity note across ~8 policies.

### W4 (Minor): Steering/robustness claims rested on mechanism observation — **PARTIALLY ADDRESSED**
- Real fix, verified in code: `agent_experiment` now accepts `context` (`sim.py:115`) and explorer fresh-mode choice excludes families named in orchestrator context (`sim.py:121-127`); `run_adaptive` passes `context_for_explored(...)` to explorers (`sim.py:349`); `spawn_sim_agent` forwards it (`sim.py:199`). Verdict 4 honestly rescoped ("NOW FUNCTIONAL IN SIM... Still untested: whether an LLM shepherd's semantic steering helps").
- Residual: the evidence offered ("family_count rose to 5.0") is ceiling-saturated — 5.0 is the maximum possible (len(MODES)=5) and near-universal across policies; there is no with/without-context ablation isolating the steering effect. "Improves outcomes" (plan claim 4) remains untested. Verdict text is now accurate about this, which is the minimum bar — met.

### W5 (Minor): Manual invalid exclusion; single anecdotal pilot — **PARTIALLY ADDRESSED**
- Added: `invalid_agents` list now emitted by `compute_metrics` (`swarmctl.py:533`); PILOT post-review section explicitly concedes "n=6 single task is anecdotal evidence... not a general capability claim" and attributes the hack to "a readable deterministic evaluator" (PILOT.md:42-44) — the editorial decision's mandatory framing.
- Still missing (M10): `--invalid-reason` remains operator-supplied at collect; no automated suspicious-score/corpus-overlap check; no all-agent vs. valid-only dual metric view; no invalid-attempt rate reported as a robustness outcome; no statement of whether invalid runs can parent/consume budget.

---

## Part 2 — Editorial roadmap verification

### Must-fix items

| Ref | Verdict | Evidence |
|---|---|---|
| M1 (positioning: title/abstract/article-type/scope) | **PARTIALLY ADDRESSED** | Scope statement done and promoted; "(v2, post-review)" header is a de facto title. No abstract, no article-type statement, no venue framing. |
| M2 (per-claim verdict scoping; verdict 1 restated; stand-in named) | **ADDRESSED** | Scope statement names heuristic stand-in explicitly; verdicts carry "for our heuristic" / "says nothing about the paper's LLM Shepherd" scoping; verdict 4 splits sim-verified vs. live-untested. |
| M3 (family metric operationalization; pilot contradiction; sim/live split) | **PARTIALLY ADDRESSED** | Sim side fixed well: family now derived from solution `mode` state, not agent-writable findings (`sim.py:205-206` passes `--family new_sol["mode"]` to collect). Live side unresolved: pilot labels remain agent/self-reported (disclosed, PILOT.md:40-41); no pre-registered taxonomy or normalized recount; the family_count=4 vs. "converged on the same family" tension is explained narratively ("arithmetic coding" as one attractor) but the table still reports raw self-reported labels. New wrinkle: re-collection mutated researcher-2's family label mid-ledger ("template-parsing" then "template-arithmetic-coding") — label instability visible in `agents.jsonl`. |
| M4 (sim steering real or rescoped) | **PARTIALLY ADDRESSED** | Path (a) executed: context is now consumed behaviorally and runs were re-executed (runs2-*). But the demonstration is weak — see W4: ceiling-saturated metric, no isolation ablation. Path partially satisfies "make it real"; the "or rescope" alternative would have been cleaner given the saturated metric. |
| M5 (inferential stats; per-task; oracle naming; vs-each-fixed) | **PARTIALLY ADDRESSED** | Sign tests + oracle naming + full policy table done. Missing: CIs, per-task breakdowns, pooling justification. |
| M6 (ablation claim discipline) | **PARTIALLY ADDRESSED** | "Trade-off confirmed" language is gone; verdict 5 now says deltas "flipped winners per task" and conclusions are "landscape-dependent." But no per-seed paired v1-vs-v2 table exists, and the phrasing "(v1 vs v2 exploration share)... in v1 runs" is now confusing because "v2" denotes both the revision and the old ablation arm. |
| M7 (mechanism attribution computed or disclaimed) | **ADDRESSED (substantially)** | `improvements_by_type` implemented (`swarmctl.py:507-513,532`), persisted in summary results, and spot-verified: deceptive fixedw1 shows optimizer-dominated improvements (e.g., s1: explorer 1 / optimizer 11), supporting verdict 3's "mostly optimizer-driven" claim with computed data rather than assertion. "Late" is still not separately operationalized (no per-depth timing split), but the core defect — un-computed attribution — is fixed. |
| M8 (score provenance — CRITICAL/B1) | **ADDRESSED** | Code verified: `--eval-cmd` now runs first and is authoritative (`swarmctl.py:424-435`); commit/findings scores are fallback only and `reported_score` is recorded for cross-check (line 458). Ledger verified: all six agents re-collected with `score_source="eval_cmd"`, `reported_score` identical to `score` — the honest-reporting claim checks out. PILOT documents the re-collection. Residuals (not blocking): evaluator stdout/exit-code/artifact-hash not recorded; `eval_cmd_failed` is dead code — on evaluator failure `score_source` is overwritten to "commit"/"findings" (lines 435-438), so a failed locked evaluator silently degrades to self-reported scores with no distinguishing flag. |
| M9 (evaluator boundary; ex-ante validity; validated mitigations rerun) | **NOT ADDRESSED** | No held-out corpus, no private seeds, no validation rerun. The anti-memorization clause exists in `worker_prompt` (`swarmctl.py:288`) but the executed-prompt problem is moot only because no rerun occurred. Honestly disclosed as unvalidated in both RESULTS (line 108-109) and PILOT (line 44) — disclosure, not the required fix. This was a must_fix requiring new data. |
| M10 (invalid-run accounting) | **PARTIALLY ADDRESSED** | `invalid_agents` surfaced in metrics; invalid rate implicitly visible (1/6). Missing: automated checks, dual all-agent/valid-only tables, invalid rate as reported robustness outcome, parent/budget policy for invalid runs. |
| M11 (related work) | **NOT ADDRESSED** | Grep confirms zero engagement: no MAP-Elites/novelty-search/QD lineage, no EvoX/CORAL/autoresearch/AlphaEvolve, no reward-hacking/specification-gaming citations. Still exactly one identifiable external reference. |

### Should-fix / consider items

| Ref | Verdict | Evidence |
|---|---|---|
| S1 (budget under-use in run_fixed) | **ADDRESSED** | Partial final wave implemented (`sim.py:259-276`); verified fixedw8 modes-easy now `agents_done=30/30` (was 24/30). |
| S2 (seed confound; 4-task scope; MDE) | **NOT ADDRESSED** | No mention in RESULTS limitations of shared landscape/agent RNG seed or minimum-detectable-effect. |
| S3 (temper pilot generalizations) | **PARTIALLY ADDRESSED** | "Anecdotal" conceded in RESULTS:97 and PILOT:42-43, but PILOT finding 2 still asserts "Shepherd context nudges are load-bearing, not optional" (PILOT.md:53) — the exact wording S3 targeted; the correct-convergence alternative is not noted. |
| S4 (cost telemetry; budget enforcement; LOC split) | **NOT ADDRESSED** | `compute_metrics` still emits no cost/runtime/token fields; spawn still does not decrement budget (budget is scheduler-side in sim); LOC still conflates solution+findings churn. |
| S5 (report hygiene) | **NOT ADDRESSED** | `task_plan.md` status still "in_progress" beside completed artifacts; `family_entropy` still computed but absent from RESULTS tables; "improvements" column still undefined; deceptive "fixedw5/fixed" merged row unexplained. |
| C1 (oracle wording/precision) | **NOT ADDRESSED** | RESULTS.md:56 still shows oracle `±0.000` (true std 0.0004, visible in summary.json) and line 22 still calls it "oracle (upper bound)" rather than "reference policy with landscape knowledge." |
| C2 (resume vs. fork-session wording) | **NOT ADDRESSED** | PILOT.md:6-7 still claims "resume for true parent-context inheritance." |
| C3 (deployment governance) | **NOT ADDRESSED** | No permission/secret/merge/rollback section added. |
| C4 (optional presentation) | **NOT ADDRESSED** | No per-task/per-seed breakdown figures added (optional). |

---

## Part 3 — New defects or regressions introduced by the revision

1. **`eval_cmd_failed` is dead code / silent degradation** (`swarmctl.py:428-438`): if the locked evaluator runs but yields no parseable score, `score_source` is set to `"eval_cmd_failed"` and then immediately overwritten to `"commit"`/`"findings"` by the fallback branch. An evaluator failure is now indistinguishable in the ledger from a successful self-reported collection. For a harness whose entire point is score provenance, this should be a recorded distinct state (or a hard failure).
2. **Duplicate lifecycle records in `pilot-repo/swarm/agents.jsonl`**: re-collection appended second `eval_cmd` records for all six agents, and two agents (researcher-2, researcher-5) were collected *twice* under eval_cmd with inconsistent intermediate family labels. `latest_by_id` masks this, but the append-only ledger now contains contradictory family attributions for the same agent — exactly the provenance ambiguity M3 was meant to reduce.
3. **Diversity metric ceiling saturation**: with state-derived families = the 5 `MODES`, `family_count=5.0` is the maximum and is reported for adaptive in both groups; fixed policies reach 4.2-4.9. The metric still discriminates slightly via `dominant_share`, but verdict 2's headline "family_count=5.0 (all modes)" is close to tautological and should be read together with dominant_share, which the text does — acceptable, but worth noting the ceiling.
4. **Version-term collision**: "v1"/"v2" now denote both the pre/post-review packet versions and the old exploration-share ablation arms (RESULTS.md:89-90, PILOT.md:33). Verdict 5's "(v1 vs v2 exploration share)... in v1 runs" is ambiguous on first read.
5. **Steering context parsing is brittle but functional**: `explored_modes_from_context` (`sim.py:108-112`) depends on the exact phrasing emitted by `context_for_explored` (`sim.py:290`) and on mode names being comma-separated tokens before the first period. It works for the current single producer, but any rewording silently disables the exclusion — worth a comment or a structured field.
6. **Positive check**: sign-test arithmetic verified correct; `improvements_by_type` data verified against raw ledgers (optimizer-dominated for fixedw1, matching verdict 3); budget-remainder fix verified in run dirs (30/30 agents); eval_cmd scores verified identical to self-reports across all six pilot agents.

---

## Part 4 — Summary verdicts

**Scorecard**: of 3 blocking issues — B1 (score provenance, Critical): ADDRESSED. B2 (evaluator boundary/mitigations): PARTIALLY (disclosed, not fixed; no rerun). B3 (positive-verdict overreach): MOSTLY ADDRESSED (verdicts rescoped and steering made functional, though M3 live-side and M7 "late" remain partial). Of 11 must-fix items: 3 ADDRESSED (M2, M7, M8), 6 PARTIALLY, 2 NOT ADDRESSED (M9, M11). Of 5 should-fix: 1 ADDRESSED, 1 PARTIAL, 3 NOT. All 4 consider items NOT ADDRESSED.

**Overall recommendation: Major Revision (round 2).**

The revision is genuinely substantive — the Critical defect is fixed and verified in both code and ledger, the verdict-scoping problem that both DA CRITICALs flagged is substantially repaired, steering is now behaviorally real in sim, and the negative result was re-analyzed into a more accurate parity/borderline-loss picture with real (if minimal) inferential statistics. This is meaningfully closer to acceptable.

It does not clear the bar the editorial decision set, for three reasons: (1) M9 — the evaluator-boundary fix and validation rerun that the decision made mandatory simply does not exist; the packet now *says* the mitigations are unvalidated, which is honest but is disclosure, not the required evidence; (2) M11 related work is entirely untouched, and M3's live-side family operationalization remains self-reported; (3) M5's inferential treatment stops at a sign test — no CIs, no per-task breakdowns — leaving the pooled heterogeneous-task comparison under-supported. The new `eval_cmd_failed` silent-fallback defect should also be fixed while the collect path is open.

None of the remaining items requires new-scale experimentation except the M9 rerun; everything else is re-analysis and writing. A second major-revision round is warranted, but this is the strongest version of the packet yet and the distance to acceptance is now short and well-specified.
