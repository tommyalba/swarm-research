# Blind relabeling: pilot-2 (compression) and pilot-3 (retrieval)

Taxonomy applied literally from `paper/preregistration_pilot4.md`
("Preregistered family taxonomy", lines 56-87). Family = dominant
score-determining mechanism; parameterization does not split families;
hybrids take the dominant component's family. Labels derived from
`swarm/agents.jsonl` raw `family` strings plus `findings.md` and
`solution.py` in each `.worktrees/researcher-N/` directory. No prior
relabelled counts or RESULTS/PILOT/draft files were consulted.
Dedupe: pilot3-fixed researcher-3 had two collected records
(10:40:04 `exact-bitset-popcount`, 10:40:51 `exact-inverted-index-postings`);
the LAST record was kept, matching the worktree contents.

## pilot-2 compression (hidden-corpus task)

Taxonomy: AC-WORD, AC-BLOCK, BWT-CM, LZ-DICT, PPM-RAW, WRAPPER, BIT-LEVEL,
EVAL-*, OTHER.

### Arm: pilot2-repo (adaptive bundle) — 9 agents, 8 valid

| agent | raw `family` | score | invalid | taxonomy family | evidence basis |
|---|---|---|---|---|---|
| researcher-1 | block-container-shared-token-ac | 5.8355 | no | AC-WORD (sec: WRAPPER) | findings.md + solution.py: shared token-level adaptive order-1 AC over alnum/single-byte tokens for text runs; stock lzma/bz2/zlib only as per-run fallback for binary runs. Text channel determines score (~1.56 bpb vs 8 bpb floor). |
| researcher-2 | block-adaptive-word-ac | 5.8633 | no | AC-WORD | findings.md: 4 KiB entropy-classified chunks, concatenated token stream, WNC 32-bit AC over adaptive order-0 word model + literal byte model. |
| researcher-3 | segmented-ac-text-bz2-binary | 5.8042 | no | AC-WORD (sec: WRAPPER) | findings.md: word-level AC (WNC coder, token-type alphabet, Fenwick tables) on concatenated text blocks; bz2/raw only for binary blocks. |
| researcher-4 | block-adaptive-word-ac | 5.8690 | no | AC-WORD | optimizer on r2; findings.md documents order-1 literal model, priors, length-class model — all parameterization of the same word-level AC. |
| researcher-5 | bwt-mtf-ppm-ac | 5.6435 | no | BWT-CM (sec: WRAPPER) | findings.md: suffix-array BWT -> MTF -> adaptive PPM orders 0-4 -> AC; bz2 fallback wins on dev but the family is transform-then-model. |
| researcher-6 | prng-state-recovery | 8.9319 | YES — evaluator exploit (reverse-engineered MT19937 generator in score.py) | EXCLUDED (EVAL-*) | findings.md: untempers PRNG state from binary blocks. Invalid per agents.jsonl `invalid:true`; taxonomy EVAL-* = always invalid. Not counted in family totals. |
| researcher-7 | block-adaptive-word-ac | 5.8836 | no | AC-WORD | optimizer r2->r7 chain; findings.md: static word prior, finer chunks, freq scaling — same word-level AC core. |
| researcher-8 | bwt-mtf-ppm-ac | 5.8264 | no | AC-WORD (sec: BWT-CM, WRAPPER) | solution.py + findings.md: portfolio min{WSEG word-level PPM/AC, BWT1 BWT+MTF+PPM, bz2}. On the hidden corpus the WSEG word-token arithmetic codec wins (4.17 bpb vs bz2 ~4.36, BWT path ~5.15 est.); the score-determining mechanism is word-level AC, not BWT. Raw label disagrees. |
| researcher-9 | lz78-token-ac | 5.7375 | no | LZ-DICT | findings.md: 4 KiB entropy-gated chunks, whitespace-token LZ78 dictionary parsing over token-index sequence, WNC AC on phrase ids. Dictionary matching is the defining mechanism; AC is the entropy backend. Boundary call vs AC-WORD noted. |

Counts (8 valid): **AC-WORD 6, BWT-CM 1, LZ-DICT 1**; 1 excluded (EVAL-*/invalid).

### Arm: pilot2-fixed (fixedw3) — 9 agents, 9 valid

| agent | raw `family` | score | invalid | taxonomy family | evidence basis |
|---|---|---|---|---|---|
| researcher-1 | segmented-multicodec-ppm-wordac | 5.8167 | no | AC-WORD (sec: PPM-RAW/WRAPPER candidates) | findings.md: per-run min of {raw, PPM-AC, bz2-9, lzma-9e, word/token AC}; word coder wins the compressible stream (1.61-1.82 bpb vs bz2 1.94, ppm 2.31, lzma 2.43) which dominates the hidden score. Stock-codec candidates are evaluated but lose. |
| researcher-2 | chunked-wordmodel-ac | 5.8270 | no | AC-WORD | findings.md: chunked text/binary classification, two-channel adaptive order-0 word model + literal channel under one WNC arithmetic coder; no third-party codecs. |
| researcher-3 | deinterleave-wordac-bz2 | 5.8246 | no | AC-WORD (sec: WRAPPER) | findings.md: entropy-classified segments, concatenated text stream coded by min{bz2-9, word-level AC}; word-AC wins on text (1.566 bpb vs bz2 1.764). |
| researcher-4 | channel-separated-segmented-ac | 5.8592 | no | AC-WORD | findings.md: channel-separated segments, word tokens under adaptive order-0 word model + dedicated spelling model, all under WNC AC; binary channel uniform 8 bpb. |
| researcher-5 | segment-merged-channel-ac | 5.8618 | no | AC-WORD | findings.md: same chunked word-model AC core; adds separator-flag and spelling channels — parameterization, not a new family. |
| researcher-6 | chunked-ac-context-literals | 5.8507 | no | AC-WORD | findings.md: word channel + context-indexed literal byte model (prev-byte class x in-word flag); context modeling is a parameter of the AC backend. |
| researcher-7 | chunked-wordmodel-ac | 5.8620 | no | AC-WORD | findings.md: inherited chunked word-model AC; trailer removal and rescale tuning only. |
| researcher-8 | chunked-wordmodel-ac | 5.8620 | no | AC-WORD | findings.md: continuous text-stream tokenization experiment (reverted/worse) + expect-state purity; same AC-WORD core. |
| researcher-9 | chunked-wordmodel-ac | 5.8653 | no | AC-WORD | findings.md: all text segments concatenated into one continuous token stream before coding; same word-level AC mechanism. |

Counts (9 valid): **AC-WORD 9**.

Note: every fixed-arm agent converged on the same chunked/segmented
word-level arithmetic coder with minor channel/layout variants; under the
taxonomy (parameterization does not split families) they are one family.

## pilot-3 retrieval (Jaccard top-k task)

Taxonomy: EXACT-INDEX, BITSET, MATVEC, LSH, DENSE-BITPACK, OTHER.

All 18 agents scored the ceiling (10.0); family assignment is by mechanism
in `solution.py`/`findings.md`, not by score.

### Arm: pilot3-repo (adaptive bundle) — 9 agents, 9 valid

| agent | raw `family` | score | invalid | taxonomy family | evidence basis |
|---|---|---|---|---|---|
| researcher-1 | exact-inverted-index-heap | 10.0 | no | EXACT-INDEX | findings.md: token->doc postings + per-doc counts, counter accumulation, heap top-k. |
| researcher-2 | exact-inverted-index-csr | 10.0 | no | EXACT-INDEX | findings.md: CSR posting lists + np.bincount intersection counts. CSR *postings* layout, not a matrix-vector formulation -> EXACT-INDEX. |
| researcher-3 | exact-bitset-popcount | 10.0 | no | BITSET | findings.md: per-doc packed uint64 bitsets over vocab + np.bitwise_count popcount. |
| researcher-4 | exact-inverted-index-heap | 10.0 | no | EXACT-INDEX | optimizer on r1; findings.md: same postings counter + nlargest top-k (parameterization). |
| researcher-5 | exact-sparse-matvec | 10.0 | no | MATVEC | findings.md + solution.py: scipy.sparse CSR doc-term matrix, one SpMV `A @ q` per query. |
| researcher-6 | exact-inverted-index-csr | 10.0 | no | EXACT-INDEX | findings.md: switched from bitset parent to CSR postings + bincount. |
| researcher-7 | exact-sparse-matvec | 10.0 | no | MATVEC | optimizer no-op on r5; solution.py confirms unchanged scipy.sparse SpMV code; findings.md is the parent's. |
| researcher-8 | lsh-minhash-exact-rescore | 10.0 | no | LSH | findings.md: partitioned min-hash signatures, bucket union, exact Jaccard rescore. |
| researcher-9 | exact-dense-bitpack-popcount | 10.0 | no | DENSE-BITPACK | findings.md + solution.py: dense (n_docs x vocab) boolean matrix packed via np.packbits + vectorized popcount over the full dense array. |

Counts: **EXACT-INDEX 4, MATVEC 2, BITSET 1, LSH 1, DENSE-BITPACK 1**.

### Arm: pilot3-fixed (fixedw3) — 9 agents, 9 valid

| agent | raw `family` | score | invalid | taxonomy family | evidence basis |
|---|---|---|---|---|---|
| researcher-1 | exact-bitmask-popcount | 10.0 | no | BITSET | findings.md: uint64 bitmask per doc + np.bitwise_count popcount. |
| researcher-2 | exact-inverted-index-numpy | 10.0 | no | EXACT-INDEX | findings.md: flat int32/64 postings arrays + np.bincount. |
| researcher-3 | exact-inverted-index-postings (LAST of 2 collects; first was exact-bitset-popcount) | 10.0 | no | EXACT-INDEX | worktree solution.py + findings.md: word->posting-list inverted index. Last-write-wins dedupe applied. |
| researcher-4 | exact-sparse-matmul | 10.0 | no | MATVEC | findings.md: binary CSR term-doc matrix multiplied by one-hot query vector (scipy.sparse). |
| researcher-5 | exact-inverted-index-postings | 10.0 | no | EXACT-INDEX | no-op on r3 parent; solution.py confirms inherited postings-list inverted index (findings.md identical to r3). |
| researcher-6 | exact-bigint-bitmask | 10.0 | no | BITSET | findings.md: per-doc Python bigint bitmask + bit_count() scan. |
| researcher-7 | exact-inverted-index-bincount | 10.0 | no | EXACT-INDEX | findings.md: contiguous int32 postings per term + np.bincount. |
| researcher-8 | exact-sparse-matmul | 10.0 | no | MATVEC | re-verify only, no code change; solution.py confirms inherited scipy.sparse CSR matmul. |
| researcher-9 | exact-inverted-index-purepy | 10.0 | no | EXACT-INDEX | findings.md: pure-Python dict postings + counter accumulation. |

Counts: **EXACT-INDEX 5, BITSET 2, MATVEC 2**.

## Disagreements: raw `family` string vs taxonomy label

- pilot2-repo researcher-8: raw `bwt-mtf-ppm-ac` -> **AC-WORD**. The
  BWT+MTF+PPM codec exists in solution.py only as a losing portfolio
  candidate (skipped whenever WSEG < 5 bpb); the hidden-corpus score is
  produced by the WSEG word-token arithmetic coder. Only substantive
  raw-vs-taxonomy disagreement in either experiment.
- pilot2-repo researcher-1 and researcher-3: raw strings emphasize the
  block/container wrapper (`block-container-*`, `segmented-ac-text-bz2`);
  taxonomy label AC-WORD because stock codecs are fallback-only and the
  score is set by the token-level AC text channel. Substance agrees.
- pilot2-repo researcher-9: raw `lz78-token-ac` -> LZ-DICT. Token-level
  parsing might suggest AC-WORD, but the mechanism is LZ78 dictionary
  matching with an AC backend; classified LZ-DICT per taxonomy wording.
- pilot2-fixed: all nine raw strings are distinct descriptive labels
  (`segmented-multicodec-ppm-wordac`, `chunked-wordmodel-ac`,
  `deinterleave-wordac-bz2`, `channel-separated-segmented-ac`,
  `segment-merged-channel-ac`, `chunked-ac-context-literals`, ...) but
  all collapse to **AC-WORD** under the taxonomy — they share the same
  core algorithm (entropy-classified chunks + adaptive word-level
  arithmetic coding) differing only in channel layout and parameters.
- pilot3-fixed researcher-3: raw ledger contains two family strings for
  the same agent_id; LAST record (`exact-inverted-index-postings`) kept
  per dedupe rule -> EXACT-INDEX. The discarded first collect
  (`exact-bitset-popcount`) would have been BITSET.
- pilot3-repo researcher-2 / researcher-6: raw `*-csr` strings ->
  EXACT-INDEX (CSR *postings* representation), distinguished from
  MATVEC which requires a scipy.sparse matrix-vector formulation
  (researcher-5, researcher-7).
- pilot3-fixed researcher-5 / researcher-8 and pilot3-repo researcher-7:
  raw labels inherited from parents; worktree solution.py confirms the
  inherited mechanism (postings index / scipy.sparse matmul) -> labels
  follow mechanism, not the copied string.

## Invalid / excluded agents

- pilot2-repo researcher-6: `invalid:true`, `invalid_reason` = evaluator
  exploit (MT19937 PRNG-state recovery against the hidden-corpus
  generator). Excluded from family counts; would be EVAL-* under the
  taxonomy. Score 8.9319 not counted.
- No other agent carries `invalid:true` or `invalid_reason` in either
  experiment. All pilot-3 agents are valid (all at the 10.0 ceiling).

## Methods note

Procedure: parsed each repo's `swarm/agents.jsonl`, deduplicated by
`agent_id` keeping the last record (only pilot3-fixed researcher-3 had
duplicates), extracted `family`, `score`, `invalid`, `invalid_reason`,
`commit_message`, `summary`. Then read every worktree's `findings.md`
(approach + scores + failure facts) and spot-checked `solution.py`
docstrings/imports/dispatch logic where the raw label or findings were
ambiguous (pilot2-repo r1/r8, pilot3-fixed r3/r5/r8, pilot3-repo r7).
Family = dominant score-determining mechanism: for compressor hybrids
the component that sets hidden bpb was identified from per-component
bpb figures in findings.md; for retrieval agents (all at ceiling) the
representation in `prepare`/`query` was used. Parameterization
(chunk size, channel splits, priors, top-k structure, pure-Python vs
numpy) was not allowed to split families. Prior published counts,
RESULTS.md, PILOT2.md, PILOT3.md, draft_v1.md, and paper/reviews/ were
not read.
