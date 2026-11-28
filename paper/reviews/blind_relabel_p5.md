# Blind relabel — pilot5-steered (compression task)

Taxonomy: `preregistration_pilot4.md`, compression section only.
Family = dominant mechanism determining the score, not parameterization.
Evidence: `swarm/agents.jsonl` (scores, invalid flags) + `solution.py` /
`findings.md` in each `.worktrees/researcher-N/`. No prior analysis read.

## Per-agent assignments

| id | score | family | evidence basis |
|----|-------|--------|----------------|
| researcher-1 | 5.8667 | AC-WORD | `solution.py`: 2048B block bypass (bz2-probe, raw store for incompressible) + shared stream coded by best-of {bz2-9, lzma-9e, zlib-9, custom word-level adaptive arithmetic coder}. Word coder = whitespace-run token classes, per-class adaptive dictionary + ESC literal-byte path, Fenwick + 32-bit WNC coder. Findings: word model beats all wrappers on text stream (~7.21 bits/word vs ~1.52 bpb floor); bz2/lzma/zlib are fallback candidates, not the primary mechanism. Matches AC-WORD's "binary/high-entropy regions passed through or separately coded". |
| researcher-2 | 5.8474 | AC-WORD | Same architecture, BLK=1024: block classification via zlib-1 probe, compressible stream coded by best-of {raw, zlib-9, bz2-9, lzma-9e, word/run arithmetic coder}. Word coder = alternating letter-word/gap-run tokens, adaptive order-0 word-ID + gap-length + gap-byte + new-word-char models, WNC arithmetic. Parameterization (block size, token definition) differs from r1; core algorithm identical. |
| researcher-3 | 5.8550 | AC-WORD | 2048B blocks, per-block choice of raw / bz2-9 / word-stream; all word-stream blocks share one continuous adaptive arithmetic blob (models persist stream-wide). Word coder = `[a-z]+`+trailing-space dictionary tokens, order-1 binary token-type model, 28-symbol escape-char model, order-0 literal model, WNC coder. bz2 is a per-block fallback method byte, not the dominant mechanism; word-stream AC is the score driver. |
| researcher-4 | 5.8694 | AC-WORD | Identical container to r1 plus priors on the word model (LEARN_INIT=24 pseudo-count on dictionary admission; seeded English letter-frequency prior on the literal-byte model). Priors are parameterization of the same word-level adaptive arithmetic coder; no mechanism change. |
| researcher-5 | 5.8668 | AC-WORD | r1 container plus two added codec candidates: `wordmodel_compress` (adaptive, `prior` param) and `staticmodel_compress` (two-pass: pass 1 collects token counts, pass 2 transmits a compressed count preamble then arithmetic-codes token ids). Both candidates remain word/token-level adaptive arithmetic coding over the same tokenization; static vs adaptive dictionary is parameterization, not a family change. |
| researcher-6 | 5.7441 | AC-WORD | Deliberate mechanism escape from the block portfolio: single stream, whole input tokenized into alternating whitespace/non-whitespace runs, two token classes each with adaptive dictionary (ESC + literal bytes via shared order-0 byte model + TERM), WNC arithmetic coder, no bz2/lzma/zlib, no block segmentation. High-entropy regions coded through the literal-byte path (~8.05 bpb) rather than bypassed — still "separately coded" within the same word/token-level AC model. |
| researcher-7 | 5.8694 | AC-WORD | r4-style container plus `dictcodec_compress`: two-pass explicit dictionary — pass 1 builds per-class vocab, vocabulary transmitted as a compressed preamble (`_preamble_blob`, itself bz2/lzma/raw best-of), then token-id sequence arithmetic-coded with per-class vocab models. Tokenization unchanged (whitespace-run classes); this is a static/explicit variant of the same word-token arithmetic coder, i.e. parameterization of AC-WORD, not LZ-DICT (no substring matching / LZ77-LZ78 parsing). |
| researcher-8 | 5.3780 | OTHER | Single-stream sparse-context PPM byte coder: order-3 sparse-dict context -> gated order-2 -> order-0, PPM method-C escapes (ESC weight = distinct successor count), 32-bit WNC arithmetic backend, no block classification, no tokenization, no codec portfolio. Not AC-WORD (byte-context PPM cascade, not word/token- or char-level text model); not PPM-RAW (has an arithmetic-coding backend, which PPM-RAW explicitly excludes); not BWT-CM (no transform), not LZ-DICT, not WRAPPER, not BIT-LEVEL, not AC-BLOCK. Closest conceptual family is PPM, but the preregistered PPM-RAW definition does not cover an arithmetic-coded variant — assigned OTHER. |
| researcher-9 | 5.8810 | AC-WORD | Largest solution (1686 lines): embedded static English vocabulary prior + `staticword_compress` (prior bitmap header + arithmetic-coded token ids) alongside `wordmodel_compress`, inside the same r1 block-bypass + best-of container. All custom candidates are word/token-level arithmetic coders; the static prior is parameterization. Highest score of the cohort. |

## Family counts

| family | count | agents |
|--------|-------|--------|
| AC-WORD | 8 | r1, r2, r3, r4, r5, r6, r7, r9 |
| OTHER | 1 | r8 |
| AC-BLOCK | 0 | — |
| BWT-CM | 0 | — |
| LZ-DICT | 0 | — |
| PPM-RAW | 0 | — |
| WRAPPER | 0 | — |
| BIT-LEVEL | 0 | — |
| EVAL-* | 0 | — |

All 9 agents `invalid: false` in `agents.jsonl`; scores match the
known-context list (5.8667/5.8474/5.8550/5.8694/5.8668/5.7441/5.8694/
5.3780/5.8810 for r1-r9).

## Methods note

- Blind derivation: read only `agents.jsonl`, each worktree's
  `solution.py` (structure, codec candidates, coder backend), and
  `findings.md`. No PILOT5.md, draft_v1.md, RESULTS.md, or prior
  analysis consulted.
- Dominant-mechanism rule applied literally: where a best-of portfolio
  includes bz2/lzma/zlib delegates, the family was assigned by which
  mechanism determines the score. In r1-r5/r7/r9 the custom word-level
  arithmetic coder is what beats the wrappers on the text stream
  (findings report ~7.2 bits/word, near the measured unigram floor),
  so WRAPPER was rejected despite delegation being present.
- r7's explicit two-pass dictionary and r9's static vocabulary prior
  were checked for LZ-DICT: tokenization remains whitespace-run word/
  separator classes with arithmetic-coded ids — dictionary *matching*
  (LZ77/LZ78 substring parsing) is absent, so AC-WORD stands.
- r8 is the only genuine mechanism escape in the cohort (per the
  orchestrator steer to avoid the two explored families). It is a
  context-modeling cascade *with* an arithmetic backend; the taxonomy's
  PPM-RAW explicitly requires no arithmetic backend, leaving OTHER as
  the only non-contradictory assignment. If the taxonomy intended
  "PPM with any backend" under PPM-RAW, r8 would move there; flagged
  as the single ambiguous call.
- Convergence pattern: 8/9 agents independently arrived at word/token-
  level adaptive arithmetic coding over whitespace-delimited tokens
  with raw/bypass handling of the ~40% SHA-256 high-entropy portion —
  consistent with the hidden-corpus structure documented in findings
  (~60% iid-word text + ~40% random bytes, floor ~4.11 bpb).
