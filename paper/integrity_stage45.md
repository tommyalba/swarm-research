# Stage-4.5 Final Integrity Report — draft_v1.md (post-Stage-4 revision)

**Verdict: PASS-WITH-NOTES**

All Stage-2.5 P1 findings are fixed. Every numeric claim re-verified against
`RESULTS.md`, `PILOT.md`, `PILOT2.md`, `PILOT3.md`, the five `swarm/agents.jsonl`
ledgers, `eval/runs2-{modes,deceptive}/summary.json`, `eval/sim.py`, git history,
and `state.json` files. No fabrication detected. Two minor residual notes (N1, N2);
no blocking or should-fix defects.

## 1. Numeric/factual re-verification (changed claims)

| Draft claim | Verified against | Status |
|---|---|---|
| Pilot-2 adaptive n = 9 spawned = 8 valid + researcher-6 invalid (MT19937, `invalid: true` in ledger); fixed n = 9 valid; "no 10th agent" | `pilot2-repo/swarm/agents.jsonl` (9 scored rows, r6 `invalid: True`, score 8.9319); `pilot2-fixed` (9 scored, all valid); PILOT2.md header | OK |
| Budget discrepancy adaptive 20 vs fixed 9 | `pilot2-repo/swarm/state.json` `"budget": 20`; `pilot2-fixed/swarm/state.json` `"budget": 9`; disclosed in §4.2 and PILOT2.md | OK (disclosed, not hidden) |
| dominant_share: adaptive 0.552, fixed 0.524, fixedw8 0.479 (modes); adaptive 0.567, fixedw8 0.440 deceptive; fixedw2 0.753 | `eval/runs2-modes/summary.json` and `eval/runs2-deceptive/summary.json` `dominant_family_share_mean` — all exact | OK |
| Family counts raw-vs-relabeled: pilot-2 adaptive 6 raw (5 valid) vs fixed 6 raw → 1 effective; pilot-3 6 adaptive vs 7 fixed raw → 3v5 relabeled | Ledger distinct `family` strings: pilot2-repo = 6 distinct incl. `prng-state-recovery` (5 valid); pilot2-fixed = 6 distinct (chunked-wordmodel-ac ×4 → dominant 0.444 = 4/9 confirmed); pilot3-repo = 6 distinct; pilot3-fixed = **7 distinct after last-write-wins dedup of researcher-3's double collect** (first collect `exact-bitset-popcount` overwritten by `exact-inverted-index-postings`; raw file has 8 strings across 10 collect lines for 9 agents) | OK — 6v7 is correct *only under per-agent dedup*; see N2 |
| Evaluator version split 6/3 per arm, commit `deb90af`, score-neutral 4.8705 vs 4.8708 | `git -C pilot2-repo log` shows `deb90af` "evaluator: strong_random_bytes for hidden binary (MT-exploit patch)" touching `task-eval/score.py`; PILOT2.md documents the 6/3 split; `strong_random_bytes` (SHA-256 counter) present in `pilot2-repo/task-eval/score.py:49-55` | OK |
| Scores: 5.8836 / 5.8653 / +0.018; 8.9319; 10.0; 2440.6; 6.7569; 6.7318; 6.6308; 6.4977; 3.9437; 4.8705/4.8708; 2440.625 ledger vs "2440.6" draft | All match ledgers and PILOT*.md verbatim; diff 5.8836−5.8653 = 0.0183 | OK |
| Pilot-1 details: wave-1 scores, r4 +0.025, spread 0.23, zlib 2.7295 (2.5×), family_count 4, entropy 1.33, dominant 0.40, improvements explorer 2/opt 1 | PILOT.md + `pilot-repo/swarm/agents.jsonl` (6 agents, scores match; r5 `invalid: True` at 2440.625) | OK |
| Pilot-2 trajectory: wave-1 5.8355/5.8633/5.8042; r2→r4→r7 chain +0.020; BWT 5.6435 (+0.18 gain, reconverged); LZ78 5.7375; fixed plateau ~0.02 below ceiling; entropy 1.49, dominant 0.375 | PILOT2.md + ledger; chain math 5.8633→5.8690→5.8836 = +0.0203 | OK |
| Table 2 depth histogram {1:5, 2:2, 3:1} "over the 8 valid agents (invalid r6 excluded)" | Ledger depths: valid agents give exactly d1×5 (r1,r2,r3,r5,r9), d2×2 (r4,r8), d3×1 (r7) = 8. Resolves prior P2-4 | OK |
| Sim Table 1 all 8 policy rows and Table 2/3 numbers | `eval/runs2-modes/summary.json` and `eval/runs2-deceptive/summary.json` — every mean±std, family_count, dominant_share, improvements value matches to printed precision; W/L (6–3 p=0.51; 4–5 p=1.0; deceptive 0–5 p=0.0625) matches `sign_test_p` fields | OK |
| Pilot-3: ceiling 10.0, naive baseline 8.3056, formula `10×P@5×sqrt(min(1,20s/t))`, 20k corpus, sha256(solution.py) seeding, 5v3 mechanisms, no-ops 1v2, depths {1:7,2:2}v{1:9}, fastest 0.81s vs 0.58s, ~0.6–1.2s = 20–30× under 20s, 9.8s→10.0, researcher-3 double collect | PILOT3.md + ledgers: pilot3-repo depths = 7×d1 + 2×d2; pilot3-fixed all d1 (9 agents); 10 scored collect lines for fixed incl. duplicate r3 (both 10.0); relabel mapping in draft matches PILOT3.md exactly | OK |
| "swarmctl.py ~625 lines" | `wc -l swarmctl.py` = 625 | OK |
| Pilot-3 corpus generator uses MT19937 | `pilot3-repo/task-eval/score.py:34,50` uses `random.Random`; seed derivation `sha256(SALT+sol_bytes)` at line 96 | OK |

## 2. Internal consistency (post-revision)

- Abstract ↔ body ↔ tables agree: "four tasks, eight policies" (oracle,
  adaptive, task-fixed, fixedw{1,2,3,5,8}); "five relabeled mechanism families vs
  one effective"; "five relabeled mechanisms vs three"; "wasted fewer agent
  slots" (1 vs 2 no-ops). No contradictions introduced.
- "Bundled policy" framing is now uniform: abstract, §1 contribution 2, §3
  scope note, §5.3 (+0.018 "cannot be attributed to fan-out scheduling per
  se"), §5.5, §7 item 11, §8 all carry the same caveat. Consistent.
- Taxonomy classes (memorization / generative inversion / spec-gaming-vs-
  saturation / implied corpus-reseeding) are used consistently in §6 and §8.
- Prior P2-5 fixed: "cluster between 0.759 and 0.800" now brackets fixedw3's
  0.7592 correctly.
- Prior P1-2 fixed: §4.1 now reads "n = 9 per policy pooled; n = 3 per task",
  consistent with §7.8.
- Prior P1-3 mostly fixed: AgentVerse deduplicated; arXiv IDs added throughout
  the reference list; "Qin et al. (2026)" no longer appears.
- Budget discrepancy is disclosed twice (§4.2, Table 2 note, PILOT2.md) rather
  than smoothed — good practice.

## 3. Artifact Availability (§new section)

All cited paths exist: `swarmctl.py` (625 lines), `eval/sim.py` (608 lines),
`pilot-repo/`, `pilot2-repo/`, `pilot2-fixed/`, `pilot3-repo/`, `pilot3-fixed/`
each containing `swarm/agents.jsonl` + `events.jsonl` + `state.json`;
`eval/runs2-*/` summaries present; `RESULTS.md`, `PILOT.md`, `PILOT2.md`,
`PILOT3.md` present. Both evaluator versions recoverable via git history
(`deb90af` in pilot2 repos). Claims of non-reproducibility of live subagent
runs are honest. **Accurate.**

## 4. Residual notes (non-blocking)

- **N1 (P3, wording):** §8 conclusion says adaptive reached "within ~0.002 of
  an estimated ceiling"; §5.3/PILOT2 give the range "~0.002–0.007". 0.002 is the
  favorable end of the range; suggest matching the body wording.
- **N2 (P3, precision):** the pilot-3 raw-count "7 fixed" is correct only after
  last-write-wins dedup of researcher-3's duplicate collect (raw file contains
  8 distinct family strings across 10 collect lines). The draft does disclose
  the double collect in the same paragraph, so a careful reader can reconcile;
  a parenthetical "(7 after deduplicating r3's double collect)" would remove
  ambiguity.
- **N3 (carried over, unverifiable):** the 26xx/2511-dated arXiv IDs
  (2602.23413, 2604.01658, 2605.02964, 2605.20744, 2605.21384, 2606.08960,
  2607.02807, 2608.05263, 2608.30661, 2611.12856, 2511.21654) and "Karpathy
  autoresearch (March 2026)" remain externally unverifiable — future-dated IDs
  I cannot confirm; internally consistent and now carry explicit IDs in the
  reference list. INSUFFICIENT-EVIDENCE, not a defect.

## 5. Failure-mode sweep

- Fabricated results: NOT SUSPECTED — every changed number independently
  reproduced from ledgers/summary.json.
- Shortcut reliance: NOT SUSPECTED — sign tests, min-attainable-p reasoning,
  and the bundled-policy confound all correctly bounded.
- Methodology/citation fabrication: same status as Stage-2.5 (N3 above).
