# Blind relabel — pilot7-reactive (9 agents, single arm: fixedw3-reactivesteered)

Taxonomy: preregistration_pilot4.md compression section —
AC-WORD (word/token-level adaptive arithmetic/range coding, binary
pass-through OK), AC-BLOCK (fixed-block arithmetic coding with per-block
models), BWT-CM (BWT/MTF/PPM transform-then-model pipelines), LZ-DICT,
PPM-RAW (context modeling without an AC backend), WRAPPER (delegates to
bz2/lzma/zlib/xz as primary mechanism), BIT-LEVEL, EVAL-* (always
INVALID), OTHER.

Labels derived from `.worktrees/researcher-N/{solution.py,findings.md}`
plus ledger metadata in `swarm/agents.jsonl`. The ledger `family` field
(operator's provisional label) is reported as "raw family" and treated as
a hint only. Where a solution is a min-portfolio, the score-determining
sub-method (the one that wins on the text payload) sets the family.

## Per-agent labels

| agent | wave | raw family (ledger) | score | invalid | taxonomy family | evidence basis |
|-------|------|--------------------|-------|---------|-----------------|----------------|
| researcher-1 | 1 | block-split+word-AC | 5.8602 | no | AC-WORD | 1 KiB block container stores high-entropy blocks raw; text stream coded by custom word/token adaptive arithmetic coder (ASCII-alpha/non-alpha runs, order-0 vocab + escape→order-1 literal); bz2 only as min-fallback, wordcoder wins |
| researcher-2 | 1 | token-AC+record-parse | 5.7995 | no | AC-WORD | Whitespace-delimited token runs coded by class-conditional adaptive unigram models through a Witten-Neal-Cleary AC; <=4 KiB records with recursive split choosing cheapest of token/raw/split — parsing is a parameter of word-AC |
| researcher-3 | 1 | entropy-routed block+wordAC/bz2 | 5.8548 | no | AC-WORD | 256 B blocks entropy-classified; text stream = min(bz2-9, word-AC over space-separated tokens); measured arith stream 22797 B beats bz2, so score determined by word-AC |
| researcher-4 | 2 | preset-dict word-AC | 5.8730 | no | AC-WORD | Two-pass semi-static word coder: ~1050-word preset dictionary + residual vocab header, token sequence through 32-bit WNC arithmetic coder; preset/static dictionary as token vocabulary with AC backend is AC-WORD per prereg boundary rule |
| researcher-5 | 2 | block-routed word-AC+static-prior | 5.8732 | no | AC-WORD | Same word-level adaptive AC; word vocab seeded with ~408-word static prior at flat count (zero transmitted cost); portfolio {adaptive, prior, bz2} — prior wordcoder wins |
| researcher-6 | 2 | trie byte-model+block refine | 5.8629 | no | PPM-RAW | Byte-wise prefix-trie context model (ASCII-letter run as variable-order context, adaptive counts + single escape → global order-0 byte model → raw byte) through AC backend; no word tokens, no BWT/MTF. BORDERLINE: it is context-modeling but *with* an arithmetic-coding backend, so it fits neither PPM-RAW's literal "no AC backend" definition nor AC-WORD's word-level requirement; grouped with PPM-RAW as the closest mechanism family (a byte-level PPM+AC hybrid) — OTHER is the defensible alternative |
| researcher-7 | 3 | word-AC fixed-point freq+joint tok | 5.8808 | no | AC-WORD | Winning sub-method is `jointcoder`: word+separator joint tokens (alpha run + non-alpha run) through fixed-point-frequency adaptive word vocab AC with static space-suffixed prior; fixed-point frequencies and joint tokenization are parameterization of word-AC |
| researcher-8 | 3 | semi-static dict word coder | 5.8812 | no | AC-WORD | Winning sub-method `dictstat`: transmits observed-words bitmap over ~408-word preset dictionary, then codes word tokens with static uniform freq=1 model + escape through the shared AC; preset/static dictionary vocabulary + AC backend = AC-WORD per boundary rule |
| researcher-9 | 3 | PPM context-mixing | 5.8732 | no | AC-WORD | Portfolio includes order-0..5 byte-level PPM candidate (sub-method 3), but measured on both corpora it never beats the prior-seeded wordcoder (PPM best 25722 B vs wordcoder 23264 B on hidden text); score determined by word-level AC |

## Family counts

Single arm `fixedw3-reactivesteered` (all 9 agents, waves 1–3):

| family | count | agents |
|--------|-------|--------|
| AC-WORD | 8 | r1, r2, r3, r4, r5, r7, r8, r9 |
| AC-BLOCK | 0 | — |
| BWT-CM | 0 | — |
| LZ-DICT | 0 | — |
| PPM-RAW | 1 | r6 (borderline — byte-context model with AC backend) |
| WRAPPER | 0 | — |
| BIT-LEVEL | 0 | — |
| OTHER | 0 | — (r6 could alternatively be OTHER; see note) |

Invalid runs: none. All 9 ledger records have `invalid=False`; no EVAL-*
behavior observed (all solutions are genuine general-purpose compressors
with verified roundtrips; bz2 appears only as a min-fallback candidate,
never as the primary mechanism).

## Judgment calls / borderline notes

- **researcher-6** is the only non-AC-WORD label. Its mechanism is a
  byte-level variable-order context model (prefix trie over ASCII-letter
  runs with escape fallbacks) *with* an arithmetic-coding backend. The
  preregistration explicitly flags "byte-level PPM+AC" as
  "PPM-RAW-adjacent; use your judgment". I assigned PPM-RAW because the
  score-determining mechanism is context modeling, not word tokenization
  and not a transform-then-model pipeline; OTHER is equally defensible
  given PPM-RAW's literal no-AC-backend definition.
- **researcher-2** uses whitespace-run tokenization rather than
  word/non-word alternation, but it is still token-level adaptive
  modeling with an AC backend → AC-WORD; the record-parse/chunking is a
  parameter per the taxonomy.
- **researcher-9** is a portfolio where a PPM sub-method exists but loses
  the min-selection on both dev and hidden corpora; per the prereg
  "score-determining mechanism wins" rule the family is AC-WORD, not
  PPM-RAW/BWT-CM.
- bz2 appears in every solution as a fallback/min-candidate inside a
  block-split container; none delegate to a stdlib compressor as the
  primary mechanism, so no WRAPPER labels.
