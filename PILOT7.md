# PILOT7 — `fixedw3-reactivesteered` (signal-gated steering)

Date: 2026-11-29. Preregistration: `paper/preregistration_pilot7.md`
(written before any data). Repo: `pilot7-reactive/` (public snapshot +
bundle under `artifacts/`).

## Design

Identical to pilot-5 (`fixedw3-steered`) except the steering *timing*:
family-exclusion context is applied **only when a preregistered signal
fires** — collapse (≥2/3 of valid agents share one mechanism family) OR
stagnation (wave best ≤ prior best). All 9 agents explorers, waves of 3
parented on current best, budget 9, post-patch SHA-256 evaluator,
authoritative `--eval-cmd` scores.

## Reactive-rule decisions (transparent log)

| boundary | signals | decision |
|---|---|---|
| after wave 1 | collapse: 3/3 agents word/token-AC family; no prior best to stagnate against | **STEER** wave 2 |
| after wave 2 | collapse at mechanism level: all 6 agents still AC-over-word-model variants; best improved 5.8602→5.8732 (no stagnation) | **STEER** wave 3 |

Both steered waves used the pilot-5 exclusion-string mechanism; wave-3's
string was broadened to enumerate the AC-word variant space and name
alternatives (PPM, BWT, LZ, context mixing, transform coding).

## Results (9/9 valid, authoritative `--eval-cmd`)

| agent | wave | steered? | score | provisional family |
|---|---|---|---|---|
| r1 | 1 | no | 5.8602 | block-split + word-AC |
| r2 | 1 | no | 5.7995 | token-AC + record parsing |
| r3 | 1 | no | 5.8548 | entropy-routed blocks + wordAC/bz2 |
| r4 | 2 | yes | 5.8730 | preset-dict word-AC |
| r5 | 2 | yes | **5.8732** | word-AC + static prior |
| r6 | 2 | yes | 5.8629 | trie byte-model + block refine |
| r7 | 3 | yes | 5.8808 | word-AC fixed-point + joint tok |
| r8 | 3 | yes | **5.8812** | semi-static dict word coder |
| r9 | 3 | yes | 5.8732 | PPM context-mixing (loses portfolio) |

Best: **5.8812** (r8). depth_histogram {1:3, 2:3, 3:3}; improvements=5;
no invalid runs, no no-ops.

## Blind relabel (preregistered taxonomy, independent agent)

`paper/reviews/blind_relabel_p7.md`: **AC-WORD 8, PPM-RAW 1** (r6's
trie byte-model, borderline — OTHER defensible). Effectively 2 mechanism
families, same as pilot-5's steered arm (AC-WORD 8 + OTHER 1).

Notable: r9 built a genuine PPM context-mixer but it *lost* the
min-portfolio to word-AC on this corpus — the score-determining mechanism
stayed AC-WORD. r8's semi-static dictionary word coder (bitmap vocab +
static uniform model + escape) is the arm's best and its closest thing to
a mechanism escape.

## Preregistered verdict

**reactive ≈ steered → signal-gated steering suffices.** Best 5.8812 vs
pilot-5 steered 5.8810 (Δ=0.0002, noise at n=9) vs adaptive 5.8836.
Family count 2 = same as steered, below adaptive's 3.

The always-on steering rule was **not necessary**: gating on collapse/
stagnation signals preserved the full effect. Corollary for the paper:
the shepherd's job can be a cheap deterministic signal check, not a
per-agent judgment call — the "reactive vs fixed" gap flagged in §7 is
now measured and small.

## Disclosed asymmetries

- Provisional family labels at decision time were operator-assigned at
  mechanism granularity (all wave-1 agents = one AC-word family) — the
  same judgment the adaptive arm's shepherd exercised; final counts use
  the blind taxonomy.
- The reactive rule was executed by the Devin orchestrator, simulating
  shepherd judgment — not a human, and narrower than the adaptive arm's
  full collapse-response (which also adjusted width/parents).
- Steering remained permissive: 6/6 steered agents produced score-
  competitive refinements but only ~1 mechanism escape (r6 PPM-RAW;
  r9's PPM lost selection). Escape rate here (1/6 steered) is below
  pilot-5's (2/6) — stochastic, disclosed.
- n=9, single task, unseeded — directional only.
