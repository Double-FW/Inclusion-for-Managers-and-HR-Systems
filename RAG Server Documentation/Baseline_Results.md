# Retrieval baseline — Inclusion-for-Managers-and-HR-Systems

Source pin: `fd1a46498839e251211cb9cb455e4aebc1dc50f0`. 76 selected sources, 553 chunks in 3 compressed JSONL shards; 48 soft target oversize chunks retained intact (including complete management guide topics), 75 sources lack YAML frontmatter. See manifest for source-by-source metadata gaps. All remain review-only.

The human-readable management and HR guide is an explanatory synthesis. Its 39 topics retain their rationale, illustrative contrasts, roles and outcome suggestions together. The contrasts are fictional; the synthesis is not independent corroboration of source evidence. A new task route points to it alongside original foundations and escalation guidance.

V1 development measured top-five chunk hits: 20/28, exceeding the unchanged 17/28 floor. V2 uses separate mandatory evidence groups. V1 and v2 use the same questions, not independently sampled evaluations. All existing development floors remain unchanged and pass.

## Development

| Engine | Any hit@5 | Recall@5 | Complete@5 | MRR@10 | Paired complete@5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| bm25 | 71.4% | 71.4% | 71.4% | 0.393 | 42.9% |
| fielded_lexical | 78.6% | 76.8% | 75.0% | 0.521 | 57.1% |
| lexical_fusion | 75.0% | 73.2% | 71.4% | 0.501 | 50.0% |

28 evidence-bearing and two unavailable cases; explicit answer decisions: zero.

## Challenge

| Engine | Any hit@5 | Recall@5 | Complete@5 | MRR@10 | Paired complete@5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| bm25 | 62.5% | 43.8% | 25.0% | 0.545 | 0.0% |
| fielded_lexical | 62.5% | 37.5% | 12.5% | 0.504 | 0.0% |
| lexical_fusion | 75.0% | 43.8% | 12.5% | 0.507 | 0.0% |

8 evidence-bearing and two unavailable cases; explicit answer decisions: zero.

## Comparison with prior baseline

| Engine | Development complete@5, before → after | Challenge complete@5, before → after |
| --- | ---: | ---: |
| BM25 | 60.7% → 71.4% | 12.5% → 25.0% |
| Fielded lexical | 57.1% → 75.0% | 12.5% → 12.5% |
| Lexical fusion | 71.4% → 71.4% | 12.5% → 12.5% |

Prior source pin: `c5f16f46aa76172bc5980bf4256be7a2f5439fb1`. The same development and challenge sets were retained unchanged; no challenge tuning or floor reductions. Challenge recall for fielded lexical declined from 43.8% to 37.5%, so the improvement is mixed. Retain the weak challenge results as an unresolved retrieval-quality issue. Future work should evaluate evidence coverage across multiple source roles, reranking and source-qualified abstention on a separately judged evaluation set. Do not interpret this improvement as reliable consequential decision support.

These observed floors are regression diagnostics, not targets or release criteria. The challenge set is small and public. Complete evidence scores reflect initial, incomplete judgements; unjudged passages may be relevant. No model inference, answer generation, abstention, runtime permissions, conformance or participant outcomes evaluated. Run python eval_v2.py --json /tmp/rag-eval.json for full per-case rankings and slices.
