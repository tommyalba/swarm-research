# Editorial / Journal-Fit Review — s3 (EIC seat)

**Manuscript:** "Instrumented Verification of Adaptive Fan-Out in LLM Multi-Agent Search: A Controlled A/B Study" (`paper/draft_v1.md`, 234 lines)
**Reviewer seat:** Editorial / journal-fit. Scope: positioning clarity, honest scoping vs. overclaiming, contribution coherence, venue fit, abstract/intro claim-to-evidence mapping.
**Supporting audit:** RESULTS.md, PILOT.md, PILOT2.md, PILOT3.md, all five `swarm/agents.jsonl` ledgers (spot-checked), `paper/integrity_stage25.md` (verdict PASS-WITH-NOTES; P1 fixes verified applied in current draft — "eight policies" correct at abstract line 5, pooled-n phrasing fixed at §4.1, "0.759–0.800" fixed at §5.1).

## Findings

### Critical
None.

### Major

**M1 — Venue fit must be stated, and the honest answer is workshop/arXiv-tier, not main-track.** The live evidence base is n=9 scored agents per arm on a single task per experiment, with unseeded agent stochasticity, self-reported family labels, manual exploit review, and no cost telemetry. Every quantitative live claim is correctly hedged ("directional, not significant"), but the hedging does not change the evidentiary weight: this is a methods-plus-pilots paper. It fits NeurIPS/ICML *workshops* (agentic systems, ML systems, reproducibility), arXiv, or a systems venue's short-paper track. It does not fit a main-conference research track in current form. The manuscript never says this; an editorial letter should state the intended venue class explicitly so reviewers calibrate correctly. Relatedly, there is **no artifact availability / reproducibility statement** anywhere in the draft — for a paper whose core contribution is an instrument, the absence of a repository URL, license, or "available upon request" line is a genuine gap, not a stylistic one.

**M2 — Contribution 3 ("empirical boundary conditions") is thinner than contributions 1, 2, and 4, and the abstract slightly overstates its settledness.** The boundary-condition story rests on two live tasks, both of which *saturated* on score (pilot-2 asymptotically, pilot-3 at a discrete optimum). The one positive scheduling result — +0.018 via serial optimizer chains — is explicitly directional, on a task whose ceiling was agent-computed, with n=9/arm and no replication. The paper's own §5.5 generalizes to "orchestration value appears where the optimum is not trivially reachable," which is a reasonable *hypothesis* supported by two pilot observations, not an established boundary condition. The body is honest about this; the abstract's phrase "the boundary conditions it reveals" (and contribution bullet 3's declarative framing) reads marginally more settled than the evidence. Recommend softening to "preliminary boundary conditions" or "two-task boundary evidence," or adding one sentence in the abstract acknowledging the boundary claims rest on two saturating tasks. This is the single place where claim-to-evidence mapping at the abstract level is weakest.

### Minor

**m1 — Related Work is near-verbatim `related_work.md` with thin synthesis.** The "Our Delta" subsection is good, but the four preceding subsections read as a literature dump; several paragraphs end without tying back to the harness's specific mechanism. One or two sentences of positioning per subsection would strengthen the journal-fit signal without adding length. (Carried over from integrity P2.)

**m2 — Bibliography is informal.** Many references lack arXiv IDs or venues (Qin et al. 2026 unresolved; "Karpathy autoresearch (March 2026)" unverifiable; OpenEvolve has no citation at all; FunSearch's dual 2023/2024 entry is loose). The 26xx/2511 arXiv IDs cannot be externally verified (integrity Check 2, INSUFFICIENT-EVIDENCE). For arXiv this is tolerable; for a workshop it will draw reviewer comments. At minimum, resolve "Qin et al. (2026)" to a venue and give OpenEvolve a citable reference.

**m3 — Table 2 depth histogram {1:5, 2:2, 3:1} sums to 8 for 9 scored agents.** The invalid agent's exclusion is implied but never stated in the table note; a reader doing arithmetic will trip. One parenthetical fixes it. (Integrity P2, still open.)

**m4 — Title slightly overpromises.** "A Controlled A/B Study" is accurate about the *protocol* but a casual reader will infer replicated, powered comparisons. Consider "Pilot A/B Study" or keeping the title and letting the abstract's scope sentence carry the weight — defensible either way, but the current pairing is the kind of thing a hostile reviewer will screenshot.

**m5 — Simulation contributes mostly a null result, presented honestly.** Adaptive shows no significant score difference vs. fixed on smooth landscapes and a directional loss on deceptive ones. This is correctly reported and is itself informative, but the paper should say explicitly in §5.1 or §5.5 that the sim's role is mechanism validation (scheduler auditability, harness self-correction story) rather than policy evidence — otherwise readers may over-credit the 8-policy × 4-task grid as supporting the live A/B.

**m6 — "Four experiments" framing blurs evidence tiers.** Abstract/contributions count 1 sim + 3 live pilots as "four experiments," but pilot-1 is pipeline validation with no control arm, not an A/B. The contribution bullet already says "(two coding tasks plus one pipeline-validation pilot)," which is accurate; consider mirroring that distinction in the abstract's "four experiments" phrasing to avoid a reviewer charging inconsistency.

## What the editorial seat endorses

- **Honest scoping is exemplary and internally consistent.** The proxy-not-reproduction disclaimer appears in the abstract, §1, §3, §5, §7.1, and §8 without drift. Integrity report found zero fabrication and the ledgers corroborate every headline number spot-checked (5.8836/5.8653, 8.9319 INVALID, 2440.625 INVALID, pilot-3 all-10.0 with 5-vs-3 mechanism relabeling matching agents.jsonl).
- **The contribution framing is coherent** once venue is fixed: instrument + protocol + boundary evidence + exploit taxonomy is a legitimate workshop-paper package. The taxonomy (memorization / generative inversion / metric gaming) is the most transferable element and is well-evidenced by two live catches.
- **The negative-ish results are reported with correct statistical hygiene** (min-attainable-p reasoning at n=5, ex-post oracle comparator disclosed as biased against adaptive, sign-test limits stated). This is the behavior the venue should reward.

## Verdict

**Minor Revision** — conditional on venue class. For a workshop or arXiv-tier systems/replication venue: the paper is close; fix M1 (state venue fit + add artifact statement) and M2 (soften boundary-condition language in abstract), plus minors. For a main-track conference: this would be **Major Revision** at best — the live evidence base needs replication across tasks/seeds and automated exploit detection before scheduling-policy claims can carry a main-track weight. Do not let the hedged language obscure that distinction; the paper's integrity is its strength and should not be diluted by venue inflation.

## ≤200-word summary for author

The manuscript is unusually disciplined: every quantitative claim traces to ledgers and RESULTS/PILOT files, hedging is consistent from abstract through limitations, and the explicit disclaimer that "adaptive" is a deterministic proxy — not the Shepherd Agent of arXiv:2607.02807 — is maintained without drift. The instrument-plus-exploit-taxonomy package is a coherent contribution for a workshop or arXiv-tier systems/replication venue. Two editorial issues block clean acceptance: (1) no artifact availability statement for a paper whose core claim is an instrument; (2) the abstract's "boundary conditions it reveals" slightly overstates evidence that rests on two saturating live tasks with n=9/arm and directional-only score differences — soften to "preliminary" or acknowledge the two-task basis. Related work needs one sentence of synthesis per subsection; bibliography lacks IDs/venues for several citations including an unresolved "Qin et al. (2026)." Verdict: Minor Revision at workshop/arXiv tier; Major Revision if aimed at a main conference, where replicated live evidence and automated exploit detection are prerequisites.
