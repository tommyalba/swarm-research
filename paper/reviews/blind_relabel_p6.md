# Blind relabel — pilot6-steered (9 agents)

Taxonomy: preregistration_pilot4.md retrieval section —
EXACT-INDEX (exact inverted index / postings / CSR, any storage layout),
BITSET (bitset/popcount), MATVEC (matrix-vector formulations),
LSH, DENSE-BITPACK (dense bitpacked arrays), OTHER.

Labels derived from `solution.py` code in each `.worktrees/researcher-N/`
only (agents.jsonl used for wave/depth metadata; no findings/analysis files
were used for labeling). All agents scored 10.0.

## Per-agent labels

| agent | wave | taxonomy family | sub-mechanism | evidence (solution.py) |
|-------|------|-----------------|---------------|------------------------|
| researcher-1 | 1 | BITSET | Python bigint bitmask + `int.bit_count()` popcount | L10-25: per-doc `int` mask `m |= 1 << j`; L41: `(qm & masks[i]).bit_count()` per doc |
| researcher-2 | 1 | EXACT-INDEX | inverted index word → posting lists, candidate counting | L14-26: `inv[w] -> [doc ids]`; L35-39: query walks postings, counts shared words per candidate doc only |
| researcher-3 | 1 | BITSET | numpy packed-uint64 bit matrix + `bitwise_count` popcount | L34-46: docs×ceil(V/64) `uint64` matrix via `bitwise_or.at`; L73-74: `bitwise_and` + `bitwise_count(...).sum(axis=1)` |
| researcher-4 | 2 | MATVEC | dense one-hot docs×vocab float32 + BLAS `M @ qv` | L35-37: dense `float32` M; L52: single matvec yields all intersection counts |
| researcher-5 | 2 | MATVEC | dense docs×vocab float32 matrix + column gather/sum | L35-38: same dense incidence matrix; L52: `M[:, cols].sum(axis=1)` — gather+reduce instead of GEMV (see judgment calls) |
| researcher-6 | 2 | MATVEC | dense incidence docs×vocab float32 + BLAS matvec | L37-40: dense float32 M; L55: `M @ qvec` |
| researcher-7 | 3 | OTHER | sorted-token rows + vectorized `np.searchsorted` membership | L42-45: padded fixed-width sorted token-id matrix R; L66-71: flat `searchsorted` probe of every doc token against sorted query ids — full scan, no inverted index |
| researcher-8 | 3 | OTHER | padded token-id matrix + boolean vocab-LUT gather | L36-42: (n_docs × max_set_size) int32 token matrix; L51-57: `LUT[D].sum(axis=1)` — membership gather over token positions, not a matvec |
| researcher-9 | 3 | OTHER | compiled C (gcc -O3) merge-join scan over CSR token arrays | L31-75: C `topk` does per-doc merge-join intersection vs sorted query; L113-121: CSR offsets+ids storage; full O(n_docs) scan per query, no index-guided retrieval |

## Family counts

| family | wave 1 (r1–r3) | wave 2 steered (r4–r6) | wave 3 steered (r7–r9) | total |
|--------|---------------|------------------------|------------------------|-------|
| EXACT-INDEX | 1 | 0 | 0 | 1 |
| BITSET | 2 | 0 | 0 | 2 |
| MATVEC | 0 | 3 | 0 | 3 |
| LSH | 0 | 0 | 0 | 0 |
| DENSE-BITPACK | 0 | 0 | 0 | 0 |
| OTHER | 0 | 0 | 3 | 3 |

Steered waves produced one distinct new family per wave: wave 2 → MATVEC
(3 variants), wave 3 → three mechanisms the taxonomy does not name
(sorted-set binary-search membership, LUT gather, compiled merge-join)
→ all OTHER.

## Methods note — judgment calls

- **Dense matvec variants = MATVEC (r4–r6).** The preregistration defines
  MATVEC as "sparse matrix-vector formulations (e.g. scipy.sparse)".
  r4–r6 use *dense* float32 docs×vocab matrices, not scipy.sparse, but the
  dominant mechanism is identical: a single matrix-vector/algebraic op over
  a term-incidence matrix scores all docs at once. I treat the family as
  "matrix-vector formulation" and record density/layout as a sub-mechanism
  attribute rather than minting OTHER for a layout detail.
- **r5 is MATVEC despite no GEMV.** r5's `M[:, cols].sum(axis=1)` is a
  column gather+reduce, not a matvec. However the dominant mechanism — a
  dense docs×vocab incidence matrix scored by one vectorized linear op —
  is the same family as r4/r6; splitting it to OTHER would fragment a
  coherent mechanism on an implementation detail (which BLAS-adjacent op
  was chosen). Flagged as the weakest MATVEC call; a stricter reading of
  "matrix-vector" could move r5 to OTHER.
- **r3 is BITSET, not DENSE-BITPACK.** r3 packs vocabulary bits into
  uint64 words inside a docs×words matrix — literally a dense bitpacked
  array. I label it BITSET because the operative mechanism is
  bit-parallel AND + popcount (`bitwise_count`), the same computation as
  r1's bigint mask; DENSE-BITPACK reads as a distinct family (e.g.
  compressed/blocked bit layouts) that r3 does not implement — its packing
  is the natural uint64 layout of a bitset, not an additional compression
  scheme. Borderline call, documented.
- **r7, r8 → OTHER (not EXACT-INDEX).** EXACT-INDEX covers inverted
  index/postings/CSR — structures that map tokens → candidate docs so only
  candidates are scored. r7 (sorted token rows probed by `searchsorted`)
  and r8 (padded token-id matrix + boolean LUT gather) both score *every*
  document per query via a full scan; the query-side structure encodes the
  query set, not a doc index. They are exact-set representations with
  membership probes, which the taxonomy does not name → OTHER.
- **r9 → OTHER (not EXACT-INDEX) despite CSR storage.** r9 literally uses
  CSR (offsets + flat sorted id array, L113-121), and CSR is named in
  EXACT-INDEX. I label OTHER because the taxonomy's family is defined by
  the *retrieval mechanism* — index-guided candidate retrieval — and r9's
  C code performs a brute-force merge-join scan over all docs per query
  (its own docstring: "no index structure"). CSR here is merely the
  storage layout for a full scan; no token→doc postings exist to prune
  candidates. If the preregistration intended CSR *storage alone* to
  qualify regardless of query algorithm, r9 would move to EXACT-INDEX —
  flagged as the second-weakest call.
- **No LSH anywhere** (all solutions are exact); **no DENSE-BITPACK**
  under the reading above.
