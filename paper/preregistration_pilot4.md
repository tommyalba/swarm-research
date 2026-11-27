# Preregistration: pilot-4 typing ablation + family taxonomy

Written **before** pilot-4 runs and before any relabeling of pilot-2/pilot-3 raw
family strings. Timestamp: 2026-11-27. Commit this file before launching agents.

## Motivation

The pilot-2 live A/B confounds four mechanisms: parent selection, agent typing
(explorer vs optimizer), collapse-response steering, and human shepherding. The
+0.018 score gap and 5-vs-1 family gap cannot be attributed to any one of them.
Pilot-4 adds one arm that isolates **typing + serial depth** while holding
width and parent-on-best constant.

## Pilot-4 arm: `fixedw3-serial`

- Repo: `pilot4-serial/` — same `prompt.md` and `task-eval/` (post-patch
  SHA-256 evaluator) as `pilot2-fixed`.
- Budget: 9 agents. Direction: maximize.
- Wave 1: 3 **explorers**, parented on `main` (identical to fixedw3 wave 1).
- Waves 2–3: 3 **optimizers** each wave, *all* parented on the current best
  valid agent (serial chains on the leader), depth increments.
- No steering context, no family-exclusion context, no collapse response, no
  human shepherd decisions beyond wave composition.

This differs from `pilot2-fixed` (fixedw3) only in agent type after wave 1
(explorer→optimizer) — the exact mechanism observed driving pilot-2's +0.018
(serial optimizer chains r2→r4→r7). It differs from `pilot2-repo` (adaptive
bundle) by removing steering, collapse response, and shepherd judgment.

## Comparison arms (existing)

| Arm | Repo | Policy |
|---|---|---|
| adaptive bundle | pilot2-repo | heuristic + typing + steering + human shepherd (8 valid) |
| fixedw3 | pilot2-fixed | 3 waves × 3 explorers on best, nothing else (9 valid) |
| fixedw3-serial | pilot4-serial | wave1 explorers; waves 2–3 optimizers on best (9 planned) |

## Preregistered analysis

Primary: best valid score per arm (authoritative `--eval-cmd`, invalid runs
excluded).
Secondary: mechanism-family counts under the taxonomy below; no-op rate;
depth histogram.

Interpretation (decided now):
- serial ≈ adaptive >> fixedw3 → typing/seriality carries the gain; steering
  and shepherding are not necessary for the score effect.
- serial ≈ fixedw3 << adaptive → the gain requires the full bundle; no single
  mechanism explains it.
- serial between → partial attribution; report as such.

Family-count comparisons use **blind relabeling**: an independent agent applies
the taxonomy below to raw `family` strings plus `findings.md`/solution
descriptions, without access to prior relabeled counts.

## Preregistered family taxonomy

Family = the dominant mechanism that determines the score, not parameterization,
framing, or secondary components. Two solutions share a family iff replacing
one's parameters/tuning with the other's still yields the same core algorithm.

### Compression task (pilot-2/pilot-4)

- `AC-WORD`: word/token-level (or char-level) adaptive arithmetic/range coding
  over a text model; binary/high-entropy regions passed through or separately
  coded. Chunking, context order, and escape mechanisms are parameters, not
  families.
- `AC-BLOCK`: arithmetic coding over fixed-size blocks/containers with
  per-block or per-container models (no word/token parsing).
- `BWT-CM`: BWT/inverse-BWT + context mixing, MTF, or PPM pipelines
  (transform-then-model).
- `LZ-DICT`: LZ77/LZ78/dictionary matching + any entropy backend.
- `PPM-RAW`: PPM/context-modeling without an arithmetic-coding backend.
- `WRAPPER`: delegation to bz2/lzma/zlib/xz as the primary mechanism.
- `BIT-LEVEL`: bit-level or binary-specialized coding as the dominant mechanism.
- `EVAL-*`: evaluator-targeting solutions — always INVALID, excluded.
- `OTHER`: none of the above.

### Retrieval task (pilot-3, for completeness)

- `EXACT-INDEX`: exact inverted index / postings / CSR representations
  (any storage layout).
- `BITSET`: bitset/popcount representations.
- `MATVEC`: sparse matrix-vector formulations (e.g. scipy.sparse).
- `LSH`: approximate LSH/MinHash + exact rescore.
- `DENSE-BITPACK`: dense bitpacked arrays.
- `OTHER`.

## Known limitation (disclosed, not resolved by this arm)

Pilot-4 still uses a human operator for wave composition and `--eval-cmd`
collection; it removes steering/shepherd *content* but not the human in the
loop. It also runs entirely on the post-patch evaluator, unlike pilot-2's
6/3 version split — a second disclosed asymmetry.
