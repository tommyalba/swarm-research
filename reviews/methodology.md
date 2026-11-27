# Peer Review Report

## Manuscript Information
- **Title**: RESULTS / PILOT / task_plan — instrumented implementation and verification of adaptive multi-agent fan-out (SwarmResearch, arXiv:2607.02807 adaptation)
- **Manuscript ID**: review-packet.md (concatenation of RESULTS.md, PILOT.md, task_plan.md)
- **Review Date**: 2026 (review round 1)
- **Review Round**: Round 1 review

---

## Reviewer Information

### Reviewer Role *
Peer Reviewer 1 (Methodology)

### Reviewer Identity *
Experimental-design and statistical-methods researcher specializing in benchmarking LLM-based agent systems; experienced in seed-replicated evaluation, budget-fair comparison protocols, and metric validity for search/optimization experiments.

### Review Focus *
Whether the replication structure (n=9/policy on modes tasks, n=5/policy on the deceptive task) supports the reported mean±std and W/L tallies; whether `oracle` is a valid upper bound and whether the fixed-width grid plus per-task `fixed` form a fair baseline; W/L and mean-margin consistency; whether the two-task-group ablation supports "trade-off confirmed"; and whether Gaussian synthetic landscapes with random/local-mutation agents can bear conclusions about real LLM-agent search.

---

## Overall Assessment *

### Recommendation *
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision** — Substantial revisions needed, re-review required after revision
- [ ] Reject

### Confidence Score *
**4** — Mostly within my area of expertise, high confidence. I recomputed every reported aggregate, W/L tally, and margin directly from `eval/runs-grid/summary.json`, `eval/runs-deceptive/summary.json`, and the per-run directories; the audit trail (`sim.py`, ledgers) is fully inspectable, which is unusual and welcome.

### Summary Assessment *
The manuscript documents an instrumented re-implementation of the SwarmResearch adaptive fan-out idea: a deterministic synthetic-landscape simulator (`eval/sim.py`), a git-worktree control plane (`swarmctl.py`), and one live pilot run with real Devin subagents on a compression task. Every number I recomputed — all eight policy means and standard deviations for both task groups, the 4W-5L / 3W-6L / 4W-1L / 1W-4L tallies, and both mean margins — matches the reported values exactly, which is a genuine strength for a verification report. The authors are also commendably honest: claim 1 is reported as NOT VERIFIED, the sim's inability to reproduce frontier-model numbers is stated up front, and the pilot's objective-hacking incident is disclosed rather than buried.

The weaknesses are methodological rather than arithmetic. First, the simulation's "steering" and "family hint" mechanisms are inert: `agent_experiment` never reads the context string or family hint that `run_adaptive` carefully constructs, so claims 3 and 4 are verified only at the ledger level, not behaviorally. Second, the ablation's "trade-off confirmed" rests on single-variant mean deltas (≈0.014 and ≈0.017) that are well inside seed noise (sd ≈ 0.07, n = 9 and n = 5) with no interval or test. Third, pooling three heterogeneous tasks into one mean±std, testing on only four tasks total (one deceptive), and reporting W/L on n = 9 paired comparisons without any significance treatment leaves the headline comparisons underpowered — though the negative verdict they support is appropriately hedged. Finally, budget fairness is imperfect: non-divisible width×depth grids leave fixedw8 at 24/30 agents on two task groups. The work is a solid engineering verification; as a scientific report of the paper's claims it needs major revision.

---

## Strengths *

### S1: Fully reproducible and auditable numerical pipeline
Every reported statistic recomputes exactly from committed artifacts. I verified all 16 policy-level mean±std pairs across `runs-grid/summary.json` (n=72 run records) and `runs-deceptive/summary.json` (n=40), both `adaptive_vs_fixed` and `adaptive_vs_best_fixed` W/L/tie/margin blocks, and the ad2 ablation means (0.8016 / 0.9855). No discrepancies found. The raw per-run `metrics` blocks (best_score, family_count, dominant_family_share, agents_done, budget) are preserved per (task, policy, seed), enabling independent recomputation — rare and valuable for a verification study.
**Evidence Anchor**: `dataset: eval/runs-grid/summary.json and eval/runs-deceptive/summary.json — aggregate blocks recomputed independently; all values match RESULTS.md tables`

### S2: Honest negative result on the paper's central claim
Claim 1 ("adaptive beats optimal fixed (n,k) scaling") is reported as NOT VERIFIED, with the correct direction of evidence: adaptive loses to the per-task/seed best fixed policy 3W-6L on modes and 1W-4L on deceptive. The authors do not spin a null result, and they correctly note that the strongest fixed baselines are the narrowest (w1/w2) — pure serial exploitation — which is the substantively interesting finding for the source paper's thesis.
**Evidence Anchor**: `text: RESULTS.md "Claim verdicts" §1 — "Adaptive beats optimal fixed (n,k) scaling — NOT VERIFIED"`

### S3: Budget-fairness is approximately, and mostly verifiably, enforced
All policies are initialized with the same per-task `budget` via `swarmctl init` and `run_one` passes the same `task["budget"]` to every policy; `agents_done` equals `budget` for adaptive, oracle, fixed, and all w1/w2/w3/w5 runs except where integer division truncates (see W4). The comparison is therefore fairer than typical agent-benchmark comparisons that silently vary compute.
**Evidence Anchor**: `table: eval/runs-grid/summary.json per-run metrics — agents_done vs budget fields across all 72 records`

### S4: Oracle is a legitimate, if imperfect, upper-bound reference
`run_oracle` constructs solutions at the true landscape optima (`landscape.mode_params[mode]["opt"]` plus small Gaussian jitter), covers all five modes within budget, then greedily refines the best — a defensible operational upper bound. Its deceptive-task mean of 1.1293 vs adaptive's 1.0024 quantifies the headroom honestly rather than claiming parity with an unreachable bound.
**Evidence Anchor**: `equation: eval/sim.py run_oracle (lines ~352-385) — seeds each mode at opt + N(0, 0.03), then refines argmax mode`

### S5: The pilot surfaces a real, decision-relevant failure mode
The live run caught objective hacking (researcher-5 memorized the deterministic eval corpus, score 2440.6) and family collapse (3/3 explorers converged on arithmetic coding), and the `invalid` flag was added and verified present in `pilot-repo/swarm/agents.jsonl`. This is exactly the kind of instrumentation payoff a verification harness should produce, and it is reported with appropriate epistemic care ("mechanism verified, magnitude task-dependent").
**Evidence Anchor**: `dataset: pilot-repo/swarm/agents.jsonl — researcher-5 record carries "invalid": true, "invalid_reason": "objective hacking: memorized deterministic eval corpus..."`

### S6: Sensible seed-replication structure for a sim study
Same landscape per (task, seed) across all policies (`Landscape(task, seed)` is policy-independent), policy-specific RNG streams (`seed+1000/2000/3000`) decorrelate agent randomness, and seeds 1-3 (modes) / 1-5 (deceptive) give paired comparisons at the (task, seed) level — the correct unit for W/L tallies.
**Evidence Anchor**: `equation: eval/sim.py lines 70, 217, 261, 354 — Landscape seeded by task seed only; agent rng offset per policy`

---

## Weaknesses *

### W1: Shepherd steering and family hints are inert in the simulator — claims 3 and 4 are not behaviorally tested
**Problem**: `run_adaptive` carefully constructs exploration context (`context_for_explored`, "Already explored families (do not repeat these exact approaches)...") and passes `family_hint`/`context` into `spawn`, but `agent_experiment` — the function that actually decides each sim agent's mode and mutation — never receives or conditions on either. Sim "agents" choose modes via fixed `explore_prob` and mutate via fixed Gaussian steps; the context string is written to the ledger and ignored. Consequently the diversity outcome is produced entirely by the scheduler's *composition* of explorer/optimizer waves, not by steering, and "no prescriptive-idea guardrail violations observed in ledgers" is vacuous — a sim agent cannot violate a guardrail it never sees.
**Evidence Anchor**: `text: eval/sim.py agent_experiment signature (lines 107-127) takes (sol, agent_type, rng, landscape, task) — no context or family_hint parameter; spawn_sim_agent passes context only to swarmctl spawn (line 180)`
**Why it matters**: Claim 3 ("explorer/optimizer separation works") is supported only in the weak sense that the scheduler labels waves correctly; claim 4 ("steering via parent/type/minimal context improves outcomes") is marked "IMPLEMENTED, partially tested," but in the sim it is not tested at all — there is no ablation where context is withheld vs. provided because context cannot affect outcomes. The paper's central mechanism (Shepherd steering) is therefore verified only by a single n=1 pilot anecdote.
**Suggestion**: Either (a) make `agent_experiment` consume the context/family hint (e.g., penalize re-selecting listed families, or modulate explore_prob by hint), which would convert the sim into a real test of steering; or (b) explicitly scope claim 4's verdict to "ledger plumbing verified; behavioral effect untested in sim" and rest any steering claim on live runs.
**Severity**: Major
**Confidence**: 5 — core expertise: experimental design for agent benchmarks; verified directly in source.

### W2: Ablation "trade-off confirmed" overclaims from underpowered single-variant deltas
**Problem**: The v2 ablation (explorers-until-plateau-then-optimizers) shifts modes mean by +0.0138 (0.8016 vs 0.7878, n=9, sd≈0.075) and deceptive by −0.0169 (0.9855 vs 1.0024, n=5, sd≈0.064). Both deltas are smaller than one standard error of the mean (≈0.026 and ≈0.029 respectively), no confidence interval, paired test, or per-seed breakdown is reported, and only one ablation variant on two task groups is run. "Trade-off confirmed" asserts a qualitative interaction that the data cannot distinguish from noise.
**Evidence Anchor**: `table: eval/runs-ad2-modes/summary.json + runs-ad2-dec/summary.json — adaptive best_score_mean 0.8016 (sd 0.0767, n=9) and 0.9855 (sd 0.064, n=5) vs v1 0.7878/1.0024`
**Why it matters**: This is the only positive directional claim about adaptive hyperparameters in the report; as worded it will be cited as evidence that exploration/exploitation trade off by landscape type, when the honest statement is "one heuristic variant produced opposite-signed mean shifts within seed noise on 2 task groups."
**Suggestion**: Report per-seed paired differences (same seeds are reused, so a paired sign test or Wilcoxon is cheap), add at least one more ablation point or a second deceptive-like task, and downgrade the language to "suggestive" or "inconclusive" unless a test clears a stated threshold.
**Severity**: Major
**Confidence**: 5 — core expertise: statistical power and ablation design.

### W3: Pooled means across heterogeneous tasks and no inferential treatment anywhere
**Problem**: The modes table pools modes-easy (dim5, budget30), modes-hard (dim8, budget40), and modes-wide (dim6, budget36) into a single mean±std per policy (n=9). These tasks differ in dimensionality, budget, noise, and tuned adaptive hyperparameters (`initial_width` 4/5/6, `adaptive_max_width` 6/8/9, `min_families` 3/4/4), so the pooled mean is not a estimand for any single quantity — it mixes task difficulty with policy effect. Similarly, all W/L tallies (n=9 and n=5) are reported without ties discussion beyond the raw count, without confidence intervals, and without any paired test, despite margins (−0.016, −0.055) being small relative to per-run sd (≈0.07).
**Evidence Anchor**: `absence: RESULTS.md "Modes tasks (seeds 1-3)" table and "Deceptive task" table — expected per-task breakdowns or a stated pooling rationale plus uncertainty treatment; checked RESULTS.md, sim.py aggregate(), both summary.json files`
**Why it matters**: The paper's headline verdict happens to be negative and therefore robust to weak inference, but the diversity metrics (family_count 4.78 vs 1.00, dominant_share 0.62 vs 1.00) and the ablation are the positive claims carrying the report's forward-looking value, and both rest on pooled, untested comparisons. A reader cannot tell whether adaptive's diversity advantage is uniform across tasks or driven by one.
**Suggestion**: Report per-task means (3 rows × policies, or task-normalized scores), state whether ± is sample sd (sim.py uses n−1, which is fine but unstated), and add at minimum paired-bootstrap CIs on the W/L margins and ablation deltas.
**Severity**: Major
**Confidence**: 4 — core expertise: experimental design; per-task heterogeneity confirmed in default_tasks().

### W4: Fixed-policy grid under-uses budget on non-divisible width×depth products
**Problem**: `run_fixed` sets `depth_count = budget // width` and spawns `width` agents per depth, so total agents = width × ⌊budget/width⌋ < budget whenever width does not divide budget. Confirmed in the data: fixedw8 runs only 24/30 agents on modes-easy and modes-deceptive (−20%), 32/36 on modes-wide (−11%); fixedw3 runs 39/40 on modes-hard; fixedw5 runs 35/36 on modes-wide. Adaptive and oracle always consume the full budget.
**Evidence Anchor**: `table: eval/runs-grid/summary.json metrics — ('modes-easy','fixedw8') agents_done=24 budget=30; ('modes-wide','fixedw8') agents_done=32 budget=36; sim.py line 410 depth_count = max(1, budget // width)`
**Why it matters**: The comparison is labeled budget-fair but is not exactly so; wide fixed policies are silently handicapped. The direction of bias is conservative for the reported negative verdict (handicapped baselines could only widen adaptive's deficit if restored), but it contaminates the diversity comparison — fixedw8 is the fixed policy closest to adaptive's family_count, and its score is depressed by 11-20% fewer agents.
**Suggestion**: Spawn a partial final wave (or adjust depth count per task so width×depth ≥ budget with a remainder wave), and report agents_done alongside every score.
**Severity**: Minor — decision impact is limited because the handicapped policies are not the ones driving the W/L tallies, but it should be fixed before live-run comparisons inherit the same bug.
**Confidence**: 5 — verified in code and data.

### W5: "Best fixed (n,k) per task/seed" is a post-hoc selection on evaluation data
**Problem**: `aggregate()` selects, for each (task, seed), the maximum score over six fixed policies (`fixed` + fixedw{1,2,3,5,8}) and compares adaptive against that winner. This is a winner's-curse baseline: the "best fixed" is chosen using the same runs being evaluated, inflating the fixed side by roughly the max-of-6 order statistic. The per-task `fixed` policy's width/depth (5×6, 8×5, 6×6) were also author-chosen, presumably tuned.
**Evidence Anchor**: `equation: eval/sim.py aggregate() lines 464-498 — best_fixed[key] = max over fixed_policies per (task,seed)`
**Why it matters**: For the negative claim this bias is conservative (it makes adaptive's loss look worse, not better), so the NOT VERIFIED verdict survives. But the same procedure would be invalid if adaptive ever won — a max-over-baselines comparator cannot support a positive claim without a selection correction or a held-out seed split. The report should say so explicitly rather than implying the comparison is symmetric.
**Suggestion**: State that best-fixed is an oracle-style upper envelope of the fixed grid, report adaptive vs each fixed policy individually (already in the table), and if a positive claim is ever sought, select (n,k) on a disjoint seed set.
**Severity**: Minor
**Confidence**: 5 — verified in code; impact assessment is mine.

### W6: Seed structure confounds landscape and agent randomness; task count is very small
**Problem**: `Landscape(task, seed)` derives all mode optima/scales/bases from the same seed that offsets the agent RNG (`seed+1000/2000/3000`). Each "seed replicate" is therefore a new landscape AND new agent draws simultaneously; landscape-to-landscape variance and agent stochasticity cannot be separated, and n=3 seeds for modes / n=5 for a single deceptive task is thin for the variance claims in verdict 5 ("Seed std 0.03-0.17"). Total distinct tasks = 4, one of which is deceptive — the "task groups" framing in claim verdicts is 3 tasks vs 1 task.
**Evidence Anchor**: `text: eval/sim.py lines 70 (Landscape rng = random.Random(seed)), 217/261/354 (agent rng = seed + offset)`
**Why it matters**: It is standard for this kind of sim and the authors are honest about scope, but "robust across seeds/tasks, or variance is measured honestly" (claim 5) is only weakly discharged: variance is measured, but on 4 tasks with confounded seed effects, and the deceptive "group" is a single task.
**Suggestion**: Note the confound explicitly; if budget permits, add 1-2 more deceptive-like tasks (different trap geometry) rather than more seeds of the same landscape family, since task diversity is the binding constraint.
**Severity**: Minor
**Confidence**: 4 — design reading plus task-file inspection.

### W7: Oracle is not a strict upper bound and its deceptive std is misleadingly rounded
**Problem**: `run_oracle` covers all five modes then refines only the single best mode greedily; it never reconsiders other modes during refinement, so on landscapes where the best mode is mis-identified early it can under-shoot the true maximum — it is an upper bound by construction of knowledge, not by optimization guarantee. Minor, but "upper bound" should be qualified. Separately, the deceptive oracle std is reported as 0.000 while the recomputed sample sd is 0.0004 — nonzero variance hidden by rounding, which matters because a literally-zero std would imply determinism.
**Evidence Anchor**: `table: eval/runs-deceptive/summary.json oracle best_score_std = 0.0004 vs RESULTS.md "1.1293±0.000"; sim.py run_oracle single-mode refinement loop`
**Why it matters**: Small, but in a paper whose currency is measurement honesty, an "upper bound" that is not strictly an upper bound and a std rounded to zero deserve precise wording.
**Suggestion**: Call oracle a "reference policy with landscape knowledge" rather than a strict upper bound, and report std to enough precision to show it is nonzero.
**Severity**: Minor
**Confidence**: 4 — code-verified; impact small.

### W8: Live pilot is n=1 and its family labels are post-hoc
**Problem**: The pilot comprises a single task, 6 agents, 2 waves. The "family" column (structure-arithmetic-coding, template-arithmetic-coding, etc.) is assigned in the results table, not obviously derived from a pre-registered taxonomy; "3/3 explorers converged on the same family" is a fair description of approach similarity but the family_count=4 final metric depends on these labels. The collapse claim is plausible and the objective-hack finding is solid, but nothing here supports quantitative claims.
**Evidence Anchor**: `dataset: pilot-repo/swarm/agents.jsonl — 6 agent records, single run; PILOT.md family labels not present as ledger fields (family: null in spawn records)`
**Why it matters**: PILOT.md is appropriately framed as a pipeline smoke test, so impact is limited; the risk is only that "family collapse" and "diversity context produced a real alternative" get read as evidence for the paper's diversity claims when they are n=1 illustrations.
**Suggestion**: Keep the pilot explicitly qualitative; if family metrics matter, define the labeling rubric before runs and record it in the ledger at collect time.
**Severity**: Minor
**Confidence**: 4 — ledger inspection; labeling provenance inferred.

---

## Detailed Comments *

### Title & Abstract
- The packet has no formal title/abstract; RESULTS.md's header line ("adaptive fan-out verification") is accurate. If this is submitted as a paper, an abstract stating the synthetic-agent caveat up front (it currently appears in line 2 of RESULTS) should be preserved verbatim — it is the single most important scope signal.

### Introduction / task_plan.md
- The five claims-to-verify list is well-posed and maps cleanly onto the verdict section — good experimental hygiene. The phase list is stale ("in_progress — scaffold project and plan files" while RESULTS/PILOT are complete); update for consistency.

### Methodology / Research Design
- **Replication counts**: n=9/policy on modes = 3 tasks × 3 seeds; n=5/policy on deceptive = 1 task × 5 seeds. The W/L tallies are paired at (task, seed) — correct unit. But see W3 (pooling) and W6 (task diversity).
- **Budget fairness**: approximately fair; exact agent counts verified per run — see W4 for the truncation bug.
- **Baseline grid**: fixedw{1,2,3,5,8} + per-task `fixed` is a reasonable grid, but note the grid is asymmetric around the interesting region — widths 4, 6, 7 are untested, and `fixed` uses author-chosen per-task (n,k). The finding that w1/w2 dominate is therefore partly a statement about this grid, not all fixed scalings.
- **Oracle validity**: see S4/W7 — legitimate reference, not a strict bound.
- **Agent model validity**: Gaussian landscapes + memoryless random/local-mutation agents are the deepest scope limit. The authors concede the harness "does not reproduce the paper's frontier-model numbers," which is honest, but several verdicts (3, 4, and the diversity claim) are phrased as SUPPORTes of paper-level claims when the sim can only support them mechanistically at the control-plane level. Recommend re-labeling verdicts as "control-plane verified" vs "paper-claim tested" explicitly per claim.
- **Steering inertness**: see W1 — the most consequential design gap; the sim's context/family-hint plumbing is write-only.

### Results / Findings
- All reported numbers verified by independent recomputation — no discrepancies (see S1). Two presentation issues: (a) modes table ordering places fixedw2 after fixedw8 despite 0.7749 > 0.7748 (trivial); (b) deceptive oracle "±0.000" hides sd=0.0004 (W7).
- The W/L tallies are internally consistent: I reproduced 4W-5L (modes vs fixed), 3W-6L / −0.0164 (modes vs best fixed), 4W-1L (deceptive vs fixed), 1W-4L / −0.0549 (deceptive vs best fixed) exactly, ties=0 throughout.
- Claim verdict 2 (diversity/anti-collapse SUPPORTED) is the strongest positive result and is well-supported *as a property of the scheduler*: adaptive holds family_count ≈4.2-4.8 / dominant_share ≈0.62-0.69 vs fixedw1's 1.0/1.0. Caveat: family = the `mode` field, which sim agents sample mostly at random on exploration, so "diversity" here means "the scheduler spawned explorers," not emergent behavioral diversity — worth one sentence of qualification.
- Verdict 5 ("MEASURED, inconclusive for score") is appropriately calibrated — good.

### Discussion / Limitations
- Limitations are present but scattered; a consolidated limitations paragraph covering W1-W6 would strengthen the report. The concession about frontier-model numbers should be elevated from a footnote-style sentence to a framing statement, since it bounds every verdict.

### Pilot (PILOT.md)
- Well-documented single run; objective-hacking disclosure and the `invalid` flag are genuine contributions. The +0.025 optimizer gain being dismissed as "parent already near entropy bound" is a reasonable interpretation but n=1 — flagged in W8.

### References
- arXiv:2607.02807 is cited but the packet contains no bibliography; if this becomes a submission, citation completeness is Reviewer 2's lane but flagging the missing reference list here for the editor.

---

## Questions for Authors *

1. **Context consumption**: `agent_experiment` never reads the `context` string or `family_hint` passed at spawn. Is there any sim configuration in which steering context changes agent behavior, or are claims 3-4 verifiable only in live runs? If the latter, can the verdict wording be tightened to "control-plane plumbing verified; behavioral effect untested"?
2. **Ablation inference**: For the v1-vs-v2 comparison, can you report per-seed paired differences (the same seeds appear to be reused) and at least a sign test or bootstrap CI? As stated, both deltas are within ~0.6 standard errors.
3. **Per-task results**: Can the modes table be broken out per task (easy/hard/wide), or scores normalized per task before pooling? The pooled n=9 mean mixes three differently-budgeted, differently-tuned tasks.
4. **Best-fixed selection**: Was the fixed grid (widths {1,2,3,5,8} plus per-task `fixed`) chosen before or after inspecting results? If after, the "best fixed" comparator is subject to researcher degrees of freedom that should be disclosed alongside the winner's-curse caveat in W5.

---

## Minor Issues

### Language / Grammar
- RESULTS.md line ordering: modes table lists `fixedw2` (0.7749) after `fixedw8` (0.7748) — sort or annotate.
- "n=9/policy" and "n=5/policy" phrasing could mislead: these are 9 and 5 *runs* pooling 3 and 1 tasks respectively; consider "n=9 runs (3 tasks × 3 seeds)".

### Citation Format
- No bibliography present in the packet; arXiv:2607.02807 needs a full citation if this is submission-bound.

### Figures and Tables
- All results are prose tables; a per-(task,seed) heatmap of adaptive-vs-best-fixed margins would make the W/L structure (which seeds drive the losses) visible at a glance.
- The ablation would benefit from a small table of per-seed v1 vs v2 scores rather than two pooled means.

### Layout / Consistency
- task_plan.md phase status is stale ("in_progress — scaffold") relative to completed RESULTS/PILOT.
- RESULTS.md says skills installed at `~/.agents/skills/swarmresearch{,-explorer,-optimizer}` — confirm these paths exist if the packet is circulated.

---

## Criterion-Bound Judgements *

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | quality_rubrics.md | PARTLY_MEETS | text: task_plan.md "implement the adaptive fan-out idea from arXiv:2607.02807 in this ecosystem" | Replication/adaptation of a published idea with genuine instrumentation novelty (locked evaluators, invalid-run flagging, append-only ledgers); the objective-hack catch is a real contribution. Not original as a research claim. | Whether the harness design itself is publishable novelty is Reviewer 2/3 territory. | No |
| Methodological Rigor | quality_rubrics.md | PARTLY_MEETS | W1, W2, W3, W4 anchors | Arithmetic is impeccable and honestly reported, but steering is inert in sim (W1), the one positive directional claim is underpowered (W2), pooling lacks per-task breakdowns (W3), and budget fairness has a truncation bug (W4). | Sim-vs-real gap is conceded; rigor judged against what the authors claim to test. | Yes |
| Evidence Sufficiency | quality_rubrics.md | PARTLY_MEETS | S1, W6 anchors | Evidence fully sufficient for "control plane works" and for the negative score claim; insufficient for steering/context effects and for the ablation trade-off. 4 tasks total, 1 deceptive. | Live-run protocol is specified but unexecuted at scale. | Yes |
| Argument Coherence | quality_rubrics.md | MEETS | RESULTS.md claim-verdict structure | Claims map cleanly to verdicts; negative result not spun; verdict 5 honestly "inconclusive". Minor overstatement only in "trade-off confirmed" (W2). | — | No |
| Writing Quality | quality_rubrics.md | MEETS | Full packet | Dense, technical, well-organized; tables consistent with recomputation. | Packet format (concatenated working docs) vs. paper format. | No |
| Literature Integration | quality_rubrics.md | NOT_ASSESSED | — | Single-source adaptation; Reviewer 2's lane. | — | No |
| Significance & Impact | quality_rubrics.md | PARTLY_MEETS | S5, W8 anchors | The harness + objective-hacking finding have practical value for agent-benchmarking practice; scientific claims about the source paper remain untested pending live runs. | Impact conditional on live-run follow-through. | Yes |

**Recommendation rationale**: The decision-bearing criteria are Methodological Rigor, Evidence Sufficiency, and Significance & Impact — all PARTLY_MEETS, none DOES_NOT_MEET. The defects are repairable: W1 needs either a context-consuming sim agent or rescoped claim language; W2 needs paired inference or softer wording; W3/W4 are bounded analysis and code fixes; W5-W8 are disclosure/precision edits. No finding invalidates the core contribution (a working, honest verification harness with a correct negative result on the paper's central claim). Major Revision is warranted rather than Reject because the audit trail is complete and every reported number checks out; rather than Minor because claims 3-4 are currently labeled stronger than the sim can support.
