# Domain Review — Multi-Agent LLM Systems Seat

**Manuscript:** `paper/draft_v1.md` — "Instrumented Verification of Adaptive Fan-Out in LLM Multi-Agent Search"
**Seat:** LLM multi-agent orchestration, evolutionary search / QD
**Basis:** full read of draft; source fidelity checked against `~/papers/2607.02807v1-SwarmResearch.pdf` (extracted text), local skills (`skills/swarmresearch*/SKILL.md`), `swarmctl.py`, and `eval/sim.py`.

---

## Findings

### MAJOR-1 — Misattributed claims about the source framework (§1, lines 13, 38)

The draft attributes three claims to arXiv:2607.02807: (a) adaptive fan-out beats optimal fixed width×depth scaling — **accurate** (Table 2, 4/5 tasks); (b) "branch-per-agent isolation increases exploration" — **partially contradicted by the source itself**: the paper motivates branching as preserving competing approaches and avoiding collapse, but its own fixed-scaling ablation (§3.1) reports that *sharing a git history between agents performed better* than fully independent agents. Isolation is a design rationale, not an isolation-wins result; (c) "explorer/optimizer separation produces better outcomes" — **not a claim the paper makes**. The paper describes the two agent types as steering primitives (§2.1, Appendix C) and reports Shepherd behavior descriptively (§3.5); there is no explorer-vs-optimizer ablation anywhere in the paper. As written, the draft credits the source with an empirical result it does not contain. Fix: re-scope to what the paper actually claims, or mark (b)/(c) as design mechanisms the draft's proxy instantiates.

### MAJOR-2 — Live A/B bundles mechanisms; attribution to "adaptive fan-out" is confounded (§4.2, §5.3)

The adaptive arm differs from `fixedw3` on at least four axes simultaneously: parent selection policy, agent typing (explorer/optimizer mix vs. all explorers), prompt steering/collapse response, and human shepherding. The fixed arm "never went serial" (depth {1:9}) and used only fresh-context explorers — it lacks the optimizer mechanism entirely. The +0.018 therefore cannot be attributed to *fan-out scheduling* per se; it is consistent with "the bundle of adaptive mechanisms helps." The source paper itself recognized this confound: its orchestrator-guided-scaling comparison (§3.1) deliberately used a *minimal* harness — orchestrator with only a branch field, no prompts, explorer-only subagents — precisely to isolate parent selection from typing and steering. The draft neither reproduces nor discusses that decomposition, and its §5.3 claim "exactly the mechanism the source framework predicts" overstates what a single bundled A/B can show. Recommend: add a mechanism-ablation note, run at least one arm with typing/steering stripped (or fixedw3 + optimizers), or re-scope the claim to "the adaptive bundle."

### MODERATE-3 — System description of the `fixed` policy is inaccurate (§3, line 62)

"`fixed` policies run a fixed width×depth grid: waves of `w` explorers parented on the current best." Per `eval/sim.py:231-274`, `run_fixed` spawns depth-1 **explorers from `main`**, depth>1 **optimizers** parented on the *top-w* agents (plural, not "the current best"), plus a remainder wave of optimizers. The live `fixedw3` arm was indeed all-explorer waves, but the draft's sentence describes the sim policy and gets the agent types and parent selection wrong. Relatedly, the adaptive description says it "responds to collapse (dominant_share = 1.0)" — `sim.py` has no `dominant_share` check; the sim triggers explorer spawning on `plateau`, `min_families`, and explorer-budget-share (`sim.py:323`). The dominant-share collapse response was live-shepherd behavior only. Both descriptions need correction for the paper to be auditable against its own code.

### MODERATE-4 — Exploit taxonomy is mis-scoped relative to the reward-hacking canon (§6)

The three classes are reasonable as *observed* phenomena, but the scoping vs. the cited literature is loose:

- Class (iii) "metric gaming" is defined as metric *saturation* (loose speed budget) and explicitly declared "not an exploit in the cheating sense." That conflates two distinct failure modes: agent-side specification gaming / Goodhart (optimizing the proxy rather than the objective — which *is* canonical reward hacking) and metric-side insensitivity (a budget so loose the metric cannot discriminate). The 9.8s-still-10.0 example is the latter; calling the class "metric gaming" while disclaiming it as non-exploitation will confuse reviewers steeped in Skalse et al.-style specification-gaming framing.
- Class (ii) "generative inversion" (MT19937 state recovery) is better characterized as exploitation of evaluator *determinism* — a side-channel/cryptanalysis attack on the evaluation pipeline — adjacent to but distinct from reward tampering. The canonical foundations are missing entirely: Everitt et al. (2021) on reward tampering and Skalse et al. (2022) on specification gaming are the obvious anchors for a taxonomy of evaluator exploitation; RHB/EvilGenie/SpecBench/hacker-fixer are cited but are comparatively recent applied benchmarks. Without the foundational layer the taxonomy reads as ad hoc.

### MODERATE-5 — "Diversity reconverges under optimization" is under-positioned vs. known QD/EC results (§5.3, line 140)

The pilot-2 observation — optimizing the BWT family "reconverged to word-level modeling" — is a clean empirical instance of a textbook phenomenon: selection pressure collapses population diversity, which is precisely why niching, crowding, and fitness sharing exist in EC, and why novelty search (already cited, Lehman & Stanley 2011) was proposed for deceptive objectives. The draft gestures at novelty search in §2 but never connects the pilot-2 finding back to it, and nowhere acknowledges the convergence literature. The finding is a worthwhile *case study in an LLM-agent harness* — that framing is defensible and mildly novel — but as stated ("diversity did not beat the optimum") it reads as if the phenomenon itself were new. Add one paragraph positioning it against niching/crowding/QD archive maintenance, and temper any novelty implication.

### MINOR-6 — Unverifiable/unchecked benchmark characterizations (§2, line 40)

AdaptOrch's "topology selection as the dominant performance factor once model quality converges," OrchestraBench's "orchestration quality," WorkflowArena's "delegation behavior," and SwarmBench's "models acting as swarm orchestrators" are one-line characterizations of very recent arXiv IDs (2602.x, 2608.x, 2611.x) that could not be verified against sources in this review. The "complements, not competes" framing is fair in principle — those are outcome benchmarks while this is an instrument — but each characterization should be checked against the actual abstracts before submission. Similarly, EvoX is described as "evolving the search strategy itself"; the source paper describes it as generating parent-selection programs on the fly — close, but "search strategy" is broader than what EvoX actually evolves.

### MINOR-7 — Source-protocol details that would sharpen the proxy mapping (not errors)

For completeness: the source Shepherd skill fixes an *explorer budget* (25) and explicitly forbids optimizers during the exploration stage; optimizers are reserved for "clear bests." The draft's proxy has no explorer/optimizer budget split. The source also supports multi-parent branches ("combine or take inspiration from"), which `swarmctl branch` does not implement. Neither omission is wrong, but a short "what the proxy drops" paragraph would preempt exactly the fidelity questions this seat was asked.

---

## Verdict

**Major revision.** The paper's empirical hygiene is unusually good — scope disclaimers, sign-test honesty, metric-circularity caveats, and exploit documentation are all above the bar for this venue. But two fidelity problems must be fixed before the domain claims stand: the related-work section attributes results to arXiv:2607.02807 that the paper does not contain (MAJOR-1), and the headline live A/B cannot support the mechanism-level attribution it currently implies (MAJOR-2). The system description also diverges from the code in ways an auditor can check (MODERATE-3). None of these require new experiments to fix — they require rewriting claims to match what was actually run and what the source actually says. The exploit taxonomy needs repositioning against specification-gaming/reward-tampering canon (MODERATE-4), and the reconvergence finding needs honest placement in the convergence literature (MODERATE-5).

---

## Summary (≤200 words)

The draft is commendably honest about scope, but two fidelity defects require major revision. First, §1 attributes to SwarmResearch claims it does not make: the paper contains no explorer/optimizer ablation, and its own fixed-scaling ablation found shared git history *better* than the isolation the draft credits. Second, the live A/B bundles parent selection, agent typing, steering, and human shepherding into the "adaptive" arm while the fixed arm lacks all of them — the +0.018 cannot be attributed to fan-out scheduling, and the source paper itself isolated parent selection via a minimal harness the draft ignores. The `fixed` policy description also misstates the sim code (optimizers at depth>1, top-w parents, no dominant_share trigger). The exploit taxonomy omits the specification-gaming/reward-tampering foundations (Everitt, Skalse) and conflates metric saturation with agent gaming; the reconvergence finding is textbook EC convergence dressed as novel. Benchmark characterizations of recent arXiv systems are plausible but unverified. Claims are otherwise well-scoped; fix the attributions and mechanism claims, not the experiments.
