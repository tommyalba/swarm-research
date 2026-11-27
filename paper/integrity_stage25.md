# Stage-2.5 Integrity Report — draft_v1.md

**Verdict: PASS-WITH-NOTES**

The draft is unusually well-discenced: nearly every quantitative claim traces to RESULTS.md, PILOT*.md, or the `agents.jsonl` ledgers, and hedging language ("directional, not significant", "no significant difference detected, not parity") matches the actual statistical power of the experiments. Two numeric/wording defects found (policy count, sim n phrasing); no fabrication detected.

## Check 1 — Numeric faithfulness

Denominator: ~60 extracted quantitative claims (scores, counts, p-values, percentages, LOC, budgets, dates, line counts). All verified against RESULTS.md / PILOT.md / PILOT2.md / PILOT3.md / ledgers unless noted.

| Draft claim | Source value | Status |
|---|---|---|
| Adaptive 5.8836 vs fixed 5.8653 (+0.018) | PILOT2 identical; diff = 0.0183 | OK |
| "five mechanism families versus one" | PILOT2: families 5 vs effective 1 | OK |
| swarmctl.py ~625 lines | `wc -l` = 625 | OK |
| Sim tasks dims/budgets (5/30, 8/40, 6/36, 3/30) | RESULTS.md §Setup identical | OK |
| Sim seeds 1–3 modes, 1–5 deceptive | RESULTS.md identical | OK |
| Table 1 all 8 policy rows (0.9957±0.075 … 0.7592±0.081) | RESULTS.md table identical | OK |
| adaptive vs task-fixed 6–3, +0.021, p=0.51; vs best-fixed 4–5, −0.005, p=1.0 | RESULTS.md identical | OK |
| Deceptive: adaptive 0.9728±0.041 (5.00, 0.567) vs fixedw2 1.0118±0.072 (4.00, 0.753); 0–5, −0.085, p=0.0625 min attainable | RESULTS.md identical | OK |
| Pilot-1: 6 agents, scores 6.4977/6.7318/6.6308, spread 0.23, r4 6.7569 (+0.025, ~0.26% from bound), r5 2440.6 INVALID, r6 3.9437, zlib 2.7295 (2.5×), family_count 4, entropy 1.33, dominant 0.40, improvements explorer 2/opt 1 | PILOT.md identical (all re-collected via eval_cmd; ledger confirms) | OK |
| Pilot-2: 9 scored/arm, 10th adaptive invalid; wave-1 scores 5.8355/5.8633/5.8042; r7 5.8836 ~0.002–0.007 from ceiling; BWT 5.6435, LZ78 5.7375; r6 8.9319; +0.020 chain r2→r4→r7; +0.18 BWT gain; fixed best 5.8653 plateau ~0.02 below ceiling | PILOT2.md + pilot2-repo/agents.jsonl identical | OK |
| Pilot-2 metrics: entropy 1.49, dominant 0.375, depth {1:5,2:2,3:1} | PILOT2.md identical | OK (see P2 note on depth sum) |
| Pilot-3: ceiling 10.0, naive baseline 8.3056, formula `10×P@5×sqrt(min(1,20s/t))`, hidden 20k corpus, sha256(solution.py) seeding, 5 vs 3 mechanisms with same agent-ID relabeling, no-ops 1 vs 2, depths {1:7,2:2} vs {1:9}, fastest 0.81s vs 0.58s, both ~0.6–1.2s = 20–30× under 20s budget, 9.8s solution scored 10.0 | PILOT3.md + ledgers identical | OK |
| zlib-9 baselines 4.8708 (pilot-2) / patch-neutral 4.8705 vs 4.8708 | PILOT2.md identical | OK |
| **Abstract: "four tasks and seven policies"** | §4.1 + Table 1 enumerate **8** policies (oracle, adaptive, task-fixed, fixedw{1,2,3,5,8}) | **MISMATCH** |
| **§4.1: "modes tasks ran seeds 1–3 (n = 9 runs per policy per task)"** | RESULTS.md: n=9/policy **pooled across the 3 modes tasks** (3 seeds × 3 tasks); per task per policy n=3. §7 item 8 correctly says "pooled n mixes heterogeneous tasks" | **MISMATCH** (wording; internal tension with §7.8) |

## Check 2 — Citation existence

Denominator: 14 distinct arXiv IDs + 8 author-year citations.

- All draft citations appear verbatim in `paper/related_work.md` (the related-work section is essentially a copy of it — acceptable but note zero added synthesis).
- Format-plausible YYMM.NNNNN throughout. Known-real: arXiv:1504.04909 (MAP-Elites), arXiv:2308.00352 (MetaGPT); FunSearch (Nature 2023), AlphaEvolve (Novikov et al. 2025), SWE-bench (ICLR 2023), MT-Bench/Zheng et al. 2023, Lehman & Stanley 2011, Pugh et al. 2016, AgentVerse (Chen et al. 2023) all check out.
- **Unverifiable (INSUFFICIENT-EVIDENCE):** arXiv:2602.23413 (EvoX), 2604.01658 (CORAL), 2605.02964, 2605.20744, 2605.21384, 2606.08960, 2607.02807 (the source paper itself — internal to this project), 2608.05263, 2608.30661, 2611.12856, and 2511.21654 (EvilGenie). These are future-dated IDs I cannot confirm externally; they are internally consistent and presumably real within the project's 2026 timeframe. "Qin et al. (2026)" QD survey is vague (no venue/ID). "Karpathy autoresearch (March 2026)" unverifiable.
- Reference list duplicates AgentVerse (Chen et al. 2023) twice (lines 211 and 219) and lacks arXiv IDs for most entries — bibliography is informal.

## Check 3 — Claim-evidence mapping

- All empirical claims map to pilot/sim results. Strongest language: "we caught two distinct evaluator exploits" (supported — both in ledgers: researcher-5 score 2440.625, researcher-6 score 8.9319, both flagged invalid), "steering produces genuine family escapes on live LLM agents" (supported, n=2 steered escapes in pilot-2).
- No "significant"/"proves"/causal overreach found. Every comparative claim is explicitly bounded ("directional, not significant", "no significant difference detected, not parity", "single task", "self-reported labels").
- One borderline: §5.5 "which still favors adaptive" re budget efficiency rests on n=1 vs n=2 no-op counts — the draft itself labels it "a weaker claim", acceptable.
- §5.3 "the task has one dominant basin" is an interpretive claim; supported by agent ceiling audits but is inference, mildly stronger than raw data — tolerable.

## Check 4 — Internal consistency

- Table 1 vs RESULTS.md: identical values and ordering. Table 2/3 vs PILOT2/PILOT3: identical.
- Family counts consistent: sim modes adaptive 5.00 (§4.1 circularity caveat ↔ §7.4 consistent); pilot-2 "5 vs 1 effective" consistent across abstract/§5.3/Table 2/§5.5; pilot-3 "5 vs 3 mechanisms" consistent.
- "four experiments" (abstract/contributions) = 1 sim + 3 live; §5 has matching subsections. OK.
- Limitations (§7) cover the big threats: proxy-not-reproduction (1), tiny n / no stats (2), self-reported labels (3), metric circularity (4), sign-test limits incl. n=5 floor p=0.0625 (5), manual invalid-exclusion + shell=True + no cost telemetry (6), task coverage (7), seed confound (8), unvalidated mitigations (9), no cost accounting (10). Comprehensive — arguably the strongest section.
- Minor tension: §4.1 "n=9 per policy per task" vs §7.8 "pooled n" (see Check 1).

## Check 5 — AI-research failure modes

- **Fabricated results?** NOT SUSPECTED. Every headline number independently reproduced from ledgers (spot-checked all four `agents.jsonl`).
- **Shortcut reliance?** NOT SUSPECTED. Statistics (exact sign tests, min-attainable-p reasoning) are correctly applied; the draft reports its own negative/null results prominently.
- **Methodology fabrication?** NOT SUSPECTED. The v1→v2 harness corrections (lineage-inherited labels, write-only context, silent score fallback) are documented in RESULTS.md/findings.md and match draft §4.1/§7 descriptions.
- **Citation fabrication?** INSUFFICIENT-EVIDENCE for the 26xx/2511 arXiv IDs (cannot verify externally); formats and attributions internally consistent.

## Fix list

**P0 (blocking):** none.

**P1 (should-fix):**
1. Abstract: "seven policies" → eight (oracle, adaptive, task-fixed, fixedw{1,2,3,5,8}).
2. §4.1: "n = 9 runs per policy per task" → clarify pooled n: "3 seeds × 3 modes tasks = n=9 per policy pooled; n=3 per task" — currently contradicts §7 item 8 and overstates per-task power 3×.
3. References: de-duplicate AgentVerse entry; add arXiv IDs/venues for the 26xx citations or mark them clearly; resolve "Qin et al. (2026)" to a specific venue/ID.

**P2 (nice-to-have):**
4. Table 2 depth histogram {1:5, 2:2, 3:1} sums to 8 for 10 agents — clarify whether the invalid agent is excluded (PILOT2 source has the same ambiguity).
5. §5.1 "cluster between 0.76 and 0.80" — fixedw3 is 0.7592; write "0.759–0.800" or "~0.76–0.80".
6. Related Work is near-verbatim `related_work.md`; consider adding one sentence of synthesis differentiating this draft's framing (not required for integrity).
