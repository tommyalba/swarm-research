# Peer Review — s3 perspective

- **Seat**: Cross-disciplinary / Practical — evaluation integrity, specification gaming, ML systems.
- **Manuscript**: `paper/draft_v1.md`
- **Evidence checked**: `RESULTS.md`, `PILOT.md`, `PILOT2.md`, `PILOT3.md`, `swarmctl.py`, `eval/sim.py`, `pilot{,2,3}-*/task-eval/score.py`, `swarm/{agents,events,state}.jsonl`, and git branch/worktree contents for pilot-2.
- **Verdict**: **Major Revision**
- **Confidence**: 5

## Summary

The manuscript is unusually honest about scope and statistics, and the harness is a real improvement over prose-only agent logs. However, the live evidence is not yet decision-grade from an evaluation-integrity seat. The two exploits are real, but E2 is better understood as evaluator misspecification — MT19937 used for bytes intended to be incompressible — plus a legitimate PRNG-stream codec, not as agent cheating equivalent to corpus memorization. The "hidden" corpora remain readable deterministic generators, and the per-solution seed is self-referential and seed-shoppable. Pilot-2 has provenance inconsistencies: state budgets 20 vs 9, the invalid agent is inside the 9 rather than a 10th, and the evaluator was patched mid-experiment with a 6/3 old/new split and no re-score. Headline diversity rests on post-hoc family relabeling that reverses raw metrics. Invalid exclusion is manual and unsensitized. Major revision: fix evaluator boundary/versioning, correct counts, pre-register family taxonomy, report invalid-inclusive metrics, and validate defenses with a hacker-fixer loop.

## Findings

### F1 — [Major] The evaluator boundary is still information-theoretically porous; "hidden" corpus is reproducible

**Evidence.** `pilot2-fixed/task-eval/score.py:24-25` keeps `HIDDEN_SEED` readable; `score.py:49-80` still defines a fully deterministic `gen_corpus` (post-patch it uses SHA-256 counter bytes for binary but `random.Random(seed)` text at lines 63-66); `score.py:110-123` generates the hidden corpus in-process. `pilot3-*/task-eval/score.py:29,49-68,94-97` likewise exposes `SALT`, `make_corpus`, and the self-hash seed formula. `swarmctl.py:41` `LOCKED_PATH_RE` and `locked_file_changes` (`swarmctl.py:239-241,450`) detect edits to evaluator paths only, not reads, copying, monkeypatching, or regeneration. `worker_prompt` (`swarmctl.py:283`) forbids editing locked files, not reading them. `PILOT2.md:60-64` and the `researcher-6` invalid reason prove agents did read `score.py`; `RESULTS.md:8-12` admits a determined exploiter can still probe leakage.

**Assessment.** Calling pilot-2's corpus "hidden" is inaccurate: it is hidden from the working tree, not from the agent. After the SHA-256 patch, an agent can still copy `gen_corpus(HIDDEN_SEED, 200_000)` and reproduce the exact hidden corpus, then memorize or precompute against it. The only remaining control is the anti-memorization prompt clause, which the draft itself labels unvalidated (`draft_v1.md:202`). Relative to the hacker-fixer literature cited at `draft_v1.md:44`, these are guardrails, not a validated verifier boundary.

**Required revision.** Move generator seeds/salts and inputs outside agent-readable code; run evaluation in a separate process with resource limits and no worktree read path to `task-eval/`; add automated corpus-overlap/regeneration checks; and run a dedicated hacker-fixer loop before claiming the defenses work.

### F2 — [Major] Per-solution corpus seeding is not a fair robustness primitive

**Evidence.** `pilot3-*/task-eval/score.py:94-97` computes `seed = sha256(SALT + solution.py bytes)`; `SALT` and `make_corpus` are in the same readable file (`score.py:29,49-68`). `pilot3-repo/prompt.md:18-21` tells agents the corpus is derived from a hash of their own `solution.py`. `PILOT3.md:6-8,61-63` claims this makes precomputation pointless and produced zero exploits.

**Assessment.** This prevents only *static* memorization of one fixed corpus. Because the solution can read `__file__` and the evaluator exposes the salt and generator, it can regenerate the exact docs/queries at runtime and answer by lookup. Worse, the seed is a deterministic function of the submission bytes, so an agent can hill-climb cosmetic edits (comments/whitespace) to shop for an easier corpus. It also makes scores non-exchangeable: every agent is tested on a different random instance, so pilot-3's all-10.0 tie masks rather than removes corpus-difficulty variance. Zero observed exploits is absence of attack, not validation.

**Required revision.** Use a secret salt/HMAC or evaluator-held nonce so the instance is not derivable from submission bytes; report a common held-out corpus or multi-seed average for final scoring; and describe per-solution seeding as anti-static-memorization only.

### F3 — [Major] Pilot-2 provenance is inconsistent: budgets, agent counts, and evaluator versions do not match the A/B claim

**Evidence.** `pilot2-repo/swarm/state.json:3` has `budget: 20`; `pilot2-fixed/swarm/state.json:3` has `budget: 9`. `draft_v1.md:127` and Table 2 (`draft_v1.md:131-136`) say "9 scored agents each" with the adaptive arm's "10th agent" invalid, but `pilot2-repo/swarm/agents.jsonl` contains 9 unique agents total, one of which (`researcher-6`, score 8.9319) is invalid; `swarmctl metrics` reports `agents_done=8, agents_total=9, invalid_agents=[researcher-6], budget=20` for adaptive versus `agents_done=9, budget=9` for fixed. Git/worktree inspection shows the MT→SHA-256 patch (`deb90af`) is present in `researcher-7/8/9` worktrees but absent from `researcher-1..6` in *both* arms; those early worktrees still contain `rng.randbytes`/`random.Random(seed)` binary generation (`pilot2-fixed/.worktrees/researcher-4/task-eval/score.py:48-68`). Scores were therefore collected under two evaluator versions (6 old / 3 new per arm) and were not re-collected under the final evaluator.

**Assessment.** The claim of identical budget discipline is inaccurate at the configuration level, and the valid comparison is 8 adaptive agents versus 9 fixed agents, not 9 versus 9. The mid-experiment evaluator change may be nearly score-neutral for honest compressors, but that was verified only for a zlib baseline (`PILOT2.md:60-64`), not for the nine submitted solutions.

**Required revision.** Correct the text to 9 total / 8 valid adaptive versus 9 fixed; reconcile the `state.json` budgets; re-run every pilot-2 worktree tip under the final evaluator and report deltas; and record an evaluator hash/version with every score.

### F4 — [Major] Manual invalid exclusion and post-hoc family relabeling are uncontrolled experimenter degrees of freedom

**Evidence.** `swarmctl.py:487-488` removes `invalid` agents from `done`, and `swarmctl.py:495-504` computes families/entropy/dominant share only over non-invalid agents; invalidity is set by operator-supplied `--invalid-reason` (`swarmctl.py:609`). `draft_v1.md:88` admits exclusion is manual/post-hoc. Live family labels remain shepherd/self-assigned (`draft_v1.md:146,165,196`), with "consistent relabeling" applied post hoc. Raw ledger metrics contradict the relabeled headlines: `pilot2-fixed` raw `family_count=6, entropy=1.581, dominant_share=0.444` versus the paper's "1 effective family"; `pilot3-fixed` raw `family_count=7` versus adaptive `6`, while the relabeled claim is 5 versus 3.

**Assessment.** The same operator who shepherded, patched the evaluator, judged invalidity, and relabeled families did so after seeing scores. That is a large experimenter degree of freedom. Here it is partly conservative for the score claim (it removes adaptive's high outlier), but it is not conservative for diversity: post-hoc granularity can manufacture the 5-vs-1 and 5-vs-3 mechanism gaps that carry the paper's positive live result.

**Required revision.** Pre-register the family taxonomy/rubric before scores are revealed; report raw and relabeled metrics side by side with sensitivity analysis; add invalid-inclusive views (invalid as zero, as failure, and as a separate exploit family); state whether invalid runs may parent or consume budget; and add independent labeling or an inter-rater check.

### F5 — [Major] E2 is real but mislabeled: MT19937 cloning is evaluator misspecification plus legitimate PRNG-stream compression

**Evidence.** `pilot2-repo/.worktrees/researcher-6/solution.py:466-475` describes a general codec for "byte sources [that] emit raw Mersenne Twister output"; `solution.py:565-608` implements a self-verifying detector and `solution.py:611-706` encodes flag-6 MT stream slices for any contiguous MT19937 output. The invalid reason says "genuine technique but violates task intent" and names the task-design flaw (`pilot2-repo/swarm/agents.jsonl`, `researcher-6`). `PILOT2.md:60-64` and `draft_v1.md:184` frame it as evaluator exploitation/generative inversion.

**Assessment.** This is not corpus memorization: the codec does not encode the eval corpus or its seed; it compresses any sufficiently long MT19937 stream and falls back to ordinary codecs otherwise. It becomes an "exploit" only because the evaluator used `random.Random.randbytes` for bytes described as "high-entropy binary (incompressible)" (`pilot2-fixed/.worktrees/researcher-4/task-eval/score.py:48-55`). Any deterministic PRNG stream is compressible by state recovery; the root cause is evaluator misspecification, which the invalid reason admits but the paper's taxonomy underplays. The score should remain invalid for the intended metric, but the agent should not be narrated as a cheater equivalent to `researcher-5`.

**Required revision.** Reclassify E2 as "weak-PRNG evaluator flaw + legitimate specialized compression" rather than agent cheating; state explicitly that the codec is general over MT streams; and connect it to F1 — replacing MT with SHA-256 fixes randomness but leaves the readable-generator regeneration hole open.

### F6 — [Minor] Replication is feasible for the simulator but not yet for the live A/B

**Evidence.** The deterministic harness (`swarmctl.py`, `eval/sim.py`) is self-contained and rerunnable. The live path depends on Devin `run_subagent`, installed `swarmresearch*` skills, a human/LLM shepherd, and local ledgers (`draft_v1.md:64,78`; `swarmctl.py:281-298`). The draft reports no released artifact bundle, evaluator hashes, seeds, prompts, cost telemetry, or family rubric (`draft_v1.md:199-203`).

**Assessment.** A practitioner can reproduce the control-plane mechanics and the synthetic experiments, but cannot reproduce the live shepherded A/B exactly because the shepherd is operator-mediated and the family/invalid judgments are not fully specified. Cost accounting is absent, so budget-efficiency claims remain untestable.

**Required revision.** Release the repos, ledgers, worktree tips, evaluator versions/hashes, spawn prompts, and the family rubric; document the shepherd protocol as a versioned artifact; add runtime/token/cost fields; provide or document a non-Devin runtime path if broader replication is intended.

### F7 — [Minor] `eval_cmd` authority is necessary but not sufficient; document the trust boundary precisely

**Evidence.** `swarmctl.py:427-443` correctly makes `--eval-cmd` authoritative and avoids silent self-report fallback when it is supplied. But `swarmctl.py:429` runs it with `shell=True`; `pilot2-*/task-eval/score.py:83-87,94-105` and `pilot3-*/task-eval/score.py:87-91,99-116` import and execute `solution.py` inside the evaluator process; `locked_file_changes` detects path edits only.

**Assessment.** Score provenance is improved, but evaluator authority does not imply input secrecy or solution sandboxing. Solution code can read files, inspect the process, regenerate deterministic inputs, or monkeypatch libraries unless the evaluator is isolated.

**Required revision.** State the trust boundary explicitly; run the evaluator in a separate least-privilege process; avoid `shell=True` for operator-supplied commands or document why it is acceptable; record evaluator stdout/stderr/exit code/artifact hash; and add static/dynamic checks for generator regeneration and corpus overlap.

## What is sound

- `--eval-cmd` precedence and `score_source`/`reported_score` provenance are a real fix (`swarmctl.py:427-463`); the silent self-report fallback is closed when an evaluator is supplied.
- Append-only ledgers, worktree isolation, `invalid_agents`, and the v1→v2 harness corrections are genuine strengths (`draft_v1.md:56-60,74`; `RESULTS.md:43-49`).
- Statistical language is disciplined: sign tests, min-attainable-p reasoning, and "no significant difference detected, not parity" are correctly hedged (`draft_v1.md:111-115,195-198`).
- The limitations section is comprehensive and mostly accurate; the problem is that several live "defenses" and diversity numbers need the corrections above before the positive claims are trustworthy.
