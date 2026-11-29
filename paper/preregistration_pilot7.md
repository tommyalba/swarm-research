# Preregistration addendum: pilot-7 `fixedw3-reactivesteered`

Written **before** pilot-7 runs. Timestamp: 2026-11-29. Isolates the last
unexplored cell of the steering design space: pilot-5's steering was a
*deterministic always-on* rule (every wave-2/3 explorer got family-exclusion
context); the adaptive arm's steering was *reactive* (collapse-response
shepherd judgment). Pilot-7 makes steering **signal-gated** while holding
everything else fixed.

## Arm spec

- Repo: `pilot7-reactive/` — identical `prompt.md` and post-patch `task-eval/`
  to `pilot5-steered`. Budget 9, maximize, compression task.
- All 9 agents are **explorers** (no optimizer type anywhere).
- Waves 1–3: 3 explorers each, parented on the current best valid agent —
  identical structure to fixedw3/pilot-5.
- Wave-1 explorers: no context (identical to all prior arms).

## Reactive steering rule (decided now, applied mechanically)

After each wave completes, before spawning the next, compute two signals
from the ledger (valid agents only):

- **collapse**: ≥ 2/3 of valid completed agents share the single most
  common mechanism family (provisional operator-assigned family labels,
  same granularity the shepherd used in pilot-5).
- **stagnation**: the wave's best valid score ≤ the best valid score before
  that wave (no improvement at the wave boundary).

If **either** signal fires, all explorers in the next wave receive the
identical exclusion-context string used in pilot-5 ("Already explored
families … Explore a different mechanism."). If **neither** fires, the next
wave's explorers receive **no context** (identical to fixedw3).

This can diverge from pilot-5 in either direction: pilot-5 steered wave-3
unconditionally; pilot-7 steers wave-3 only if a signal fired after wave-2.

## Preregistered analysis

Primary: best valid score vs the four existing arms (fixedw3 5.8653,
fixedw3-serial 5.8722, fixedw3-steered 5.8810, adaptive 5.8836).
Secondary: mechanism-family counts under the preregistered blind taxonomy
(independent relabel after completion); no-op rate; which waves actually
received steering (reported transparently); depth histogram (expected all
explorer depths 1→2→3 as in pilot-5).

Interpretation (decided now):

- reactive ≈ steered >> others → signal-gated steering suffices; the
  always-on rule was not necessary; lazy shepherd works.
- reactive ≈ fixedw3 → pre-emptive steering carries the effect; waiting for
  a collapse/stagnation signal arrives too late.
- reactive > steered → timing/targeting beats blanket exclusion.
- reactive between fixedw3 and steered → partial attribution, report as such.

## Disclosed asymmetries

- Provisional family labels at decision time are operator-assigned (not the
  blind taxonomy) — same limitation the adaptive arm's shepherd had; final
  counts use the blind relabel.
- The reactive rule is executed by the Devin orchestrator acting as
  shepherd — it simulates, but is not identical to, a human shepherd or the
  adaptive arm's full collapse-response policy (which also adjusted width
  and parent choice).
- n=9, single task, unseeded stochasticity — directional only.
- Runs entirely on the post-patch SHA-256 evaluator (as pilots 4–6).
