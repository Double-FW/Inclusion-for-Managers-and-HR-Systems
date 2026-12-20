# Retrieval baseline — Inclusion-for-Managers-and-HR-Systems

Source pin: `c5f16f46aa76172bc5980bf4256be7a2f5439fb1`. 75 selected sources, 461 chunks in 2 compressed JSONL shards; 5 soft target oversize chunks retained intact, 75 sources lack YAML frontmatter. See manifest for source-by-source metadata gaps. All remain review-only.

V1 development measured top-five hit floor: 17/28. V2 uses separate mandatory evidence groups. V1 and v2 use the same questions, not independently sampled evaluations.

## Development

| Engine | Any hit@5 | Recall@5 | Complete@5 | MRR@10 | Paired complete@5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| bm25 | 60.7% | 60.7% | 60.7% | 0.374 | 28.6% |
| fielded_lexical | 60.7% | 58.9% | 57.1% | 0.479 | 28.6% |
| lexical_fusion | 71.4% | 71.4% | 71.4% | 0.474 | 42.9% |

28 evidence-bearing and two unavailable cases; explicit answer decisions: zero.

## Challenge

| Engine | Any hit@5 | Recall@5 | Complete@5 | MRR@10 | Paired complete@5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| bm25 | 50.0% | 31.2% | 12.5% | 0.458 | 0.0% |
| fielded_lexical | 75.0% | 43.8% | 12.5% | 0.522 | 0.0% |
| lexical_fusion | 75.0% | 43.8% | 12.5% | 0.492 | 0.0% |

8 evidence-bearing and two unavailable cases; explicit answer decisions: zero.

These observed floors are regression diagnostics, not targets or release criteria. The published challenge set is small and public. Complete evidence scores reflect initial, incomplete judgements; unjudged passages may be relevant. No model inference, answer generation, abstention, runtime permissions, conformance or participant outcomes evaluated. Run python eval_v2.py --json /tmp/rag-eval.json for full per-case rankings and slices.
