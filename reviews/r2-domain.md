# Re-Review Report (Round 2) — Domain Seat

## Manuscript Information
- **Title**: Adaptive multi-agent fan-out verification — instrumented implementation of SwarmResearch (arXiv:2607.02807), v2 post-review packet
- **Manuscript ID**: n/a (review packet: RESULTS.md v2 + PILOT.md + swarmctl.py + eval/sim.py)
- **Review Date**: 2026 (session date)
- **Review Round**: Round 2 re-review of revisions responding to Round 1 panel (editorial_decision.md)
- **Prior report**: `reviews/domain.md` (Peer Reviewer 2, Domain)

---

## Reviewer Information

### Reviewer Role *
Peer Reviewer 2 (Domain) — re-review seat.

### Reviewer Identity *
Senior researcher in multi-agent LLM systems and agent orchestration; familiar with population-search / branch-per-agent paradigms, shepherd-style scheduling, the adaptive fan-out lineage, and quality-diversity / evolutionary-search diversity metrics. Verified Round-1 items against the revised `RESULTS.md` (v2), `PILOT.md` post-review corrections, `swarmctl.py`, `eval/sim.py`, `findings.md`, and the source paper text at `/tmp/swarmresearch.txt`.

### Review Focus *
Whether each Round-1 Major/Minor weakness and each domain-relevant roadmap item (M2, M3, M4, M5, M7, M11, S2, S5, C2) is ADDRESSED / PARTIALLY / NOT ADDRESSED / OVERTAKEN; specifically whether the straw-man concern is now honestly scoped, whether family metrics are now state-derived, and whether the related-work/QD-lineage gap is closed.

---

## Overall Assessment *

### Recommendation *
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision** — narrowed scope; several Round-1 items genuinely fixed in code and prose, but the Major-severity related-work gap (M11) is untouched and two verdict-level items (family metric live-side, mechanism attribution) remain only partially repaired
- [ ] Reject

### Confidence Score *
4 — Core expertise: multi-agent orchestration, QD/evolutionary diversity metrics, agent-evaluation integrity. Re-audited `eval/sim.py` (full file), `swarmctl.py` collect/metrics paths (lines 410–536), `PILOT.md`, `RESULTS.md` v2, `findings.md`, and spot-checked fidelity claims against `/tmp/swarmresearch.txt`.

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment *
The v2 revision is real, not cosmetic. The straw-man concern is now honestly scoped: `RESULTS.md:7–15` states explicitly that "adaptive" is *our* deterministic scheduling heuristic, not the paper's LLM Shepherd, and that the experiments "do not reproduce, refute, or even simulate the paper's frontier-model results." I verified the cited paper numbers (13/15 tasks, 4/5 scaling wins, speculative-decoding case study) against the source text (lines 256–260, 513, 735, 777) — accurate. Sim steering is no longer inert: `agent_experiment` now accepts `context` and excludes named families from explorer fresh-mode choice (`sim.py:115, 122–126`), and `spawn_sim_agent` passes it through (`sim.py:199, 350`). Family labels in sim are now state-derived (`--family new_sol["mode"]`, `sim.py:206`). `improvements_by_type` exists (`swarmctl.py:507–513`), the exact sign test is implemented (`sim.py:465–472, 518, 554`), fixed-policy budget under-use is fixed via a partial final wave (`sim.py:259–276`), and `--eval-cmd` is now authoritative over commit/findings self-reports (`swarmctl.py:424–438`). However: the related-work/QD-lineage gap is completely unaddressed; the live-pilot family metric remains self-reported with the same narrative/table contradiction standing; mechanism attribution is computed by type but "late" remains unoperationalized; and per-task breakdowns, normalized entropy reporting, and MDE statements are still absent. Verdict language improved but verdict 2 still asserts "SUPPORTED" on metrics that are honest only in sim.

---

## Per-Item Disposition *

### Round-1 Weaknesses

**W1 (self-reported, granularity-dependent family metric; pilot narrative contradicts family_count) — PARTIALLY ADDRESSED.**
- Fixed in sim: family is now passed explicitly from solution state at collect (`sim.py:205–206`, `finish_sim_agent` `sim.py:362`), and `RESULTS.md:25–27` documents the v1 artifact. This is the correct fix for the sim side.
- Not fixed live-side: `PILOT.md:29–30` still reports "family_count 4, entropy 1.33, dominant_share 0.40" while `PILOT.md:17–19` still says the three wave-1 labels "independently converged on the same family ... family collapse despite diversity intent." The three "*-arithmetic-coding" labels are still counted as three families; no coarser-taxonomy sensitivity analysis was run; `RESULTS.md` verdict 2 still says "Diversity/anti-collapse — SUPPORTED, now with honest metrics" without splitting the verdict into sim (state-derived) and live (self-reported) statements as suggested. `RESULTS.md:106` discloses the provenance difference in limitations, which is honest but does not resolve the contradiction M3 requires.
- **Residual**: the SUPPORTED verdict remains clean only where family = ground-truth mode; the live pilot still demonstrates the opposite of what its aggregate numbers suggest.

**W2 (mechanism claim 3 asserted, not computed) — PARTIALLY ADDRESSED.**
- `improvements_by_type` is now computed: running-best improvements attributed to `explorer`/`optimizer`/`unknown` (`swarmctl.py:506–514`), surfaced in metrics (`swarmctl.py:532`) and reported for the pilot (`PILOT.md:39`: explorer 2 / optimizer 1).
- Not fixed: "late" is still unoperationalized — there is no improvements-by-wave or improvements-by-depth split (`depth_histogram` counts agents, not improvements). `RESULTS.md` verdict 3 hedges with "partially supported (fixedw1 improvements 7.8–8.8 are mostly optimizer-driven by construction)" — the "by construction" admission is honest, but the underlying circularity (optimizers run at greater depth/later waves by scheduler design; `finished_at` ordering is spawn order in synchronous waves) is unchanged. The verdict label "MECHANISM VERIFIED, attribution now measured" still overstates: type attribution exists, temporal attribution does not.

**W3 (single-source citation; QD/evolutionary lineage absent) — NOT ADDRESSED.**
- No related-work section, positioning paragraph, or additional citation was added to `RESULTS.md`, `PILOT.md`, `task_plan.md`, or `findings.md`. The only reference remains arXiv:2607.02807 (`findings.md:5`, `skills/swarmresearch/SKILL.md:85`). MAP-Elites, novelty search, AlphaEvolve, EvoX, CORAL, autoresearch — none appear anywhere in the packet. This is editorial roadmap item **M11**, classified `must_fix` / Major in `editorial_decision.md:134`. It remains fully open.

**W4 ("adaptive" is a fixed heuristic, not Shepherd-style judgment) — ADDRESSED.**
- `RESULTS.md:7–15` scope statement now explicitly names the stand-in: "'adaptive' here is *our* deterministic scheduling heuristic (`adaptive_width`, plateau/family rules in `eval/sim.py`), NOT the paper's LLM-driven Shepherd Agent" and "do not reproduce, refute, or even simulate the paper's frontier-model results." Verdict 1 is rescoped: "NOT SUPPORTED for our heuristic ... This says nothing about the paper's LLM Shepherd" (`RESULTS.md:70–72`). Verdict 4 likewise defers semantic steering to live runs (`RESULTS.md:84–87`). This is exactly the repair M2 required; the straw-man concern is now honestly scoped.

**W5 ("true parent-context inheritance" overstates resume vs. fork-session) — NOT ADDRESSED.**
- `PILOT.md:6` still reads "optimizer used `resume` for true parent-context inheritance," and `PILOT.md:59–62` still claims researcher-4 "inherited researcher-2's context ... exactly the paper's keep/revert loop." `findings.md:14` still notes `run_subagent` lacks "true forked conversation histories." Roadmap item C2 (consider/sentence) was not executed; the wording divergence from the paper's `--fork-session` semantics stands.

**W6 (pooled heterogeneous tasks; entropy unreported; no inferential stats) — PARTIALLY ADDRESSED.**
- Added: exact two-sided binomial sign test on all W/L comparisons (`sim.py:465–472`, applied at `sim.py:518, 554`); p-values now reported in `RESULTS.md:48–50, 64–66`; "best fixed" is now explicitly named an ex-post oracle comparator with the winner's-curse caveat (`RESULTS.md:104–105`); limitations note "n=9/n=5 per cell; sign test is the only inferential statistic" (`RESULTS.md:107`).
- Not added: per-task breakdowns — the modes table still pools modes-easy/hard/wide into one row per policy; `family_entropy` is computed (`swarmctl.py:525`) and printed by `status` (`swarmctl.py:548`) but still absent from every RESULTS table; no minimum-detectable-effect statement; no normalized entropy. Roadmap items M5 (partially — tests yes, per-task/paired structure no) and S5 (partially — entropy still unreported, "improvements" column still undefined in the table legend) remain open.

### Roadmap Items (domain-relevant)

| Ref | Item | Disposition | Evidence |
|---|---|---|---|
| M2 | Rescope verdicts per claim; name heuristic stand-in | **ADDRESSED** | RESULTS.md:7–15 scope statement; verdicts 1, 4, 5 carry explicit scope language; limitations :102 |
| M3 | Operationalize family metric; split sim/live verdicts; resolve pilot contradiction | **PARTIALLY** | Sim side fixed (sim.py:206 state-derived labels); live side unchanged — PILOT.md:29–30 vs :17–19 contradiction stands; no taxonomy rubric or normalized-count reporting |
| M4 | Make sim steering real or rescope claims 3–4 | **ADDRESSED (option a, narrow)** | `agent_experiment` consumes `context` (sim.py:115, 122–126); explorer fresh-mode excludes context-named families; context passed at spawn (sim.py:350). Caveat: exclusion applies only to explorer fresh-mode rolls — optimizer mode-switch (sim.py:134–135) ignores context — and "semantic" steering remains untested, which verdict 4 now states |
| M5 | Inferential treatment; per-task breakdowns; best-fixed oracle naming | **PARTIALLY** | Sign test added and reported; best-fixed named oracle-with-caveat (RESULTS.md:104). Missing: paired per-seed tests, per-task tables, MDE statement |
| M7 | Compute or disclaim mechanism attribution | **PARTIALLY** | `improvements_by_type` computed (swarmctl.py:507–514) and reported (PILOT.md:39); "late" still unoperationalized; sim-side claim hedged "by construction" but verdict still says "MECHANISM VERIFIED" |
| M11 | Related work / QD-lineage positioning | **NOT ADDRESSED** | Zero new citations or positioning text anywhere in the packet |
| S2 | Seed-confound disclosure + MDE | **NOT ADDRESSED** | No limitations text on shared landscape/agent RNG seed or task-count scope beyond the n=9/n=5 note |
| S5 | Report hygiene (entropy in tables, "improvements" definition, task_plan status) | **PARTIALLY** | `task_plan.md` phase status still reads "in_progress"; entropy still unreported; "improvements" column still undefined |
| C2 | Reword "true parent-context inheritance" | **NOT ADDRESSED** | PILOT.md:6 unchanged |

---

## Fidelity Check: Does v2 Scoping Accurately Describe Tested vs. Paper? *

**Yes — verified against `/tmp/swarmresearch.txt`.**

- The paper's core object is an LLM Shepherd Agent ("typical Claude Opus 4.6 Shepherd Agent behavior involves launching waves of ∼4-8 Search Agents," line 759) making contextual, non-prescriptive steering decisions. Our sim's `adaptive_width` (`sim.py:279–283`) is a deterministic arithmetic rule — the v2 statement "our deterministic scheduling heuristic ... NOT the paper's LLM-driven Shepherd Agent" is accurate.
- Paper numbers cited in the scope disclaimer check out: "exceeds the evolutionary baseline EvoX on 13/15 tasks" (line 513), "optimal fixed scaling ... on 4/5 tasks" (lines 259, 735), speculative-decoding case study (line 777). No fidelity distortion.
- Mechanism mapping remains faithful at the plumbing layer: parent selection via git branches (paper §"Parent Selection", lines 329–332 vs. `create_branch`/`spawn` paths), explorer fresh-context vs. optimizer parent-context fork (paper lines 346–350 vs. `agent_type` handling), non-prescriptive context summaries (paper lines 350–357 vs. `context_for_explored`, sim.py:286–290). The one remaining semantic gap — resume vs. `--fork-session` — is now the only uncorrected fidelity item (W5).
- Honest residual: the v2 sim steering fix means the context mechanism is now *behaviorally* exercised (family-exclusion), but in a deterministic, non-semantic form. Verdict 4's "NOW FUNCTIONAL IN SIM ... Still untested: whether an LLM shepherd's *semantic* steering helps" is the correct calibration — this is the one place where the revision could still be over-read, and it is adequately hedged.

---

## Remaining Gaps Requiring Author Action *

1. **M11 (Major, must_fix, untouched)**: Add a related-work/positioning paragraph mapping family_count/dominant_share/entropy onto the QD/evolutionary lineage (MAP-Elites, novelty search) and the paper's own baselines (EvoX, CORAL, autoresearch, AlphaEvolve). Without it the diversity-metric claims remain unanchored to established operationalizations.
2. **M3 residual (Major)**: Resolve the PILOT.md narrative/table contradiction — either re-label the three "*-arithmetic-coding" families under a declared coarser taxonomy and report normalized counts, or explicitly annotate family_count=4 as self-reported-label count with the collapse narrative as the interpretive claim. Split verdict 2 into "SUPPORTED in sim (state-derived families)" vs. "inconclusive live (self-reported, granularity-dependent)".
3. **M7 residual**: Either add improvements-by-wave/depth attribution or soften verdict 3's "MECHANISM VERIFIED" to reflect that only type-level (not temporal) attribution is computed.
4. **M5/S5 residuals**: Per-task breakdowns, normalized entropy in tables, MDE statement, "improvements" column definition, stale task_plan status.
5. **C2 (minor)**: Reword "true parent-context inheritance" in PILOT.md:6.

---

*End of Domain Re-Review Report (Peer Reviewer 2, Round 2)*
