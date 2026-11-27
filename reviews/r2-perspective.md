# Re-Review Report — Perspective Seat (Round 2)

- **Reviewer**: Peer Reviewer 3 (Perspective — evaluation integrity, specification gaming, deployment)
- **Round**: R2, post-revision verification
- **Date**: 2026-11-27
- **Scope**: Verify my Round-1 Critical (W1) + Major (W2–W5) findings and assigned roadmap items (M8, M9, M10; M3/M7 partially mine; S4, C3). Checked `swarmctl.py`, `eval/sim.py`, `pilot-repo/swarm/agents.jsonl`, `RESULTS.md` v2, `PILOT.md` corrections.

---

## Verdict on Round-1 Findings

### W1 (Critical) — Pilot scores bypass `--eval-cmd` — **ADDRESSED (with residual gaps)**

`cmd_collect` (`swarmctl.py:424-438`) now runs `--eval-cmd` FIRST and treats it as authoritative: `score_source="eval_cmd"`, and the self-reported value is preserved as `reported_score` (line 458). All six pilot agents were re-collected — `agents.jsonl` records 22-23 confirm `score_source="eval_cmd"` for all six, with `reported_score` equal to `score` in every case (agents reported honestly this time; the bypass is now structurally closed on the happy path).

Residual gaps vs. M8 acceptance criteria:
- **Evaluator provenance is thin**: `eval_res.stdout`, `stderr`, and `returncode` are never persisted — only the parsed score. No artifact hash, no evaluator version pin. An operator cannot audit *what* the evaluator output, only that a number was parsed.
- **Silent fallback re-opens the hole**: if `eval_cmd` runs but yields no parseable score, `score_source="eval_cmd_failed"` is set but `score` remains `None`, and lines 436-438 then fall back to commit/findings self-reports. A crashed or malformed evaluator silently degrades to the exact self-report path this fix was meant to kill. Fallback should require an explicit flag or mark the record non-authoritative.
- `eval_cmd` is run via `shell=True` (`swarmctl.py:426`) — acceptable since it is operator-supplied, but undocumented.
- Sim runs still collect with no `--eval-cmd` at all (`eval/sim.py:206,362`); sim scores remain `score_source="commit"`. Defensible (sim scores are computed by the harness itself), but the provenance story is now inconsistent between sim and live paths and should be stated.

### W2 (Major) — Evaluator/task boundary permits corpus memorization — **PARTIALLY**

- Anti-memorization clause added to `worker_prompt` (`swarmctl.py:288`): "Do not memorize, special-case, or embed the evaluator's data/generator outputs; the solution must implement a genuine general method."
- BUT: `task-eval/score.py` still exposes `gen_corpus(seed=1337)` readably; no held-out corpus, no private seeds, no randomized inputs, no separate evaluator process; `solution.py` still executes inside `score.py`'s trust boundary. The ex-ante validity criterion is still undefined.
- `RESULTS.md:108-109` and `PILOT.md:54-58` now honestly state mitigations are "asserted, not yet validated by a second attack attempt" — the disclosure is correct, the fix is not.

### W3 (Major) — INVALID exclusion manual, post-hoc, masks exploitability — **PARTIALLY**

- `invalid_reason` flag exists; `invalid_agents` list now emitted by `compute_metrics` (`swarmctl.py:533`); `invalid`/`invalid_reason` fields recorded per-agent.
- Still missing: dual all-agent vs. valid-only metric tables (invalid agents are filtered from every reported quantity at line 482), no invalid-attempt *rate* field (derivable but not reported), no automated suspicious-score/corpus-overlap check, no sensitivity analysis (invalid-as-zero / invalid-as-failure), no stated policy on whether invalid runs may parent or consume budget.
- The invalid rate here is 1/6 = 16.7% of budget — exactly the population-share problem I flagged; it remains unquantified in the reports.

### W4 (Major) — Mitigations asserted, not validated — **NOT ADDRESSED (correctly disclosed)**

The anti-memorization clause exists only in the *current* `worker_prompt`; all six executed prompts in `agents.jsonl` predate it (verified: no "Do not memorize" in any recorded prompt). No post-fix pilot rerun, no ablation, no held-out-eval result exists. The docs now say so explicitly — honest, but the substantive gap stands.

### W5 (Major) — Cost accounting not decision-grade — **NOT ADDRESSED**

- `budget` is still stored (`swarmctl.py:145`) and reported in metrics (line 520) but **never decremented or enforced** — `cmd_spawn` has no budget check; a seventh spawn succeeds identically.
- No token/dollar cost, wall-clock runtime, retry/timeout, or operator-time fields anywhere in `compute_metrics` or the ledger.
- `loc_changed` still sums additions+deletions across `solution.py` AND `findings.md` (`diff_numstat`, `swarmctl.py:222-236`) — the 478 LOC mean still conflates code and documentation churn.
- No single-agent or fixed-width cost-normalized baseline added.
- `improvements_by_type` (line 532) was added — that addresses M7/R2's mechanism-attribution item, not cost.

### W6 (Minor) — Stakeholder governance — **NOT ADDRESSED**. No permission model, secret policy, merge/rollback, or invalid-run appeal/audit section in PILOT.md/task_plan.md.

### W7 (Minor) — Family labels manual/granularity-dependent — **PARTIALLY**

Sim now derives family from solution `mode` state, not agent-writable findings (`eval/sim.py:56-57,206`) — the v1 measurement artifact is fixed and disclosed in RESULTS.md:25-27. Live pilot family labels remain agent/self-reported; PILOT.md:40-41 discloses this. No labeling rubric, independent labels, or taxonomy-sensitivity analysis — M3's core requirement unmet, but the sim-side defect is repaired.

---

## Roadmap Items (my assignments)

| Item | Status | Notes |
|---|---|---|
| M8 score provenance (Critical) | **PARTIALLY→mostly addressed** | eval_cmd authoritative + re-collection done; missing evaluator stdout/exit-code/artifact-hash persistence and safe failure semantics (silent self-report fallback on eval failure) |
| M9 evaluator boundary + validated mitigations | **NOT ADDRESSED** | Clause added only; no held-out eval, no ex-ante validity criterion, no validation rerun |
| M10 invalid-run accounting | **PARTIALLY** | `invalid_agents` metric added; no dual metric views, no automated checks, no sensitivity analysis |
| M3 family metric | **PARTIALLY** | Sim labels now state-derived (real fix); live labels still self-reported, disclosed |
| M7 mechanism attribution | **ADDRESSED (code)** | `improvements_by_type` computed (`swarmctl.py:507-513`); RESULTS.md:80-83 reports explorer 2 / optimizer 1 |
| S4 cost telemetry | **NOT ADDRESSED** | Budget still unenforced; no cost/runtime fields |
| C3 governance section | **NOT ADDRESSED** | |

---

## Remaining Evaluation-Integrity Gaps (ranked)

1. **Eval-failure fallback silently restores self-report scores** (`swarmctl.py:435-438`). Highest-priority residual: the Critical fix has a bypass-on-error mode. Require `--allow-self-report-fallback` or mark `eval_cmd_failed` records as unscored.
2. **No evaluator provenance artifact**: stdout/stderr/exit code/artifact hash of the eval run are discarded. Record them in the agent record.
3. **Mitigations unvalidated**: the anti-memorization clause is a prompt instruction — the weakest possible control — and the readable `gen_corpus(seed=1337)` boundary is unchanged. A second attack attempt under the new prompt is the minimum evidence needed.
4. **Invalid-run accounting still selected-sample**: metrics report only valid agents; the 16.7% invalid rate and its effect on family/diversity denominators are invisible in the headline tables.
5. **Cost/budget still nominal**: budget unenforced at spawn; no runtime/token/cost telemetry; LOC still conflates code+docs.
6. **`eval_cmd` via `shell=True` and sim/live provenance inconsistency** — minor, worth documenting.

## Overall Verdict

The Critical finding (W1) is substantively fixed on the happy path and verified in the ledger — all six scores now carry `score_source="eval_cmd"` and self-reports are preserved for cross-checking. However, the fix is incomplete at the edges (silent fallback, no evaluator artifact persistence), and the Major cluster (W2–W5) is mostly untouched: mitigations remain unvalidated, invalid accounting remains partial, and cost telemetry/budget enforcement are absent. The v2 documents are commendably honest about these gaps (RESULTS.md "Known limitations", PILOT.md "Post-review corrections"), which is the right posture — but honesty about a gap is not closure of it. **The packet is improved but not yet decision-grade on measurement integrity; M8 needs a small follow-up patch, and M9/M10/S4 remain open.**
