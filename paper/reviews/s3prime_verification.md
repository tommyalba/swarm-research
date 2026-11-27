# Stage 3' Verification — draft_v1.md vs editorial_decision_s3.md

Reviewer: verification subagent. Method: full re-read of revised draft; every quantitative claim cross-checked against `pilot2-repo|pilot2-fixed|pilot3-repo|pilot3-fixed|pilot-repo/swarm/agents.jsonl` + `events.jsonl` + `state.json`, `PILOT.md`/`PILOT2.md`/`PILOT3.md`/`RESULTS.md`, `eval/sim.py`, `pilot2-*/task-eval/score.py`, and pilot-repo git history (patch commit `deb90af`, 2026-11-27 06:37:15 UTC).

## Mandatory fixes

**1. "lowest dominant_share" claim — PASS.**
§5.1 (draft_v1.md:111) now states adaptive's 0.552 "is *not* the lowest in the group — fixedw8 (0.479) and the task `fixed` grid (0.524) concentrate less — but it is well below the serial fixedw2/fixedw3 policies (0.661/0.660)." Table 1 values match `RESULTS.md:55-64` exactly (fixedw8 0.479, fixed 0.524, fixedw5 0.571 — correctly not cited as lower since 0.571 > 0.552). Deceptive-task claim ("mid-pack", fixedw8 0.440) matches `RESULTS.md:75-80`. No remaining "lowest" language (grep clean).

**2. Pilot-2 n — PASS.**
Ledger confirms exactly 9 unique agent_ids in `pilot2-repo` (r1–r9; spawn+result row pairs), r6 `invalid: true` (MT19937, score 8.9319) inside the 9 → 8 valid. `pilot2-fixed`: 9 agents, all valid. Draft states this consistently at §4.2 (:82), §5.3 (:127), Table 2 note (:138), §5.5 (:175), §7.2 (:197), abstract, and conclusion. Comparison framed as "8 vs 9 valid" throughout. PILOT2.md:3-6,18 corrected identically ("9 agents total — 8 valid + researcher-6; no 10th agent").

**3. §1 arXiv:2607.02807 characterization — PASS.**
§1 (:13) now claims only one evaluated result (adaptive fan-out beats fixed width×depth, "its Table 2, 4/5 task wins"), states branch-per-agent isolation "is a design rationale, not an isolation-wins finding — the paper's own fixed-scaling ablation found that *sharing* a git history between agents outperformed fully independent agents," and that explorer/optimizer separation "is a steering mechanism never ablated as an outcome." This matches the domain reviewer's source-verified findings (s3-domain.md:13) exactly, including the shared-git-history ablation detail and the unreproducible-LLM-Shepherd caveat.

**4. §3 fixed-policy description vs `run_fixed` — PASS.**
Draft :62: "depth-1 spawns `w` explorers on `main`; deeper levels spawn `w` optimizers on the top-`w` agents; leftover budget goes to one partial final optimizer wave." `eval/sim.py:231-276` confirms verbatim: `depth == 1` → explorers on `("main", None)`; `depth > 1` → `top_agents(agents, width)` parents, `agent_type = "optimizer"`; remainder budget → one partial wave at `depth_count + 1`. The phantom `dominant_share=1.0` collapse trigger is gone. Live `fixedw3` description (explorer-only, waves of 3 on current best) matches `pilot2-fixed` ledger (all 9 agents `type=explorer, depth=1`; wave-2/3 `parents` point at then-best r2/r5).

**5. Bundled-policy confound — PASS.**
Abstract (:5): "cannot be attributed to fan-out scheduling alone, since the arms differ on several bundled mechanisms." §5.3 (:146): "+0.018 cannot be attributed to fan-out scheduling per se; it bounds the bundle's effect," naming parent selection, typing, steering, shepherding, and citing the source's minimal-harness ablation. §7.11 (:206) adds "Single fixed comparator, no ablation." No remaining text attributes +0.018 to scheduling alone (grep for "adaptive scheduling" finds only correctly-scoped sim/heuristic uses).

**6. Raw vs relabeled family counts — PASS.**
Pilot-2 (§5.3 :148, Table 2 :132): adaptive 5 valid raw labels (6 incl. invalid r6's `prng-state-recovery`), fixed 6 raw variant-level labels collapsed to "1 effective" — verified against ledgers (fixed distinct family strings: chunked-wordmodel-ac, chunked-ac-context-literals, deinterleave-wordac-bz2, channel-separated-segmented-ac, segment-merged-channel-ac, segmented-multicodec-ppm-wordac = 6). `swarmctl metrics` on pilot2-fixed reproduces dominant_share 0.4444 over the 6 raw labels, matching Table 2's "raw ledger metric 0.444." Pilot-3 (§5.4 :167): raw distinct strings 6 adaptive / 7 fixed verified (fixed r3 duplicate collect is last-write-wins → `exact-inverted-index-postings`, leaving 7 distinct). Both sections state "post hoc, unblinded, single-operator — the same person who ran the shepherd — no pre-registered taxonomy" and flag adaptive ~3 under consistent labeling.

**7. Evaluator-boundary limitations — PASS.**
§4.2 (:82) discloses readable-generator caveat and budget asymmetry (verified `state.json`: adaptive 20, fixed 9). §7.10 (:205) covers readable `score.py` generators, locked-file checks detecting edits not reads, `sha256(solution.py)` seed-shopping, broken cross-agent comparability, and MT19937-class corpus generation. Pre/post-patch split disclosed at §5.3 (:144) and §7.10 — verified: patch `deb90af` committed 06:37:15 UTC; in both arms r7–r9 branches contain the patch (pilot2-repo r7/r8 merged master post-patch, r9 base = deb90af; pilot2-fixed r7/r8/r9 merged master at 13:39 +0700), r1–r6 pre-patch → 6/3 split per arm; `swarmctl.py:429` runs `--eval-cmd` with `cwd=wt`, so each agent was scored by its branch's evaluator copy. "No re-collection under the final evaluator" consistent with single `agent_collected` events per agent.

**8. MT19937 reclassification + taxonomy + refs — PASS.**
§6 E2 (:186) reframes r6 as "evaluator misspecification plus legitimate PRNG-stream compression," explicitly "not corpus memorization" and "should not be narrated as a cheater equivalent to pilot-1's researcher-5." Taxonomy (:188) splits class (iii) into agent-side specification gaming vs metric-side saturation (the 9.8s→10.0 case). Skalse et al. 2022 and Everitt et al. 2021 cited in §2 (:44), §6 (:188), and References (:236-237).

**9. Artifact Availability — PASS.**
Section present (:213-215): names `swarmctl.py`, `eval/sim.py`, all five pilot repos with ledgers/worktrees/evaluator versions via git history, `eval/runs2-*/`, and honestly marks live subagent runs as not reproducible-as-run.

**10. Framing — PASS.**
Abstract now ends "preliminary boundary conditions" and "pilot-scale evidence for workshop or arXiv-tier venues" (venue fit explicit). "Four experiments" claim gone; abstract enumerates "one deterministic synthetic-landscape simulation (four tasks, eight policies) plus three live pilots." Contribution 3 (:19) says "Preliminary boundary conditions."

**11. PILOT2.md n fixes — PASS.**
PILOT2.md:3-6, 18, 49, 77 all reflect 9-total/8-valid adaptive, 9 valid fixed, "no 10th agent," 8-vs-9 comparison, and the pre/post-patch evaluator split (:83-86).

## New defects / residual nits (item 12)

No blocking errors found. Two minor wording imprecisions introduced or left by the revision:

- **N1 (minor):** §7.2 (:197) says "the adaptive arm's *9th slot* produced the invalid exploit." The invalid agent is researcher-6, the 6th spawned; the ledger holds 9 agents total. "9th slot" is confusing next to §4.2/§5.3's correct "inside that 9 (no 10th agent)" framing. Suggest "one of its 9 slots."
- **N2 (minor):** §3 (:62) describes sim `adaptive` waves as mixing "explorers parented on `main` ... and optimizers on top-scoring parents." In `need_explorers` waves the parented slots are typed `explorer` (sim.py:339), not optimizer; optimizers appear only in non-explorer waves (:343). The run_fixed half of the sentence is exact; the adaptive half is approximately right but mislabels the parented-slot type during explorer waves.

Residual moderate items from the decision (not mandatory): informal bibliography entries remain (OpenEvolve, Karpathy/autoresearch, bare arXiv entries); "Qin et al. (2026)" is resolved (absent). Table 2's "5 relabeled" for adaptive equals its raw valid count — internally consistent given the "~3 under consistent labeling" caveat, but a reader must reach §5.3 prose to see that relabeling did not actually reduce the adaptive count.

## Verdict

**Pass.** All 11 mandatory fixes are correctly implemented and every spot-checked number traces to ledgers, source docs, sim code, or git history. The two nits above are cosmetic and do not affect any claim's correctness.
