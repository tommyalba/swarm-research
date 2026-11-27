# Stage 3 Editorial Decision — draft_v1.md

Panel: EIC (Minor), Methodology (Major), Domain (Major), Perspective (Major), Devil's Advocate (Reject-as-venue-manuscript).
Aggregate: **Major Revision** — proceed to Stage 4 revision, then Stage 3' verification re-review.

## Consensus Major findings (must fix in Stage 4)

1. **Factual errors (all verified):**
   - §5.1 "lowest dominant_share" claim is false: fixedw8 (0.479/0.440) and fixed (0.524) undercut adaptive (0.552/0.567). Table 1 contradicts the prose.
   - Pilot-2 n misstated: adaptive ledger = 9 agents, 8 valid (researcher-6 invalid). Manuscript/PILOT2.md imply "9 scored + 1 invalid". Comparison is effectively 8 vs 9.
   - Source-claim misattribution (§1): arXiv:2607.02807 does NOT claim explorer/optimizer separation produces better outcomes, and its own ablation found shared git history outperformed independent agents — the draft's three-claim characterization is wrong on 2 of 3.
   - §3 system description diverges from sim code: `run_fixed` uses depth-1 explorers from main and depth>1 optimizers on top-w parents, not "waves of w explorers parented on current best"; `dominant_share=1.0` collapse trigger doesn't exist in sim.
2. **Confounded A/B:** live adaptive bundles parent selection + typing + steering + human shepherding; fixedw3 is explorer-only, never serial. +0.018 cannot be attributed to "adaptive fan-out" scheduling per se. Must be framed as a bundled-policy comparison; the paper's own scope section partially does this but results prose still says "adaptive scheduling."
3. **Family-count asymmetry:** pilot-2 fixed raw family_count=6 collapsed to "1 effective" while adaptive's AC variants counted separately; pilot-3 5-vs-3 rests on unblinded single-coder relabeling. Raw-vs-relabeled discrepancy must be disclosed with both numbers.
4. **Evaluator boundary porous:** pilot-2 "hidden" corpus is still a readable deterministic generator in score.py (SHA-256 patch didn't create a real hidden boundary); pilot-3 per-solution seed is seed-shoppable and breaks cross-agent score comparability; MT19937 corpus generator is the same PRNG class exploited in pilot-2. These belong in the exploit taxonomy/limitations.
5. **MT19937 reclassification:** better described as evaluator misspecification + legitimate PRNG-stream compression than equivalent to corpus memorization. Taxonomy class (iii) "metric gaming" conflates agent-side spec gaming with metric-side insensitivity; missing canonical refs (Everitt reward tampering, Skalse spec gaming).
6. **Missing artifact statement** — real gap for an instrument paper.
7. **Abstract overclaim:** "boundary conditions it reveals" → "preliminary boundary conditions"; "four experiments" blurs pilot-1's lack of control arm.

## Moderate findings (fix where cheap)

- Table 2 depth histogram sums to 8 for 10 agents — clarify invalid-agent exclusion.
- Sign-test pooling across heterogeneous tasks; pilot3-fixed duplicate collect (last-write-wins); speed-factor saturation; agent-computed ceiling circularity; Jaccard tie-breaking noise.
- Related work near-verbatim; add synthesis sentence; resolve "Qin et al. (2026)" and informal bibliography.
- Reconvergence finding should connect to niching/crowding/QD literature rather than claim novelty.
- State venue fit (workshop/arXiv-tier) explicitly.
- Pre/post-patch evaluator split in pilot-2 undisclosed — state which agents ran under which evaluator.

## DA constructive path (adopt as limitations, not resubmission blockers)

DA's resubmission demands (≥3 replicates, second fixed policy live, blinded labels, cost accounting) exceed workshop-tier scope. Adopt instead: explicit "single fixed comparator" limitation, disclose relabeling protocol, add cost/agent-count accounting where derivable from ledgers.

## Stage 4 revision priorities

P0 factual corrections → P1 scope/framing fixes → P2 polish. All edits to draft_v1.md only; source docs (PILOT2.md, RESULTS.md) get matching n corrections.
