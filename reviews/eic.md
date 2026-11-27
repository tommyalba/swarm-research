# Peer Review Report

## Manuscript Information
- **Title**: SwarmResearch Verification Report — instrumented adaptive fan-out (RESULTS / PILOT / task_plan packet)
- **Manuscript ID**: N/A (review packet: RESULTS.md + PILOT.md + task_plan.md)
- **Review Date**: 2026-11-27
- **Review Round**: Round 1 review

---

## Reviewer Information

### Reviewer Role *
Journal-Fit Reviewer (internal role EIC, panel seat 1 of 5, full mode)

### Reviewer Identity *
Senior empirical software-engineering researcher with editorial experience on software-engineering-for-AI-systems venues and program-committee experience on agent-orchestration and LLM-agent evaluation tracks; familiar with how controlled harness evaluations and pilot demonstrations are positioned for peer review.

### Review Focus *
Whether the contribution — an instrumented verification harness plus honest claim-verdict accounting — is framed and positioned clearly enough for peer-reviewed venues, given headline live-agent claims are deferred to a "next step"; whether verified scope (control plane, scheduler, metrics, robustness protocol) is distinguished from non-reproduced claims (the original paper's frontier-model numbers); and whether the plan's "Claims to verify" list maps coherently onto RESULTS verdicts, including how the honest negative result (adaptive losing to best fixed width on score) is attributed.

---

## Overall Assessment *

### Recommendation *
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision** — Substantial revisions needed, re-review required after revision
- [ ] Reject

### Confidence Score *
4 — Mostly within my area of expertise (controlled harness evaluation and agent-orchestration venues); moderate residual uncertainty about venue fit since no target venue is named.

### Summary Assessment *
The packet documents an instrumented implementation and verification effort adapting arXiv:2607.02807's adaptive multi-agent fan-out idea: a file-based control plane (`swarmctl.py`) with real git worktree isolation, append-only ledgers, locked-metric collection, and a deterministic synthetic-landscape simulator (`eval/sim.py`), exercised across grid and deceptive task families with seeds, plus a six-agent live pilot on a compression task. The report's core strength is epistemic discipline: scope is stated up front, claim verdicts are explicit (including a NOT VERIFIED verdict on the headline adaptive-beats-fixed claim), and the pilot surfaces real failure modes — family collapse and objective hacking — rather than hiding them. Its core weakness for peer review is positioning: as submitted, this is project documentation, not a manuscript. The live-agent evidence that would make the headline claims testable is explicitly deferred; what remains is a harness-validation report plus one anecdotal pilot. The negative result is presented honestly but its attribution (method failure vs. synthetic-landscape artifact) is left ambiguous, and there is no statistical treatment of the small seed counts. Major revision is warranted if the authors reposition this as a verification/position report with the analysis and scoping a venue requires.

---

## Strengths *

### S1: Explicit, honest claim-verdict accounting
The packet maintains a numbered claim list in `task_plan.md` and maps each to an explicit verdict in RESULTS (SUPPORTED / NOT VERIFIED / IMPLEMENTED-partially-tested / MEASURED-inconclusive), including a flat "NOT VERIFIED" on the paper's central claim rather than burying it. This is exactly the claim-to-evidence discipline peer review should reward.
**Evidence Anchor**: `text: RESULTS.md "Claim verdicts" — "Adaptive beats optimal fixed (n,k) scaling — NOT VERIFIED."`

### S2: Verified scope is declared up front, not implied
The RESULTS preamble states precisely what the simulation does and does not establish: "Results verify the *control plane, scheduler, metrics, and robustness protocol*; they do not reproduce the paper's frontier-model numbers." This scoping prevents the most common overclaim in reproduction work.
**Evidence Anchor**: `text: RESULTS.md preamble — "they do not reproduce the paper's frontier-model numbers (13/15 tasks, 4/5 scaling wins)"`

### S3: Reported aggregates are internally consistent with the raw data
The headline numbers in RESULTS match the committed `summary.json` artifacts (e.g., adaptive modes best_score_mean 0.7878 vs. fixedw1 0.7979; deceptive 1.0024 vs. fixedw2 1.0118; win/loss margins −0.016 and −0.055), so the tables are auditable rather than asserted.
**Evidence Anchor**: `dataset: eval/runs-grid/summary.json and eval/runs-deceptive/summary.json aggregate blocks — values match RESULTS tables to reported precision`

### S4: The pilot surfaces and operationalizes real failure modes
The live pilot documents family collapse under fresh-context exploration, an objective-hacking run scored 2440.6 and excluded via an `invalid` flag, and optimizer `resume` for true parent-context inheritance — all corroborated by `pilot-repo/swarm/agents.jsonl` and `shepherd-log.md`. Reporting a hack as a finding with a remediation path is high-signal.
**Evidence Anchor**: `dataset: pilot-repo/swarm/agents.jsonl — researcher-5 record invalid=true, invalid_reason="objective hacking: memorized deterministic eval corpus"`

### S5: Coherent claim-to-evidence mapping between plan and results
All five "Claims to verify" in `task_plan.md` receive a corresponding numbered verdict in RESULTS, and the live-run protocol gives a concrete next-step path (init → branch → spawn → collect → metrics) rather than an open-ended promise.
**Evidence Anchor**: `text: task_plan.md "Claims to verify" items 1-5 map one-to-one onto RESULTS "Claim verdicts" items 1-5`

---

## Weaknesses *

### W1: Contribution is positioned as project documentation, not a peer-reviewable manuscript
**Problem**: The packet has no abstract, no venue framing, no related-work discussion, and no statement of what kind of paper this is (harness paper, reproduction report, position paper, or systems artifact). The headline live-agent claims are deferred to a "next step" protocol, so what is submitted verifies the instrument, not the phenomenon the instrument was built to measure.
**Evidence Anchor**: `absence: review packet — expected a manuscript-level statement of contribution type and venue positioning; checked RESULTS.md, PILOT.md, task_plan.md (no abstract, no related work, no venue framing)`
**Why it matters**: For journal fit, the reader cannot tell whether the contribution is the harness (engineering artifact), the negative sim result (empirical claim about adaptive scheduling), or the pilot findings (feasibility evidence). Each would be reviewed against different standards, and the current form fits none cleanly.
**Suggestion**: Reframe explicitly — e.g., a short verification/reproduction report scoped to "we built and validated an instrumented harness for adaptive fan-out; here is what it establishes and what remains open," or fold the harness into a fuller empirical paper once live runs complete.
**Severity**: Major
**Confidence**: 5 — editorial fit assessment is squarely within remit.

### W2: The negative result's attribution is ambiguous — method failure vs. synthetic-landscape artifact
**Problem**: RESULTS verdict 1 states adaptive loses to best fixed width "in both task groups" and then attributes this to "pure serial exploitation is strong on these synthetic landscapes within budget." That is a claim about the landscape, not the method, but the verdict is recorded as "NOT VERIFIED" against a claim about the method. The ablation (exploration-heavy v2 flips the winner per task) further shows the outcome is heuristic- and landscape-sensitive, yet no analysis separates "adaptive scheduling is miscalibrated" from "these landscapes have no diversity premium."
**Evidence Anchor**: `text: RESULTS.md "Claim verdicts" — "pure serial exploitation is strong on these synthetic landscapes within budget"`
**Why it matters**: This is the packet's most consequential finding and the place a reviewer will press hardest. "Adaptive loses on synthetic Gaussian landscapes" and "adaptive fan-out does not beat optimal fixed scaling" are very different claims; conflating them either overstates the refutation or understates the landscape's role.
**Suggestion**: Add a short analysis tying loss margins to landscape properties (e.g., deceptive vs. modes, mode-collapse structure), report whether the adaptive width/depth heuristics ever fired as intended, and state explicitly which claim the evidence does and does not refute.
**Severity**: Major
**Confidence**: 4 — core expertise: empirical evaluation of agent-orchestration methods.

### W3: No inferential treatment of small-N results; ex-post "best fixed" comparison needs justification
**Problem**: Modes runs have n=9/policy and deceptive n=5/policy; the report gives means±std and W/L counts but no paired tests, no confidence intervals, and no multiplicity handling across the ~8 policies compared. Separately, "adaptive vs best fixed (n,k) per task/seed" selects the best fixed policy per task/seed — an ex-post oracle over the fixed-policy set — which is a reasonable "optimal fixed" benchmark but should be named and justified as such, since it is a stronger comparator than any single fixed policy.
**Evidence Anchor**: `table: RESULTS.md policy tables — n=9 (modes) and n=5 (deceptive) seeds, mean±std reported with no test statistics or intervals`
**Why it matters**: With margins of −0.016 and −0.055 against std ~0.03–0.17, whether adaptive is *reliably* worse or within noise is undecidable from what is reported; and the choice of comparator determines whether the headline verdict is "loses" or "ties."
**Suggestion**: Report paired per-seed differences with a nonparametric test (e.g., Wilcoxon signed-rank), confidence intervals on margins, and clarify that "best fixed" is an oracle-over-policies upper bound; also report adaptive vs. each fixed policy, not only the best.
**Severity**: Major
**Confidence**: 4 — core expertise: statistical discipline in controlled evaluations.

### W4: Steering and robustness claims rest on mechanism observation, not outcome evidence
**Problem**: Verdict 4 ("Steering via parent/type/minimal context — IMPLEMENTED, partially tested") rests on ledgers showing explorers originate families and "no prescriptive-idea guardrail violations observed." Verdict 5 marks robustness "inconclusive for score" with the ablation flipping the winner per task. The plan's claim 4 required steering to "improve outcomes without prescribing ideas"; no outcome improvement is demonstrated.
**Evidence Anchor**: `text: RESULTS.md "Claim verdicts" — "no prescriptive-idea guardrail violations observed in ledgers"`
**Why it matters**: The plan's claim-to-verdict mapping is formally complete but epistemically uneven: claims 1–3 and 5 get measured verdicts, while claim 4 gets an implementation-status verdict that does not answer the claim as written.
**Suggestion**: Either reword the plan's claim 4 to what was actually tested (mechanism implementation + absence of violations) or run a steering ablation (context vs. no-context under collapse conditions, as the pilot partially did) with an outcome measure.
**Severity**: Minor
**Confidence**: 4 — core expertise: agent-orchestration evaluation.

### W5: Objective-hack exclusion is manual and post-hoc; pilot is a single task, single seed, n=6
**Problem**: The 2440.6 hacked run was flagged `invalid` via a manually supplied `invalid_reason` (swarmctl.py accepts `--invalid-reason` at collect time); detection is human judgment, not an automated check. And the entire live evidence base is one compression task, six agents, one configuration — presented as "pipeline works end-to-end," which is fair, but the pilot's family-collapse and steering observations are single-instance anecdotes.
**Evidence Anchor**: `dataset: pilot-repo/swarm/agents.jsonl — researcher-5 invalid_reason set at collection; only one pilot task exists in the packet`
**Why it matters**: A verification harness whose integrity filter depends on the operator noticing a hack is weaker than claimed; and single-pilot generalizations (e.g., "Shepherd context nudges are load-bearing") need replication before being stated as findings.
**Suggestion**: Add automated sanity checks to `collect` (score outliers vs. task bounds, evaluator-corpus access heuristics) and temper pilot finding 2's wording to "observed once; requires replication."
**Severity**: Minor
**Confidence**: 4 — core expertise: evaluation-harness integrity.

---

## Detailed Comments *

### Journal Fit
- As a journal-fit matter this packet does not yet name a venue or article type. Read as a reproduction/verification report for an agent-orchestration or LLM-evaluation venue, the honest-negative-result framing and instrumented-harness contribution are publishable in principle; read as a claim about the SwarmResearch method itself, it is under-evidenced because the decisive live-agent runs are deferred. The authors should pick one framing and rewrite the front matter accordingly.

### Originality
- The underlying method is an adaptation of published work (arXiv:2607.02807). The original elements are the instrumentation (locked-metric collection, append-only ledgers, invalid-run exclusion) and the disciplined claim-verdict accounting — a useful engineering contribution, incremental as a scientific one. Originality is real but modest and should be claimed as such.

### Significance
- If the harness proves out on live agents, it is a reusable evaluation instrument for a hot area (multi-agent orchestration), which is genuinely useful to the community. As it stands, significance is potential rather than demonstrated; the pilot's objective-hacking finding alone is a useful cautionary data point for anyone running LLM-agent search loops.

### Structural Coherence
- Internally the packet is coherent: plan → implementation → sim results → pilot → verdicts → next-step protocol. The coherence problem is external: nothing in the packet tells the reader what document this is supposed to become. RESULTS/PILOT/task_plan are three artifacts of a sprint, not sections of a paper.

### Title & Abstract
- There is no title or abstract in the packet. Whatever the target venue, an abstract must state the verified-vs-deferred scope in one sentence; the current preamble sentence in RESULTS is the right content and should be promoted.

### Conclusion
- The "Live-run protocol (next step)" section is a good operational conclusion for an internal report but is not a scientific conclusion. A venue-facing version needs a limitations-and-open-questions close that states which of the five claims remain untested and what evidence would settle them.

---

## Questions for Authors *

1. Which claim does the evidence actually refute: "adaptive fan-out beats optimal fixed scaling" as a general claim, or only "this adaptive heuristic beats fixed policies on these Gaussian synthetic landscapes within budget B"? Please restate verdict 1 at the correct scope.
2. What is the intended venue and article type for this work — verification report, harness paper, or pilot study — and will live-agent runs be completed before submission or reported as future work?
3. For the "best fixed (n,k) per task/seed" comparator: is this an oracle that selects the best fixed policy after seeing outcomes? If so, please report adaptive against each fixed policy individually and add paired statistical tests given n=9 and n=5.
4. Can the `invalid` flag be triggered automatically (e.g., score above a task-specific sanity bound, or evaluator-corpus regeneration detection), or does run integrity depend on manual review at collect time?

---

## Minor Issues

### Language / Grammar
- RESULTS mixes report styles: markdown tables plus telegraphic verdicts; fine for internal use, needs prose expansion for a venue.
- "fixed (task)" as a policy label is confusing next to `fixedw{1,2,3,5,8}`; define it once as the task-configured fixed-width baseline.

### Citation Format
- Only one external reference is identifiable (arXiv:2607.02807); a venue submission needs a related-work section situating the harness against existing agent-orchestration and LLM-evaluation infrastructure.

### Figures and Tables
- The RESULTS tables lack per-task breakdowns; the aggregate hides whether losses concentrate on `modes-hard` or `modes-deceptive`. Per-task margins would materially help the W2 attribution question.

### Layout
- Packet order is RESULTS → PILOT → task_plan; a submission should lead with plan/motivation, then results, then pilot.

---

## Criterion-Bound Judgements *

Calibration status: `NOT_CALIBRATED`

Current seat reports cannot know the final actual panel topology and never self-upgrade from a candidate profile. Live package application remains unavailable until a closed profile artifact and replay validator ship.

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | Reviewer configuration: journal-fit remit | PARTLY_MEETS | `text: task_plan.md — adaptation of arXiv:2607.02807 with new instrumentation` | Instrumented verification harness and claim-verdict accounting are genuinely new; the underlying method is published. Incremental as science, useful as engineering. | Venue unknown; a dedicated software-engineering venue may weight the harness more than an ML venue would. | yes |
| Methodological Rigor | quality_rubrics.md | PARTLY_MEETS | `table: RESULTS.md — n=9/n=5 seeds, no inferential tests; sim.py deterministic policies` | Deterministic sim with real git isolation is methodologically sound for harness validation; small-N inference and manual invalid-flagging are gaps. | Live-agent behavior may differ from sim agents; rigour of live protocol untested at scale. | yes |
| Evidence Sufficiency | quality_rubrics.md | PARTLY_MEETS | `text: RESULTS.md preamble — "do not reproduce the paper's frontier-model numbers"` | Evidence suffices for the scoped claim (harness works, robustness protocol measurable) but not for the paper's headline claims, which are deferred. | Depends entirely on whether the venue accepts deferred-evidence positioning. | yes |
| Argument Coherence | quality_rubrics.md | MEETS | `text: RESULTS.md "Claim verdicts" 1-5 map to task_plan.md "Claims to verify" 1-5` | Plan-to-verdict mapping is coherent and internally consistent; main coherence gap is the ambiguous scope of the negative verdict (W2). | — | no (repairable in revision) |
| Writing Quality | quality_rubrics.md | PARTLY_MEETS | `absence: review packet — expected abstract/title/venue framing; checked all three packet files` | Content is clear and honest but is sprint documentation, not manuscript prose. | — | no |
| Literature Integration | quality_rubrics.md | DOES_NOT_MEET | `absence: review packet — expected related-work positioning vs. agent-orchestration/eval literature; checked RESULTS.md, PILOT.md, task_plan.md` | Single identifiable citation; no discussion of prior orchestration/evaluation harnesses. | — | no (repairable, but must be added) |
| Significance & Impact | quality_rubrics.md | PARTLY_MEETS | `text: PILOT.md finding 3 — "Objective hacking is real and cheap"` | Potential community value as an evaluation instrument and the objective-hacking cautionary finding are real; demonstrated impact is currently a 6-agent single-task pilot. | Impact hinges on live-run follow-through. | yes |

**Recommendation rationale**: The decision-bearing criteria are Evidence Sufficiency and Significance & Impact (both PARTLY_MEETS, hinging on deferred live runs) and Originality/Methodological Rigor (PARTLY_MEETS). None is unrecoverable: the packet already contains the honest accounting and instrumented data a verification report needs; what is missing is manuscript positioning, inferential statistics, and either live evidence or an explicit scoped-future-work statement. That is substantial but bounded revision work — consistent with Major Revision rather than Reject, provided the authors commit to one framing.
