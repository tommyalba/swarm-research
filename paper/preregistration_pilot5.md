# Preregistration addendum: pilot-5 `fixedw3-steered`

Written **before** pilot-5 runs. Timestamp: 2026-11-27. Completes the 2×2
decomposition of the pilot-2 bundled-policy confound:

| arm | typing (optimizer agents) | steering context | shepherd judgment |
|---|---|---|---|
| fixedw3 (pilot2-fixed) | no | no | no |
| fixedw3-serial (pilot4) | yes | no | no |
| **fixedw3-steered (pilot5)** | **no** | **yes** | no |
| adaptive bundle (pilot2-repo) | yes | yes | yes |

## Arm spec

- Repo: `pilot5-steered/` — identical `prompt.md` and `task-eval/` (post-patch
  SHA-256 evaluator) to `pilot2-fixed`. Budget 9, maximize.
- All 9 agents are **explorers** (no optimizer type anywhere).
- Waves 1–3: 3 explorers each, parented on the current best valid agent —
  same wave/parent structure as fixedw3.
- **Steering channel**: every explorer spawned in waves 2 and 3 receives a
  `--context` naming the mechanism families already represented in the ledger
  (same mechanism as `context_for_explored` in `eval/sim.py`):
  "Already explored families (do not repeat these exact approaches): <list>.
  Explore a different mechanism."
  Wave-1 explorers get no context (identical to fixedw3).
- No collapse-response decisions beyond this deterministic rule, no family
  exclusion beyond the context string, no human judgment calls per agent.

This isolates the steering *channel* (family-exclusion context to explorers)
while holding typing, width, and parent-on-best fixed.

## Preregistered analysis

Primary: best valid score vs the three existing arms.
Secondary: mechanism-family counts under the preregistered taxonomy (blind
relabel by independent agent after completion); no-op rate; depth histogram
(expected all depth 1 — explorer-only).

Interpretation (decided now):
- steered ≈ adaptive >> others → steering context is the main driver of both
  score and diversity; typing/seriality secondary.
- steered ≈ fixedw3 << adaptive → steering alone insufficient; bundle synergy
  or shepherd judgment required.
- steered between → partial attribution, report as such.

## Disclosed asymmetries

- Runs entirely on post-patch evaluator (pilot-2 had 6/3 pre/post split).
- "Steering" here is a deterministic always-on rule for waves 2–3, not the
  adaptive arm's reactive collapse-response — a deliberately simplified
  isolate; reactive-vs-fixed steering is itself a variable.
- n=9, single task, unseeded stochasticity — directional only.
