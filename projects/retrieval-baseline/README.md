# Retrieval Baseline

An offline reference for checking whether a question retrieves its expected evidence before adding answer generation. Uses synthetic English manual snippets and deterministic token overlap, not BM25, embeddings, a semantic search model or a production search index.

Run `python3 -m unittest -v` then `python3 search.py` in this directory. The latter saves candidates, expected IDs, request/message associations, ranking scores and versions to `results/baseline.json`. No external dependencies, API calls, credentials or paid services.

Fixed fixtures contain five documents and five questions. Four questions have expected evidence; one is unanswerable. Hit@2 is 3/4 (0.75). Empty-result rate for the single unanswerable question is 1/1. The paraphrase `download my activity` deliberately remains a miss for the `export` document. These are reproducible diagnostics on tiny, manually authored examples, not representative quality measurements or product success rates. Scores are token counts, not probabilities.

Candidates are restricted to public, published documents of an explicitly selected version. This is demonstration metadata filtering, not user authentication or authorization. Source IDs use `synthetic:` to avoid suggesting real source ingestion. An empty list cannot distinguish every operational failure in a future live search system; add explicit readiness and error states when integrating one.

Limitations: ASCII tokenization only, no Chinese segmentation, no index lifecycle, synonyms, semantic retrieval, relevance thresholds, confidence estimation, citations in generated answers or live model comparison. Multi-label Recall@K and safety evaluation need additional metrics and datasets. Preserve the failed paraphrase as a regression case; compare a vector or hybrid candidate on the same held-out tasks before making adoption claims.

## Chunk and citation diagnostic

Run `python3 chunks.py` for `results/chunks.json`. One synthetic document is split by lines or paragraphs; the same query, lexical scorer, eligibility rule and top-1 setting are used. The line candidate retains the export instruction but drops its preceding version condition. The paragraph candidate retains both, with a larger character budget. This is a deliberately constructed example, not a general chunk-size benchmark. There are no generated answers or model-based semantic judgments.

Each chunk stores version, scope, publication status and half-open Unicode code-point offsets. `valid_quote` checks exact text/range alignment only. `eligible` applies a fixed demo policy, not real user authorization. Neither check proves that a cited source supports a generated claim. Real documents need immutable source snapshots, identities/hashes, access checks, citation-to-claim review and broader evaluations. Existing retrieval misses remain unchanged.
