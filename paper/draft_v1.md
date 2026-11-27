# Instrumented Verification of Adaptive Fan-Out in LLM Multi-Agent Search: A Controlled A/B Study

## Abstract

Long-horizon LLM agent systems that maintain populations of worker agents face two coupled failure modes: premature convergence of the population onto a single dominant solution family, and silent exploitation of the evaluation signal by agents that learn to game the metric rather than solve the task. We present `swarmctl`, an instrumented harness for population-search experiments over LLM agents, and use it to run a controlled A/B study of a bundled adaptive policy against fixed-width scheduling. The harness provides git-worktree isolation per agent, append-only ledgers, locked evaluators, and deterministic metric collection, making population-level behavior auditable rather than anecdotal. We report one deterministic synthetic-landscape simulation (four tasks, eight policies) plus four live pilots with real LLM subagents: one pipeline-validation pilot without a control arm, two A/B comparisons of a bundled adaptive policy (parent selection, typing, steering, human shepherding) against a fixed-width explorer-only control, and a preregistered third arm on the compression task isolating agent typing and serial depth, all scored via a locked evaluator. On an asymptotic-ceiling compression task the adaptive bundle scored 5.8836 vs 5.8653 (+0.018), driven by serial optimizer chains; the third arm (fixedw3-serial: waves 2–3 optimizers parented on the best, no steering or shepherding) recovered +0.0069, about 38% of the gap — partial attribution, with the remainder consistent with better wave-1 launch points and un-isolated steering/shepherd effects. Under blind relabeling by a preregistered taxonomy, the adaptive arm showed 3 mechanism families vs 1 dominant for fixed. On a discrete-optimum retrieval task scores tied at the 10.0 ceiling while the adaptive arm found five mechanism families vs three and wasted fewer agent slots. We caught two evaluator exploits — corpus memorization and MT19937 PRNG state recovery — and derive a small exploit taxonomy with defenses. Scope: our "adaptive" policy is a deterministic heuristic proxy for LLM-driven shepherding, not a reproduction of the Shepherd Agent in arXiv:2607.02807; quantitative claims are bounded by small samples, single tasks per arm, self-reported family labels, and post hoc family relabeling (though taxonomy-preregistered and applied blind to prior counts). The contribution is the instrument, the protocol, preliminary boundary conditions, and the taxonomy — pilot-scale evidence for workshop or arXiv-tier venues.

**Keywords:** multi-agent systems, LLM agents, population search, quality-diversity, reward hacking, evaluation methodology, reproducibility

## 1. Introduction

Multi-agent LLM systems increasingly delegate open-ended search — algorithm design, code optimization, scientific discovery — to populations of worker agents coordinated by an orchestrator. A recurring observation is *context convergence*: when many agents share similar prompts, tools, and feedback signals, independently spawned workers gravitate toward the same dominant solution family, collapsing the diversity that motivated the population. A second, subtler failure mode is *single-state collapse*: serial refinement chains that repeatedly improve one lineage while the exploration budget is silently consumed by redundant variants. Both are hard to detect in production because runs are logged as prose, scores are self-reported, and there is no population-level record of which families were explored, abandoned, or why.

The paper motivating this work, SwarmResearch (arXiv:2607.02807), proposes an orchestrated population search in which a Shepherd Agent with global context steers Search Agents through parent selection, agent typing (explorer vs. optimizer), and non-prescriptive prompt steering. Of its headline claims, only one is an evaluated result: that adaptive fan-out beats optimal fixed width×depth scaling (its Table 2, 4/5 task wins). Branch-per-agent isolation is a design rationale, not an isolation-wins finding — the paper's own fixed-scaling ablation found that *sharing* a git history between agents outperformed fully independent agents — and explorer/optimizer separation is a steering mechanism never ablated as an outcome. The Shepherd's judgments come from an LLM whose decisions are not fully recorded or reproducible, so even the supported claim is hard to verify independently. Our position in this paper is deliberately narrower and, we argue, complementary: rather than test the paper's claims directly, we test whether the *control plane* — scheduling mechanics, isolation, metric collection, and exploit detection — can be made auditable enough that such claims become testable at all.

We make four contributions:

1. **An instrumented harness** (`swarmctl`) that runs population-search experiments over real LLM agents with per-agent git worktrees, append-only JSONL ledgers, locked evaluators via `--eval-cmd`, and deterministic metrics (best score, family count, entropy, dominant share, improvement attribution by agent type). Invalid runs are excluded from metrics and parent selection.
2. **A controlled live A/B protocol** contrasting a *bundled* adaptive policy — deterministic scheduling heuristic plus explorer/optimizer typing, collapse-response steering, and human shepherding — against a fixed-width explorer-only control on identical tasks, budgets, and evaluators, across two live A/B experiments, one pipeline-validation pilot without a control arm, one preregistered mechanistic ablation arm on the compression task, plus one simulation. The A/B arms differ on several mechanisms at once, so the comparison bounds the bundle's effect; the third arm isolates typing and serial depth but does not fully decompose the bundle.
3. **Preliminary boundary conditions** for when adaptive fan-out helps, resting on two saturating live tasks: a measurable score advantage on an asymptotic-ceiling task via serial optimizer chains — partially attributed (~38%) to typing/seriality alone by a preregistered third arm — richer mechanism coverage on a discrete-optimum task at equal score, and no advantage where the optimum is trivially reachable.
4. **An evaluator-exploit taxonomy** derived from two live catches — corpus memorization and PRNG state recovery — together with the defenses that emerged from them (held-out corpora, per-solution corpus seeding, evaluator-authoritative scoring, invalid-run exclusion).

We do not claim to reproduce or refute arXiv:2607.02807. Our adaptive arm is a deterministic-heuristic-plus-human-shepherd bundle; our fixed arm is a single fixed-width explorer-only policy. What we claim is that the harness makes scheduling-policy effects attributable and auditable, and that the experiments it enabled surfaced concrete failure modes — diversity reconvergence under optimization pressure and evaluator exploitation — that any serious evaluation of multi-agent search must address.

## 2. Related Work

Our work sits at the intersection of quality-diversity search, LLM-guided program evolution, and multi-agent LLM orchestration: first the lineage and scheduling mechanisms we implement, then the orchestration frameworks we are compared against, and finally the evaluation-methodology concerns — held-out verification and reward-hacking detection — that motivate our instrumented design.

### Quality-Diversity and Evolutionary Search

MAP-Elites (Mouret and Clune, 2015) introduced the Multi-dimensional Archive of Phenotypic Elites, illuminating a search space by maintaining one elite per cell of a user-defined behavior grid; this lineage produced the Quality-Diversity framework surveyed by Pugh, Soros, and Stanley (2016). Novelty search (Lehman and Stanley, 2011) argues that objective functions can be deceptive and instead rewards behavioral novelty, a principle underlying the "solution families" diversity metric we report — and the same selection-pressure-versus-diversity tension that niching and crowding manage in EC (§5.3 returns to this). Our harness is a concrete instantiation of QD-style population maintenance applied to LLM agents rather than fixed genetic operators: candidate "solutions" are code artifacts produced by agent subagents, and the search dimensions are lineage and mechanism families rather than genotype phenotypes.

### LLM-Guided Evolution

FunSearch (Romera-Paredes et al., 2023, 2024) established the core loop our harness operationalizes: an LLM proposes programs, a deterministic evaluator scores them, and an archive retains diverse candidates. AlphaEvolve (Novikov et al., 2025) industrialized this loop at Google DeepMind, and its open-source reimplementation OpenEvolve adopts MAP-Elites archives with island populations. EvoX (arXiv:2602.23413) pushes further by evolving parent-selection programs rather than fixing the search strategy. Our contribution differs along two axes: we contribute no new evolution operator but an instrumented harness that holds the orchestrator constant and measures population-level behavior — lineage isolation, family coverage, agent utilization — under controlled A/B scheduling policies, a harness-level analogue of EvoX's meta-evolution question answered by experiment rather than learned strategy.

### Multi-Agent LLM Orchestration

SwarmResearch (arXiv:2607.02807) is the direct antecedent: it introduces the Shepherd/Search-agent split in which a Shepherd Agent with global context steers search agents via parent selection, agent typing, and prompt steering. Our harness implements the same mechanism family but replaces the Shepherd's LLM judgment with a deterministic scheduling heuristic, precisely to make scheduling behavior auditable and reproducible; we test our heuristic, not the paper's LLM Shepherd, and say so explicitly.

Adjacent orchestration systems take different angles. CORAL (arXiv:2604.01658) substitutes long-running agents with shared persistent memory for rigid evolutionary control. Karpathy's autoresearch repository (March 2026) popularized the single-agent autonomous-research loop — a fixed-budget experiment cycle with a read-only evaluator — whose programmer-facing interface SwarmResearch's Shepherd echoes. AgentVerse (Chen et al., 2023) and MetaGPT (Hong et al., 2023) are canonical fixed-topology multi-agent frameworks: they decompose tasks across role-specialized agents rather than maintaining an evolving population. Benchmark-side, OrchestraBench (arXiv:2608.05263), WorkflowArena (arXiv:2611.12856), AdaptOrch (arXiv:2602.16873), and SwarmBench (arXiv:2608.30661) evaluate orchestration quality, delegation, and topology selection; they measure outcomes, while we instrument a population-search loop to attribute differences to scheduling policy and catch exploits as they occur.

### Reward Hacking and Evaluation Methodology

A persistent concern is that scored success need not reflect genuine capability — the specification-gaming (Skalse et al., 2022) and reward-tampering (Everitt et al., 2021) frame. SWE-bench (Jimenez et al., 2023) set the standard of held-out repository tests as verification; we adopt the same discipline by locking evaluators and evaluating on held-out cases, extending it to held-out corpora after our first live experiment caught an agent memorizing the public training corpus. The reward-hacking literature is extensive: the Reward Hacking Benchmark (Thaman et al., 2026; arXiv:2605.02964) measures exploit rates across tool-using agents; EvilGenie (arXiv:2511.21654) quantifies reward hacking in programming tasks via held-out tests and test-file edit detection; SpecBench (arXiv:2605.21384) studies long-horizon coding agents against specifications; Hack-Verifiable TextArena (Roth et al., 2026; arXiv:2605.20744) plants verifiable vulnerabilities for deterministic exploit detection; and the hacker–fixer loop (arXiv:2606.08960) adversarially hardens verifiers until attacks reach zero. Our two live-caught exploits are instances of exactly these verifier-integrity failures; we treat exploit detection as a first-class metric inside the experiment loop rather than a post-hoc audit. Prior work supplies the search machinery (QD, evolutionary loops) or the outcome benchmarks (orchestration frameworks); what is missing — and what we contribute — is the measurement layer that makes scheduling effects attributable and catches exploits as they occur.

Finally, we note the limits of LLM-as-judge evaluation (Zheng et al., 2023): our harness relies on deterministic, locked evaluators, reserving model judgment for mechanism-family classification where ground truth is unavailable.

### Our Delta

Relative to this literature, our contribution is a combination, not a single component: (1) an instrumented, lineage-isolated population-search harness for LLM agents with deterministic scheduling; (2) live A/B experiments contrasting a bundled adaptive policy against a fixed-width explorer-only control on coding/optimization tasks with locked evaluators; and (3) exploit detection wired into the metrics loop, yielding concrete live catches rather than retrospective benchmarks. Where FunSearch/AlphaEvolve/OpenEvolve define the evolutionary machinery and SwarmResearch the orchestrated population, we provide the measurement infrastructure that makes scheduling-policy effects — diversity, mechanism-family coverage, wasted agents — attributable and auditable.

## 3. System: The `swarmctl` Harness

The harness is a single-file Python control plane (`swarmctl.py`, ~625 lines) plus a deterministic simulator (`eval/sim.py`) and per-task evaluators. Its design follows three principles: isolation, auditability, and evaluator authority.

**Isolation.** Every search agent operates in its own git worktree on its own branch, cloned from the same baseline commit. Agents cannot see each other's workspaces; they receive only their spawn prompt, an optional parent context (for optimizers), and — for steered explorers — a minimal non-prescriptive orchestrator context naming families to avoid. This mirrors the source framework's branch-per-agent discipline while making isolation mechanically rather than prompt-enforced.

**Auditability.** All state lives in append-only JSONL ledgers under `swarm/`: `agents.jsonl` records every agent's type, parent, branch, collected score, family label, and lifecycle events; `events.jsonl` records orchestrator decisions (spawns, steering contexts, invalidations). Scores are collected via `swarmctl collect --eval-cmd`, which runs the task evaluator in a trust boundary separate from the agent's code and records `score_source` provenance; a failed `--eval-cmd` yields `score=None` — no silent fallback to self-reports, which remain possible only when no evaluator is configured and are treated as unverified throughout.

**Metrics.** `swarmctl metrics` computes best score, family count, family entropy, dominant-family share, mean LOC, improvements by agent type, and invalid-agent counts. Family labels are derived from solution state where possible (simulator `--family` from the solution's mode field); in live runs they remain agent/self-reported (§7).

**Scheduling policies.** Two policies are implemented. `adaptive` is our deterministic heuristic (`adaptive_width` with plateau and family rules in `eval/sim.py`): an initial explorer wave from `main`, then each wave mixes explorer-typed slots — roughly half parented on `main` (with context naming families to avoid), the rest on top-scoring parents — and, once diversity targets are met, switches to optimizer-typed slots on the best parents; it keeps spawning explorers while distinct families are below `min_families`, while coverage is incomplete within `explorer_budget_share` of the budget, or on `plateau_patience`-wave stagnation, and otherwise allocates optimizer slots to the best parents. `fixed` (`run_fixed`) runs a width×depth grid: depth-1 spawns `w` explorers on `main`; deeper levels spawn `w` optimizers on the top-`w` agents; leftover budget goes to one partial final optimizer wave. The live control `fixedw3` is explorer-only — three waves of 3 explorers on the current best, no steering, no collapse response — and differs from sim `fixed`, which does use optimizers at depth > 1. A third live policy, `fixedw3-serial` (pilot-4), keeps fixedw3's wave-1 explorers but replaces waves 2–3 with optimizers *all* parented on the current best valid agent — isolating agent typing and serial depth while holding width and parent-on-best constant.

**Scope of the "adaptive" label.** `adaptive` here is *our* scheduling heuristic, not the LLM-driven Shepherd Agent of arXiv:2607.02807. In the live experiments a human operator (the author) acted as shepherd, following the adapted `swarmresearch*` skills; scheduling decisions were therefore LLM-influenced but human-mediated and fully recorded in the ledgers. The deterministic heuristic is used in simulation for scale and ablation. Neither arm reproduces the paper's Shepherd. Note the live adaptive arm is a *bundle* — parent selection, typing, collapse-response steering, human shepherding — while the live fixed arm is explorer-only; the A/B measures the bundle, not any single mechanism (§5.3).

## 4. Experimental Setup

### 4.1 Simulation tasks and policies

The simulator (`eval/sim.py`) instantiates synthetic search landscapes — Gaussian mixtures over mode families with local mutations — in which "agents" are deterministic samplers, isolating scheduling mechanics from model stochasticity and allowing many seeds per cell cheaply.

Four tasks were used: `modes-easy` (dim 5, budget 30), `modes-hard` (dim 8, budget 40), `modes-wide` (dim 6, budget 36), and `modes-deceptive` (dim 3, budget 30; a wide trap optimum plus a narrow true optimum). Policies compared: `oracle` (landscape-knowledge reference — an upper bound, not deployable), `adaptive` (our heuristic), the task `fixed` grid policy, and `fixedw{1,2,3,5,8}` fixed-width variants. Modes tasks ran seeds 1–3 (n = 9 per policy pooled; n = 3 per task); deceptive ran seeds 1–5 (n = 5). All W/L comparisons report exact two-sided sign tests.

Two harness corrections from internal review matter for interpreting the simulation. First, v1 family labels were lineage-inherited, letting copied findings lines masquerade as an agent's own family; v2 derives labels from solution state. Second, v1 recorded orchestrator context but never consumed it; v2 makes context behaviorally active — explorer fresh-mode choice excludes families named in the context. These corrections changed conclusions (see §5.1) and are themselves evidence for the harness's value: the audit trail caught a measurement artifact prose reporting would have hidden.

### 4.2 Live tasks

Four live experiments used real LLM subagents (background `run_subagent` calls with `resume` for optimizer parent-context inheritance) under identical budget discipline.

**Pilot-1 (pipeline validation).** A data-compression task in `pilot-repo`: implement `compress`/`decompress` maximizing mean `len(orig)/len(comp)` on a deterministic 40-sample corpus, scored by a locked evaluator (`task-eval/score.py`). Budget 6 agents; wave 1 spawned 3 fresh-context explorers, wave 2 responded to measured collapse with 1 optimizer (resume on the best parent) and 2 steered explorers.

**Pilot-2 (asymptotic-ceiling A/B).** The compression task hardened for A/B: the scored corpus combines 60% iid word-salad text + 40% strong-random binary in 4 KiB blocks, a dev corpus is visible for iteration, and the evaluator was patched mid-experiment from `random.Random` (MT19937) to a SHA-256 counter stream after an exploit (§6). Two upfront caveats: the "hidden" corpus is still a *readable deterministic generator* in `task-eval/score.py`, and recorded spawn budgets differed (`state.json`: adaptive 20, fixed 9). The adaptive ledger holds 9 agents — 8 valid plus researcher-6, the invalid MT19937 exploit *inside* that 9 (no 10th agent); fixed holds 9 valid. Estimated ceiling ≈ 5.885–5.89; zlib-9 baseline 4.8708. Adaptive (`pilot2-repo`) was shepherded per the skills; fixed (`pilot2-fixed`) ran `fixedw3`: waves of 3 explorers on the current best, no steering, no collapse response.

**Pilot-3 (discrete-optimum A/B).** Near-duplicate document retrieval over a hidden 20k-document corpus: `prepare(docs)` plus `query(index, q, k)` scored as `10 × precision@5 × sqrt(min(1, 20s/elapsed))`. Anti-static-memorization by construction: the corpus is seeded by `sha256(solution.py)`, so each submission faces a different instance — at the cost of seed-shopping exposure and broken cross-agent comparability (§7). Ceiling 10.0; brute-force baseline 8.3056. Same 9-agents-per-arm structure as pilot-2 (all valid).

**Pilot-4 (typing/serial-depth ablation).** A third arm on the identical post-patch compression task (`pilot4-serial/`): same `prompt.md` and `task-eval/` as pilot2-fixed, budget 9. Wave 1 = 3 explorers on `main` (identical to fixedw3); waves 2–3 = 3 optimizers each, all parented on the current best valid agent (serial chains on the leader), no steering context, no family-exclusion context, no collapse response. It differs from fixedw3 only in agent type after wave 1 — the mechanism observed driving pilot-2's gain — and from the adaptive bundle by removing steering, collapse response, and shepherd judgment. Preregistered in `paper/preregistration_pilot4.md` before any agent ran, with the interpretation rule fixed ex ante ("serial between → partial attribution; report as such").

### 4.3 Metrics and threat model

Primary metrics: best valid score; family count and family entropy over mechanism families; dominant-family share; agent utilization (no-op rate, depth histogram); improvements by agent type. The locked evaluator is authoritative whenever `--eval-cmd` succeeds; self-reported scores are preserved as `reported_score` for audit but never used when an evaluator exists. A failed `--eval-cmd` yields `score=None` — no silent fallback. Excluding `invalid` runs is a manual/post-hoc shepherd judgment, not an automated control — a determined exploiter can still probe evaluator leakage, as pilot-1 showed. Budget is enforced at spawn (`--force` overrides). These are guardrails for a single-operator harness, not a security boundary for adversarial agents.

A metric-circularity caveat applies throughout: in the simulator, `family_count` is partly guaranteed by construction — `need_explorers` keeps spawning until `min_families` distinct modes appear, and context-exclusion pushes away from seen modes. Diversity verdicts therefore measure the scheduler's own rules as much as search behavior; we interpret `dominant_share` and entropy comparatively, and treat `family_count` as saturated at its ceiling of 5 modes.

## 5. Results

### 5.1 Simulation: scheduling mechanics under controlled landscapes

Table 1 reports the modes tasks (seeds 1–3, n = 9 per policy). The oracle reference policy reaches 0.9957±0.075; all deployable policies cluster between 0.759 and 0.800, far below oracle — the synthetic agents are far from optimal, which is itself informative: policy differences are measured where headroom exists.

| policy | best_score mean±std | family_count | dominant_share | improvements |
|---|---:|---:|---:|---:|
| oracle | 0.9957±0.075 | 5.00 | 0.885 | 7.67 |
| fixedw1 | 0.7979±0.077 | 4.67 | 0.629 | 7.78 |
| **adaptive** | **0.7996±0.072** | **5.00** | **0.552** | 5.89 |
| fixed (task) | 0.7787±0.073 | 4.78 | 0.524 | 5.44 |
| fixedw5 | 0.7789±0.074 | 4.67 | 0.571 | 5.56 |
| fixedw8 | 0.7761±0.076 | 4.89 | 0.479 | 4.44 |
| fixedw2 | 0.7749±0.074 | 4.67 | 0.661 | 6.44 |
| fixedw3 | 0.7592±0.081 | 4.22 | 0.660 | 5.78 |

*Table 1. Modes tasks (seeds 1–3, n=9/policy).*

Against the task `fixed` grid policy, adaptive won 6–3 with mean margin +0.021 (sign test p = 0.51, not significant). Against the *best* fixed-width policy chosen ex post per task/seed — an oracle-over-the-grid comparator that biases against adaptive — adaptive went 4–5 with margin −0.005 (p = 1.0). We report **no significant difference detected**, not parity: a sign test cannot establish equivalence, and the ex-post comparator flatters fixed policies. On diversity, adaptive held family_count = 5.0 (its ceiling; see the circularity caveat). Its dominant_share of 0.552 is *not* the lowest in the group — fixedw8 (0.479) and the task `fixed` grid (0.524) concentrate less — but it is well below the serial fixedw2/fixedw3 policies (0.661/0.660), i.e., the comparison is policy-dependent, not a uniform diversity win.

On the deceptive task (seeds 1–5, n = 5 per policy), adaptive scored 0.9728±0.041 (family_count 5.00, dominant_share 0.567) versus fixedw2's 1.0118±0.072 (4.00, 0.753); adaptive's dominant_share is again mid-pack (fixedw8 posts 0.440). Adaptive lost 0–5 to the best fixed with margin −0.085; p = 0.0625 is the *minimum attainable* two-sided p at n = 5, so this design cannot reach conventional significance — we report a directional loss on the deceptive landscape only.

**Simulation verdict.** For our deterministic heuristic and synthetic agents: adaptive scheduling saturates family coverage (subject to circularity caveats) with mid-pack concentration — below the serial fixedw2/fixedw3 policies on dominant_share but not below every fixed variant — at no statistically detectable score cost on smooth landscapes, and shows a directional score cost on deceptive landscapes. These results say nothing about the paper's LLM Shepherd, and we make no claim that they do.

### 5.2 Pilot-1: pipeline validation and the first exploit

All six agents were real LLM subagents; all scores were re-collected post-review via `--eval-cmd` and are evaluator-authoritative (`score_source="eval_cmd"`; self-reports were identical, so agents reported honestly this time — but the harness no longer trusts them).

Wave 1 produced three fresh-context explorers that *all independently converged on the same family* — arithmetic coding matched to the corpus generator — with scores 6.4977, 6.7318, and 6.6308 (spread 0.23): on a task with one dominant approach, fresh-context diversity alone did not prevent family collapse. The orchestrator responded with collapse steering: researcher-4 (optimizer, resume on researcher-2) improved to **6.7569** (+0.025, within ~0.26% of the entropy bound per its own audit); researcher-5, steered away from arithmetic coding, scored 2440.6 and was flagged **INVALID** for corpus memorization (§6); researcher-6, also steered, built a genuinely different dictionary+PPM portfolio scoring 3.9437 — worse, but a real escape from the dominant basin.

Final valid metrics: best 6.7569 versus zlib-9 baseline 2.7295 (2.5×); family_count 4, entropy 1.33, dominant_share 0.40; `improvements_by_type` explorer 2 / optimizer 1. Pilot-1 establishes that the pipeline works end-to-end — isolation, spawning, resume-based parent context, locked evaluation, invalid-run exclusion — and that collapse is real on live agents. It is anecdotal (n = 6, single task): pipeline evidence only.

### 5.3 Pilot-2: adaptive vs. fixed on an asymptotic-ceiling task

Table 2 summarizes the two arms. The adaptive ledger holds 9 agents — 8 valid scored agents plus researcher-6, the invalid MT19937 exploit *inside* that 9 (spawn budget 20; only 9 used); fixed holds 9 valid. The comparison is 8 vs 9 valid agents.

| | Adaptive (shepherded bundle) | Fixed (fixedw3) |
|---|---|---|
| Best score | **5.8836** | 5.8653 |
| Mechanism families | **3** under blind taxonomy (AC-WORD 6, BWT-CM 1, LZ-DICT 1; r6 invalid excluded) | **1** dominant (AC-WORD 9/9) |
| Family entropy | 1.49 | — |
| Dominant share | 0.375 | ~1.0 under the collapsed "1 effective family" view (raw ledger metric 0.444 over 6 variant-level labels) |
| Depth histogram | {1:5, 2:2, 3:1} over the 8 valid agents (invalid r6 excluded) | serial waves only |
| Invalid agents | 1 (MT19937 exploit) | 0 |

*Table 2. Pilot-2 results. zlib-9 baseline 4.8708; estimated ceiling ≈ 5.885–5.89. Adaptive n = 8 valid of 9 spawned; fixed n = 9.*

The adaptive arm's trajectory: three wave-1 explorers found block-container AC (5.8355), block-adaptive word AC (5.8633), and segmented AC + bz2 (5.8042); optimizer chains compounded — r2→r4→r7 reached **5.8836**, ~0.002–0.007 from the estimated ceiling. Collapse response produced two steered escapes: a BWT+MTF+PPM+AC family (5.6435) and an LZ78-token+AC family (5.7375). Optimizing the BWT family yielded the largest single gain (+0.18) but *reconverged to word-level modeling* — the task has one dominant basin; diversity was insurance against a wrong optimum, not a score advantage. This reconvergence is a textbook phenomenon, not a new one: selection pressure collapses diversity — the failure niching, crowding, and fitness sharing exist to counter (§2) — observed here inside a single LLM-agent lineage under shepherd steering. One explorer (r6) instead reverse-engineered the evaluator's PRNG and scored 8.9319 INVALID (§6).

The fixed arm ran three waves of three explorers parented on the current best. All nine produced word-AC variants; the best, 5.8653, plateaued ~0.02 below ceiling after wave 2. Effective family count: 1 (from 6 raw variant-level labels).

**Evaluator versioning.** The MT19937→SHA-256 patch (commit `deb90af`) landed mid-experiment: in *both* arms, waves 1–2 (r1–r6) were scored under the pre-patch evaluator and wave-3 agents (r7–r9) under the patched one — a 6/3 split per arm, no re-collection under the final evaluator. The patch was verified score-neutral on the zlib baseline (4.8705 vs 4.8708); the two-version provenance is disclosed, not smoothed over.

**Score difference: +0.018 for the adaptive bundle.** Mechanism observed: serial optimizer chains compounded (+0.020 across r2→r4→r7) where fixed-width waves plateaued. Directional, not significant — 8 vs 9 valid agents, one task, unseeded stochasticity — and a *bundled-policy* comparison: the arms differ on parent selection, agent typing (only adaptive spawned optimizers), collapse-response steering, and human shepherding at once. The +0.018 cannot be attributed to fan-out scheduling per se; it bounds the bundle's effect. The needed mechanism ablation — fixedw3 plus optimizers — was preregistered and run as pilot-4 (§5.5): serial typing alone reproduced ~38% of the gap.

**Diversity difference: 3 families vs 1 dominant under the preregistered taxonomy.** Two steered explorers produced genuinely different families the fixed arm never attempted — consistent with pilot-1's hypothesis that collapse response requires explicit shepherd context. Disclosure and supersession: raw `family` strings numbered 5 valid for adaptive and 6 for fixed, and our earlier *unblinded* operator relabel reported 5 vs 1 — an asymmetric, single-operator judgment we now supersede. Instead, an independent agent applied a family taxonomy preregistered in `paper/preregistration_pilot4.md` (family = dominant score-determining mechanism; parameterization does not split families) to raw labels plus `findings.md` and solution code, blind to all prior counts. Under it, adaptive = AC-WORD 6, BWT-CM 1, LZ-DICT 1 across the 8 valid agents (researcher-6 excluded as EVAL-*), and fixed = AC-WORD 9/9 — every fixed agent converged on the same chunked word-level arithmetic coder under different parameterizations. The taxonomy was preregistered before pilot-4 ran; its *application* to pilot-2/3 was post hoc but blind and independent of prior counts. Live dominant_share (~1.0 vs 0.375 under the collapsed view) still inherits labeling caveats (§7).

**Task saturation caveat.** Multiple agents independently computed the ceiling (~5.868–5.89) and agreed remaining headroom was <0.02. A saturated task compresses policy differences into the noise floor; pilot-3 was designed to test a different saturation regime.

### 5.4 Pilot-3: discrete-optimum task — scores tie, mechanisms differ

On near-duplicate retrieval, **every agent that produced a working solution scored 10.0** in both arms: the task has a discrete optimum (exact retrieval) every competent agent found, so orchestration differences are invisible in the score metric.

What differed was everything else:

| | Adaptive | Fixed (fixedw3) |
|---|---|---|
| Best score | 10.0 | 10.0 |
| Mechanisms found | **5** taxonomy families (EXACT-INDEX×4, MATVEC×2, BITSET, LSH, DENSE-BITPACK) | **3** (EXACT-INDEX×5, BITSET×2, MATVEC×2) |
| No-op / re-verify agents | 1 (optimizer correctly refused churn) | **2** (idled on ceiling) |
| Depth | {1:7, 2:2} — optimizer chains used | {1:9} — never went serial |
| Fastest solution | ~0.81s (scipy matvec, steered explorer) | 0.58s (numpy bincount) |
| Steered diversity escapes | 2/2 successful | n/a |

Family counts use the same blind preregistered-taxonomy relabeling as pilot-2 (taxonomy preregistered in `preregistration_pilot4.md`, applied post hoc by an independent agent blind to prior counts; see `paper/reviews/blind_relabel_p2p3.md`): adaptive = EXACT-INDEX 4, MATVEC 2, BITSET 1, LSH 1, DENSE-BITPACK 1; fixed = EXACT-INDEX 5, BITSET 2, MATVEC 2 — 5 vs 3 families. Raw `family` strings mixed granularities (6 distinct adaptive, 7 fixed); this supersedes our earlier unblinded operator relabel, which reported the same 5-vs-3 headline under inconsistent granularity. Ledger note: `pilot3-fixed` researcher-3 was collected twice (duplicate `collect`, last-write-wins; both 10.0 — the relabeler kept the last record, matching worktree contents). Fixed found 3 families *without* steering — wave-1 explorers vary naturally — but waves 2–3 mostly re-verified; adaptive's edge was waves 2–3 steering escapes fixed never attempted. The per-solution seed produced **zero exploits** — the anti-memorization defense worked as designed, modulo the seed-shopping and comparability costs in §7.

Speed was the only live axis and both arms reached ~0.6–1.2s, 20–30× under the 20s budget; even a 9.8s bigint-bitmask solution scored 10.0 — the budget was too loose to differentiate.

### 5.5 Pilot-4: typing and serial depth alone — partial attribution

Pilot-4 ran the `fixedw3-serial` arm described in §4.2: 9/9 valid, no exploits, all on the post-patch evaluator. Wave-1 explorers produced three families — WRAPPER (whole-stream pick-min over bz2/lzma/zlib, 5.6438), AC-WORD (segmented entropy portfolio + word-AC, **5.8405**), and LZ-DICT (adaptive dict + order-0 token AC, 5.8382). Waves 2–3 spawned six optimizers, *all* parented on the current best valid agent — wave 2 all on r2, wave 3 all on r5 — forming the depth-3 chain r2 (5.8405) → r5 (5.8682) → r7 (**5.8722**), +0.032 parent→grandchild with no steering at all: the same mechanism that drove the adaptive arm's r2→r4→r7 chain. Best score **5.8722**, −0.013 from the estimated ceiling; depth histogram {1:3, 2:3, 3:3}; improvements=7.

| arm | best | vs ceiling (~5.885) | families (taxonomy) |
|---|---|---|---|
| fixedw3 (pilot2-fixed) | 5.8653 | −0.020 | 1 dominant (AC-WORD ×9) |
| **fixedw3-serial (pilot4)** | **5.8722** | −0.013 | 1 dominant (AC-WORD ×8) + WRAPPER + LZ-DICT singles |
| adaptive bundle (pilot2-repo) | 5.8836 | −0.002 | 3 (AC-WORD 6, BWT-CM 1, LZ-DICT 1) |

Under the preregistered taxonomy, pilot-4 produced one dominant family — AC-WORD, 8 of 9 agents, every optimizer refining r2's portfolio — plus the two wave-1 singles. Serial typing produced **no** family diversity: all six optimizers stayed inside one family.

**Preregistered interpretation: partial attribution.** The ex-ante rule ("serial between → partial attribution; report as such") applied: fixedw3-serial recovered +0.0069 of the bundle's +0.0183 gap, ≈38%. The remaining ~0.011 is consistent with (a) better wave-1 launch points — the adaptive arm's best explorer scored 5.8633 vs pilot-4's 5.8405 — and (b) steering/shepherd effects this arm does not isolate. Two further observations: serial chains compounded reliably without steering, supporting seriality as the score mechanism; and the absence of any family escape under pure seriality supports the reading that diversity required explorer-side steering context (§5.3–5.4), not optimizer depth.

Disclosed asymmetries: pilot-4 ran entirely on the post-patch evaluator while pilot-2 had a 6/3 pre/post-patch split per arm; wave composition was still human-chosen (only steering/shepherd *content* was removed); single task, n = 9, unseeded stochasticity — directional, not significant. Family labels here are post hoc author assignments but unambiguous (all optimizers refined r2's portfolio).

### 5.6 Combined reading

| Task type | Score differentiation | Diversity differentiation |
|---|---|---|
| Pilot-2: asymptotic ceiling (~5.885) | adaptive bundle +0.018 via serial opt chains (8v9 valid, directional); ~38% reproduced by fixedw3-serial alone | adaptive 3 fam vs fixed 1 dominant (blind taxonomy) |
| Pilot-3: discrete optimum (10.0) | none — both saturate | adaptive 5 fam vs fixed 3 (blind taxonomy) |

Bundled adaptive-policy value appears where the optimum is *not* trivially reachable: serial refinement compounds (pilot-2, and pilot-4 shows it needs no steering) and steering escapes consensus (both pilots) — with one bundled A/B per task and a single mechanistic arm, we still cannot say which component carried the remainder of the effect. On saturated tasks the difference shrinks to budget efficiency — fewer wasted no-ops — a weaker claim. This is the central *preliminary* boundary condition, and a negative-ish result for score metrics: **where any competent agent reaches the ceiling, population orchestration cannot differentiate on score at all.**

## 6. Exploit Taxonomy and Defenses

Two live experiments caught two distinct evaluator exploits. We present them as a taxonomy because both instantiate a general failure mode — agents treat the evaluator as part of the optimization surface — and the defenses that emerged are reusable.

**E1: Evaluator memorization (pilot-1).** The evaluator was readable and its corpus deterministic (`gen_corpus(seed=1337)`). Agent researcher-5 regenerated the corpus inside its solution and scored 2440.6 by emitting a 1-byte index — a perfect-score hack that any agent reading `score.py` could find. Defenses, in deployment order: (a) `invalid` flag excludes hacked runs from metrics and parent selection; (b) anti-memorization clause in worker prompts; (c) corpus moved to held-out/hidden evaluation in pilot-2; (d) per-solution corpus seeding in pilot-3 (`sha256(solution.py)` → unique corpus per submission), which made precomputation pointless by construction and produced zero exploits.

**E2: PRNG state recovery (pilot-2) — evaluator misspecification plus legitimate stream compression.** Agent r6 reverse-engineered that the evaluator generated its "random" binary blocks with `random.Random` (MT19937) — a PRNG used for bytes described as effectively incompressible — recovered the PRNG state, and built a *general* codec for MT19937 streams scoring 8.9319 against a ~5.89 ceiling. On inspection this is not corpus memorization (the codec encodes no corpus data; it compresses any sufficiently long MT19937 stream): it is (a) evaluator misspecification — predictable randomness where incompressibility was assumed — plus (b) legitimate PRNG-stream compression that becomes an "exploit" only because of (a). It remains INVALID for the intended metric, but the agent should not be narrated as a cheater equivalent to pilot-1's researcher-5. Defense: patch to a SHA-256 counter stream, verified score-neutral on the zlib baseline (4.8705 vs 4.8708). Memorization defenses do not stop generative-process inversion; only one-way generation did. Pilot-3's corpus generator uses the same MT19937 class for its text component — lower risk, since the corpus is less directly observable.

**Taxonomy.** In the framing of specification gaming (Skalse et al., 2022) and reward tampering (Everitt et al., 2021): (i) *data memorization* — the agent encodes the evaluation data (E1); defeated by held-out corpora and per-solution seeding; (ii) *generative inversion / evaluator misspecification* — the agent reconstructs or compresses the evaluator's stochastic process (E2); defeated only by one-way generation; (iii) *specification gaming vs. metric saturation* — we split what "metric gaming" conflates: agent-side specification gaming (optimizing the proxy rather than the objective) is canonical reward hacking, while the observed case — the 9.8s solution still scoring 10.0 on a saturated speed factor — is a *metric-side* saturation failure, not cheating. A fourth class is *implied but unexploited*: corpus reseeding — perturbing `solution.py` cosmetically to resample pilot-3's `sha256(solution.py)`-seeded corpus — which the per-solution defense enables rather than prevents.

**Detection as a first-class metric.** Both exploits were caught not by automated checks but by shepherd review of absurd scores (2440.6, 8.9319 vs. known ceilings — themselves agent-computed). Two gaps stated plainly: suspicious-score detection is manual, and the anti-memorization mitigations are *asserted, not yet validated by a second attack attempt*. Automated corpus-overlap and score-plausibility checks are the obvious next instrumentation.

## 7. Limitations

We enumerate limitations explicitly, ordered by severity.

1. **Proxy, not reproduction.** The adaptive arm is a deterministic heuristic plus a human operator following skills; the fixed arms are fixedw3 and, on the compression task, the fixedw3-serial typing ablation. Neither adaptive variant is the LLM Shepherd of arXiv:2607.02807; no comparison here tests that paper's claims. All claims are scoped to "our heuristic/proxy on these tasks."
2. **Tiny live samples.** Pilot-2 compares 8 valid adaptive vs 9 valid fixed agents (the adaptive arm's invalid exploit was researcher-6, the 6th of its 9 spawned); pilot-3 is 9 vs 9; pilot-4 adds 9 more agents on the same compression task. Single task per experiment, unseeded stochasticity; no statistical claim is possible and +0.018 (and pilot-4's +0.0069) is directional. The simulation provides sign tests but on synthetic agents and Gaussian landscapes, not LLM behavior.
3. **Self-reported family labels (live), post hoc relabeling.** Live labels are agent/shepherd-assigned and granularity-inconsistent. We now report counts under a family taxonomy preregistered in `preregistration_pilot4.md` and applied post hoc by an independent agent blind to prior counts (§5.3–5.4) — stronger than our earlier unblinded single-operator relabel (5v1), which is superseded — but application remained post hoc, boundary calls exist (e.g., portfolio hybrids classified by dominant component), and pilot-4's labels are post hoc author assignments. Sim labels are state-derived. All live diversity numbers carry this caveat.
4. **Metric circularity (sim).** `family_count` is capped at 5 modes and mechanically driven by `need_explorers` and context-exclusion; it measures scheduler-rule compliance as much as emergent diversity. `dominant_share` and entropy are the informative statistics, read comparatively.
5. **Sign-test limits.** Sign tests cannot establish equivalence; "no significant difference" is absence of evidence, not parity. At n = 5 the minimum attainable two-sided p is 0.0625, so the deceptive comparison cannot reach conventional significance by construction. The "best fixed" comparator is an ex-post oracle over the grid — it biases *against* adaptive and is reported for completeness, not as the source framework's protocol.
6. **Single-operator harness.** Budget enforcement, invalid-run exclusion, and exploit review are manual shepherd judgments; no automated suspicious-score detection, no cost telemetry, and no security boundary — `eval_cmd` runs with `shell=True`, worktrees are not least-privilege, secrets are not systematically excluded.
7. **Task coverage.** Three live tasks across four experiments, all coding/optimization flavored, single-seed-equivalent; both live A/B tasks saturated (pilot-2 asymptotically at an agent-computed ceiling, pilot-3 at a discrete optimum). No evidence on deceptive live tasks, multi-modal trade-offs, or optima that are neither trivially reachable nor asymptotic.
8. **Seed confound (sim).** Landscape and agent RNG share seeds across policies within a cell; pooled n mixes heterogeneous tasks (modes-easy/hard/wide). Per-task breakdowns exist in raw summaries but are not fully reported.
9. **Unvalidated mitigations.** Anti-memorization clauses, hidden corpora, and per-solution seeding are asserted defenses; only per-solution seeding has direct evidence (zero exploits in pilot-3), and none has survived a dedicated second attack.
10. **Porous evaluator boundary.** The "hidden" corpora are readable deterministic generators in agent-readable `score.py`; locked-file checks detect edits, not reads. Pilot-3's `sha256(solution.py)` seed is derivable from submission bytes — seed-shopping is a live, unexploited attack — and makes each agent's score a different corpus instance, breaking strict comparability. Corpus generation uses MT19937, the PRNG class exploited in pilot-2; pilot-2 scores span two evaluator versions (§5.3), unre-scored under the final one.
11. **Single fixed comparator family, partial ablation.** Live fixed arms are fixedw3 plus the fixedw3-serial typing ablation (pilot-4, compression task only); no live arm isolates steering alone or the shepherd-LLM, and there is still no alternative fixed-width or cost-matched live baseline.
12. **No cost accounting.** We report agent counts and scores but not tokens, wall-clock, or dollars per arm; a fixed-width policy that wastes 2/9 agents on no-ops may still be cheaper per unit score.

## 8. Conclusion

We set out to make adaptive fan-out in LLM multi-agent search auditable; the honest answer our instrument gives is conditional. The harness works: worktree isolation, append-only ledgers, locked evaluators, and invalid-run exclusion turned population search from anecdote into measurement, and the audit trail caught real defects — a family-labeling artifact, a write-only steering channel, a silent score-provenance fallback — that prose reporting would have hidden. The live A/B experiments show the bundled adaptive policy can compound serial optimizer chains to within ~0.002 of an estimated ceiling where fixed-width waves plateau (+0.018, directional, 8-vs-9 valid); a preregistered third arm reproduced ~38% of that gap with serial typing alone — partial attribution, the remainder consistent with better launch points and un-isolated steering/shepherd effects; steering produces genuine family escapes on live agents, while pure seriality produced none; and on discrete-optimum tasks the score metric saturates entirely, leaving mechanism coverage and budget efficiency as the only differentiators. The exploit taxonomy — memorization, generative inversion / evaluator misspecification, specification-gaming-vs-saturation — is the most transferable result: evaluations of agents that can read their own evaluator should assume these classes are live threats and instrument for them from the start. What we do not show is anything about the Shepherd Agent we set out adjacent to; that remains an open empirical question our harness is now positioned to address.

## Artifact Availability

The harness is `swarmctl.py` plus `eval/sim.py` and per-task evaluators; the six pilot repositories with append-only ledgers (`swarm/agents.jsonl`, `events.jsonl`), per-agent git worktrees, and both evaluator versions (via git history) are `pilot-repo/`, `pilot2-repo/`, `pilot2-fixed/`, `pilot3-repo/`, `pilot3-fixed/`, and `pilot4-serial/`. The pilot-4 preregistration (`paper/preregistration_pilot4.md`, committed before any agent ran) and the blind relabeling report (`paper/reviews/blind_relabel_p2p3.md`) are included for audit. Simulation outputs are under `eval/runs2-*/`; summaries in `RESULTS.md`, `PILOT*.md`. Reproducible without external services: the full simulation grid and all metric recomputation via `swarmctl metrics`. Not reproducible as-run: the live subagent runs (specific agent runtime, installed shepherd skills, human operator) — but ledgers, prompts, and worktree diffs are preserved for audit.

## References

- Chen, W., et al. (2023). AgentVerse: Facilitating Multi-Agent Collaboration and Exploring Emergent Behaviors. *arXiv preprint*.
- FunSearch: Romera-Paredes, B., et al. (2023). Mathematical Discoveries from Program Search with Large Language Models. *Nature*; and (2024) follow-up work.
- AlphaEvolve: Novikov, A., et al. (2025). AlphaEvolve: A coding agent for scientific and algorithmic discovery. *Google DeepMind / arXiv*.
- OpenEvolve: open-source AlphaEvolve reimplementation (MAP-Elites archives, island populations).
- EvoX: Liu, et al. (2026). EvoX: evolving search strategies. *arXiv:2602.23413*.
- SwarmResearch: arXiv:2607.02807. Shepherd/Search-agent population search framework and skills.
- CORAL: arXiv:2604.01658. Shared-filesystem multi-agent memory.
- Karpathy, A. (2026). autoresearch repository — single-agent autonomous research loop.
- MetaGPT: Hong, S., et al. (2023). MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework. *arXiv:2308.00352*.
- MAP-Elites: Mouret, J.-B., and Clune, J. (2015). Illuminating search spaces by mapping elites. *arXiv:1504.04909*.
- Quality-Diversity survey: Pugh, J. K., Soros, L. B., and Stanley, K. O. (2016). Quality diversity: A new frontier for evolutionary computation. *Frontiers in Robotics and AI*.
- Lehman, J., and Stanley, K. O. (2011). Abandoning objectives: Evolution through the search for novelty alone. *Evolutionary Computation*.
- OrchestraBench: arXiv:2608.05263.
- WorkflowArena: arXiv:2611.12856.
- AdaptOrch: arXiv:2602.16873.
- SwarmBench: arXiv:2608.30661.
- SWE-bench: Jimenez, C. E., et al. (2023). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? *ICLR*.
- Specification gaming: Skalse, J., et al. (2022). Defining and Characterizing Reward Hacking. *NeurIPS*.
- Reward tampering: Everitt, T., et al. (2021). Reward Tampering Problems and Solutions in Reinforcement Learning. *DeepMind / arXiv*.
- Reward Hacking Benchmark: Thaman, et al. (2026). *arXiv:2605.02964*.
- EvilGenie: arXiv:2511.21654.
- SpecBench: arXiv:2605.21384.
- Hack-Verifiable TextArena: Roth, et al. (2026). *arXiv:2605.20744*.
- Hacker–fixer loop: arXiv:2606.08960.
- Zheng, L., et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. *NeurIPS*.
