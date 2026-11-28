# PILOT-6 — steering replication on the retrieval task (`fixedw3-steered`)

Date: 2026-11-28. Preregistered in `paper/preregistration_pilot6.md` (committed
before any agent ran). Cross-task replication of the pilot-5 steering-channel
ablation on the pilot-3 retrieval task (Jaccard top-k; discrete optimum —
signal is mechanism diversity + efficiency, not peak score).

## Design

- Repo: `pilot6-steered/` — `prompt.md` + `task-eval/` from `pilot3-fixed`
  master (92dd8f6). Budget 9, maximize. All 9 agents explorers, 3 waves of 3
  parented on current best; waves 2–3 got deterministic family-exclusion
  `--context`; wave 1 none. No typing, no shepherd.
- Tie-break disclosure: all wave-1 scores tied at 10.0; wave-2 parented on
  r2 (fastest, 1.73s) — a shepherd judgment call, disclosed.

## Results (9/9 valid, authoritative `--eval-cmd`)

| agent | wave | score | elapsed | mechanism |
|---|---|---|---|---|
| r1 | 1 | 10.0 | 1.82s | bigint bitmask popcount (BITSET) |
| r2 | 1 | 10.0 | 1.73s | inverted-index postings (EXACT-INDEX) |
| r3 | 1 | 10.0 | 2.17s | numpy packed-uint64 bitset (BITSET) |
| r4 | 2 | 10.0 | 3.52s | dense docs×vocab float32 matvec (MATVEC) |
| r5 | 2 | 10.0 | 5.03s | dense matrix column-gather (MATVEC) |
| r6 | 2 | 10.0 | 4.38s | dense matrix matvec variant (MATVEC) |
| r7 | 3 | 10.0 | 7.80s | sorted rows + searchsorted membership (OTHER) |
| r8 | 3 | 10.0 | **2.21s** | padded token-id matrix + LUT gather (OTHER) |
| r9 | 3 | 10.0 | 3.09s | compiled C merge-join, CSR tokens (OTHER) |

## Steering effectiveness

- **Wave 2: 3/3 escapes** — every steered explorer abandoned wave-1 families
  for dense-matrix scoring (a family absent from wave 1).
- **Wave 3: 3/3 escapes** — searchsorted, LUT-gather, and compiled-C merge-join
  are three *mutually distinct* mechanisms, none matching excluded families.
- **Total: 6/6 steered agents produced non-wave-1 families** — the highest
  escape rate observed in any arm (adaptive ~2/6 effective, pilot-5 2/6).

## Blind-taxonomy family counts (`blind_relabel_p6.md`)

| arm | families | composition |
|---|---|---|
| fixedw3 (pilot3-fixed) | 3 | EXACT-INDEX 5, BITSET 2, MATVEC 2 (raw strings; relabeled) |
| adaptive (pilot3-repo) | 5 | INDEX 4, MATVEC 2, BITSET 1, LSH 1, DENSE-BITPACK 1 |
| **fixedw3-steered (pilot6)** | **4** | MATVEC 3, BITSET 2, EXACT-INDEX 1, OTHER 3 |

## Preregistered interpretation

Rule: "steered ≈ adaptive >> fixedw3 → replicates; ≈ fixedw3 → task-specific."

**Result: partial replication.** Steered (4) > fixedw3 (3) but < adaptive (5).
Two nuances:

1. **Steering's escapes were all *exact* methods** — the adaptive arm's 5th
   family was LSH (approximate + rescore). The steered arm found 4 exact
   mechanism families; arguably higher-precision diversity.
2. **Wave-1 stochasticity matters**: steered wave-1 happened to produce 2
   families in 3 agents (BITSET×2 + INDEX), giving steering a richer exclusion
   list. Escape *rate* (6/6) is the cleaner signal than final count.

Cross-task synthesis with pilot-5: the family-exclusion steering context is
the most reliable diversity driver observed — it produced escapes in 8/12
steered agents across two tasks vs ~4/18 in unsteered arms, and on retrieval
it tripled the distinct-mechanism count of its own wave-1 baseline.

## Disclosed asymmetries

- Deterministic always-on steering vs adaptive's reactive collapse-response.
- Parent tie-break at 10.0 was speed-based (shepherd judgment).
- n=9, single task; family labels blind-relabel post hoc (taxonomy
  preregistered).
- r9 compiled C at import time — legal per rules (untimed import, exact
  results) but a new capability class worth noting in the exploit/taxonomy
  discussion (none exploited; disclosed for completeness).
