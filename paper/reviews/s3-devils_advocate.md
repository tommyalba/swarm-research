# Devil's Advocate Review — draft_v1.md

**Seat:** fixed adversarial reviewer. **Mandate:** strongest honest case against acceptance. Claims below were checked against `RESULTS.md`, `PILOT.md`, `PILOT2.md`, `PILOT3.md`, and the two editorial decision packages. Severity tags: **[CRITICAL]** (would sink the paper as written), **[MAJOR]** (requires new evidence or retraction of a claim), **[MINOR]**.

---

## A1. STRAW MAN: the A/B does not test anything the source paper claims [CRITICAL]

The paper's empirical core is a live A/B: "adaptive" arm = **a deterministic heuristic plus the author personally shepherding agents via LLM-influenced skill prompts** (§3, "Scope of the 'adaptive' label"); "fixed" arm = **a single fixedw3 policy**. Two problems compound:

1. **The adaptive arm is not the paper's mechanism.** arXiv:2607.02807's contribution is an LLM Shepherd making parent-selection and steering judgments. The authors explicitly disclaim reproducing it (§1, §7.1). So the flagship empirical result — "+0.018 on pilot-2" — is evidence about *one author's ad-hoc human shepherding on one task with n=9 unseeded agents*. A single unreplicated run of a stochastic system with no seeds, no replicates, and no variance estimate cannot support even a directional claim; agent stochasticity is acknowledged as unseeded (PILOT2.md:73-74).
2. **fixedw3 is a straw policy.** The fixed arm runs "waves of 3 explorers parented on the current best, no steering, no collapse response" (PILOT2.md:10-11). There is no comparison against other fixed widths live (the sim tested fixedw1/2/5/8; the live A/B tested exactly one), no LLM-driven fixed policy, no cost-matched baseline. The +0.018 margin is within agent-to-agent noise and the +0.02 gap to ceiling is ~0.3% — this is a coin flip dressed as a mechanism finding. "+0.018 via serial optimizer chains" is a post-hoc narrative: the fixed arm also refined serially within waves (w2 scores 5.8592→5.8618→5.8507→w3 5.8653 show plateau, but nothing was run to test whether a *different* fixed schedule — e.g., fixedw1 serial chains, which was the best fixed in sim — would have matched it).

**Steelman:** the paper discloses all of this and frames claims as "directional." But disclosure is not a defense: a paper whose only positive empirical result is a non-significant +0.018 on one task, under a proxy policy, against a single straw baseline, is reporting noise. The honest contribution here is the harness, and the paper should be judged on whether a harness + three anecdotal pilots is a paper.

## A2. CIRCULARITY: the diversity claim is mechanically guaranteed [MAJOR]

`family_count` in sim is capped at 5 modes and driven by `need_explorers` (spawn until min_families distinct modes appear) plus context-exclusion that *pushes away* from seen families (`eval/sim.py:290`, `sim.py:122-126`). Adaptive holds family_count = 5.00 **because the scheduler's rules force it to**. RESULTS.md:52-53 admits this; the draft carries the caveat (§4.3, §7.4) — but then still reports "SUPPORTS diversity" as a finding (§5.1 verdict, §5.5 table). In live runs the circularity is worse: family labels are agent/shepherd-assigned, granularity-inconsistent across arms, and "consistent relabeling" was applied **post hoc by the same operator who ran the shepherd** (PILOT3.md:73-74). The operator who wants to show adaptive produces more mechanisms also decides what counts as a mechanism. This is a self-graded exam. The pilot-3 "5 vs 3 mechanisms" headline is therefore not evidence of emergent diversity — it is evidence that a shepherd instructed to steer diversity did so, counted by the shepherd's own labels.

**Steelman:** dominant_share (0.552 vs 0.660 fixedw3) is less circular and does show lower concentration. But the paper's own caveat says interpret family_count as saturated; the residual dominant_share differences at n=9 are again within noise, and live dominant_share (~1.0 vs 0.375) inherits the label-granularity problem — "fixed collapsed to variants of one mechanism" is a *labeling choice*, not a measured fact.

## A3. TASK DESIGN: garden of forking paths [MAJOR]

Three live tasks, each redesigned after the previous failed to produce a clean result:

- **Pilot-1**: pipeline validation; produced collapse + one exploit. Not an A/B.
- **Pilot-2**: agents *independently computed the ceiling* and agreed headroom was <0.02 (PILOT2.md:66-69). The task saturated — the authors admit "a saturated task compresses policy differences into the noise floor." The +0.018 result was measured on a task with <0.3% headroom.
- **Pilot-3**: redesigned specifically because pilot-2 saturated. But it has a **discrete optimum every competent agent found** — scores tied at 10.0 by construction. The only differentiators left are mechanism count and no-op rate — the two metrics most vulnerable to A2's circularity.

This is the classic p-hacking-adjacent pattern: keep redesigning the task until one shows a difference, then report the difference. The paper never states how many task designs were tried and discarded before pilot-2 and pilot-3. A skeptical reader must assume the reported tasks are the survivors of an unstated search. There is no task in the paper where adaptive wins on score *and* the task wasn't saturated or trivially solvable — §5.5 concedes exactly this: "orchestration value appears where the optimum is not trivially reachable," i.e., nowhere tested.

## A4. EXPLOIT FRAMING: invalidating the MT19937 exploit biases the results [MAJOR]

Agent r6's MT19937 state-recovery codec scored 8.9319 — nearly 50% above ceiling, a genuinely impressive result that is arguably the most novel empirical finding in the entire study (an LLM agent inverting an evaluator's generative process). The authors mark it INVALID and **patch the evaluator mid-experiment** (MT19937 → SHA-256 counter stream). Two biases follow:

1. The exploit was produced by the **adaptive arm's** explorer — the paper's own data suggests adaptive exploration is *better at finding evaluator exploits*, which is a pro-adaptive finding the paper discards as "invalid."
2. Patching mid-run changes the task asymmetrically: agents spawned after the patch face a different, harder evaluator than agents before it. PILOT2.md does not state which agents ran pre/post patch. If r6's siblings ran against the patched evaluator while early agents faced MT19937, the arms are no longer comparable.

The paper also never answers the obvious question: would the fixed arm have found the exploit had it run more agents, or is exploit-finding a property of *any* competent agent reading `score.py`? R3's round-1 review already flagged that this is "a predictable Goodhart failure of the authors' own evaluator design" that "any single-agent loop would score the same way" — it is a benchmark-hygiene bug, not a swarm phenomenon, yet it occupies §6 as a headline contribution.

## A5. CONTRIBUTION SIZE: this is a workshop paper or blog post [MAJOR]

Strip the framing and the deliverables are: a ~625-line Python control plane, one deterministic simulator with a negative result for a heuristic, three pilots of n≤9 agents on single tasks, and two exploit anecdotes. There is:

- **No multi-seed live replication** — every live result is one run.
- **No cost accounting** — acknowledged (§7.10): no tokens, wall-clock, or dollars. The central efficiency claim ("fixed wastes 2/9 agents on no-ops") is unevaluable without cost.
- **No comparison to the actual Shepherd** — the paper's stated motivation.
- **No baseline beyond fixedw3** — no EvoX/CORAL/autoresearch-style loop run live, no LLM-judged adaptive arm.
- **Family labels self-reported** in all live runs.

The two prior editorial rounds treated this as an *internal technical report* and correctly scoped it down. But `draft_v1.md` is a manuscript claiming venue submission. As a manuscript, "we built a harness and ran small pilots" is a systems note, not a paper — unless the harness itself is the contribution, in which case the empirical sections should shrink to a demonstration and the paper should be re-aimed at the tooling/measurement contribution. The current draft wants both and delivers neither at publication grade.

## A6. MISSING COMPARISONS: the gaps are fatal to the empirical claims [MAJOR]

The minimal experiment that would make the +0.018 meaningful — run the same A/B with k≥3 independent agent-population replicates per arm, report variance, and include at least one alternative fixed policy — was not run. Without it, every quantitative live claim in §5.2–5.5 is anecdote. The sim provides statistics but on Gaussian landscapes with synthetic agents that "are far from optimal" (§5.1) — a regime where the authors themselves note policy differences are measured "in a regime where headroom exists," which is not the regime live LLM agents operate in. Bridging that gap is the entire point of the paper and it is not done.

---

## Verdict

**Reject** (as a manuscript for a research venue; the material is a solid internal report / workshop-paper seed).

The harness and audit-trail methodology are genuinely good engineering, and the exploit taxonomy has transferable value. But the empirical claims do not survive scrutiny: the only positive live result is a non-significant +0.018 on a saturated task under a proxy policy against a single straw baseline; the diversity claims are mechanically circular and self-labeled; the task sequence shows evidence of iterative redesign until a difference appeared; and the most impressive live result (the MT19937 exploit) was invalidated in a way that likely biases against the adaptive arm. None of this is dishonesty — the paper is unusually candid about its limits — but candor about weak evidence does not convert it into strong evidence. A resubmission would need: (a) ≥3 replicated live A/B runs per arm on an unsaturated task with pre-registered metrics, (b) a second fixed policy and ideally a real LLM-Shepherd arm, (c) blinded or mechanically-derived family labels, and (d) cost accounting. Absent that, this is a blog post.

## Summary (≤200 words)

The manuscript's empirical core does not survive adversarial review. The live A/B compares a deterministic-heuristic-plus-human-shepherd proxy against a single fixedw3 straw policy; the headline +0.018 on pilot-2 is non-significant, unseeded, and measured on a task agents themselves computed to have <0.3% headroom. Diversity claims are circular: sim family_count is mechanically driven to its 5-mode ceiling by scheduler rules, and live family labels are self-reported, granularity-inconsistent, and relabeled post hoc by the same operator who ran the shepherd. The three pilots show a garden-of-forking-paths pattern — pilot-2 saturated, pilot-3 a discrete optimum with tied scores — with no surviving task where adaptive wins on score under fair conditions. The MT19937 exploit, arguably the study's most novel finding, was produced by the adaptive arm and then invalidated via a mid-experiment evaluator patch whose timing effects are undisclosed. With n=9/arm, no replicates, no cost accounting, no comparison to the actual Shepherd or alternative baselines, the contribution reduces to a ~625-line harness plus anecdotes. Strongest honest verdict: **reject** as a venue manuscript; viable as a workshop paper or internal report after replication and blinded labeling.
