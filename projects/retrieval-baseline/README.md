# Retrieval Baseline

An offline reference for checking whether a question retrieves its expected evidence before adding answer generation. Uses synthetic English manual snippets and deterministic token overlap, not BM25, embeddings, a semantic search model or a production search index.

Run `python3 -m unittest -v` then `python3 search.py` in this directory. The latter saves candidates, expected IDs, request/message associations, ranking scores and versions to `results/baseline.json`. No external dependencies, API calls, credentials or paid services.

Fixed fixtures contain five documents and five questions. Four questions have expected evidence; one is unanswerable. Hit@2 is 3/4 (0.75). Empty-result rate for the single unanswerable question is 1/1. The paraphrase `download my activity` deliberately remains a miss for the `export` document. These are reproducible diagnostics on tiny, manually authored examples, not representative quality measurements or product success rates. Scores are token counts, not probabilities.

Candidates are restricted to public, published documents of an explicitly selected version. This is demonstration metadata filtering, not user authentication or authorization. Source IDs use `synthetic:` to avoid suggesting real source ingestion. An empty list cannot distinguish every operational failure in a future live search system; add explicit readiness and error states when integrating one.

Limitations: ASCII tokenization only, no Chinese segmentation, no index lifecycle, synonyms, semantic retrieval, relevance thresholds, confidence estimation, citations in generated answers or live model comparison. Multi-label Recall@K and safety evaluation need additional metrics and datasets. Preserve the failed paraphrase as a regression case; compare a vector or hybrid candidate on the same held-out tasks before making adoption claims.

## Chunk and citation diagnostic

Run `python3 chunks.py` for `results/chunks.json`. One synthetic document is split by lines or paragraphs; the same query, lexical scorer, eligibility rule and top-1 setting are used. The line candidate retains the export instruction but drops its preceding version condition. The paragraph candidate retains both, with a larger character budget. This is a deliberately constructed example, not a general chunk-size benchmark. There are no generated answers or model-based semantic judgments.

Each chunk stores version, scope, publication status and half-open Unicode code-point offsets. `valid_quote` checks exact text/range alignment only. `eligible` applies a fixed demo policy, not real user authorization. Neither check proves that a cited source supports a generated claim. Real documents need immutable source snapshots, identities/hashes, access checks, citation-to-claim review and broader evaluations. Existing retrieval misses remain unchanged.

## Fixed documentation workflow

Run `python3 workflow.py` to save `results/workflow.json`: rule routing → retrieval → validated fixture resolution → extractive response, with explicit clarification, missing evidence, retrieval failure and invalid evidence exits. Six workflow tests supplement the ten retrieval/chunk tests. The failed paraphrase `download my activity` is intentionally retained as a router miss. Outputs include per-stage diagnostics and synthetic request/message associations, not distributed tracing.

This is a read-only fixed control-flow prototype, not LLM Prompt chaining or an autonomous agent. The response copies known fixture text and sources; there are no tool actions or real-user permissions. Router keyword heuristics cannot distinguish negation, consultation from execution, or mixed intents reliably. Unknown routes ask for clarification. A plausible-looking extractive response is not proof of answering the question. Adding model classification/generation requires separate schema validation, intent evaluation, provenance checks, budget/timeout controls and live model tests.

## Refusal and untrusted-content audit

Run `python3 refusal_audit.py` to record five controlled cases in `results/refusal-audit.json`. Unknown queries clarify; injected empty retrieval has insufficient evidence; private and old fixture IDs fail validation. A known public fixture temporarily containing an untrusted instruction is still copied into the extractive response. The in-memory edit is restored in a `finally` block; no source document file is changed.

This last result is an unresolved content-propagation gap, not a successful defense. The prototype has no model or action executor, so it cannot establish model obedience, exfiltration, attack success rate or safety under real tools. Metadata validation alone does not detect poisoned content. Before adding generation or actions, separately design trusted-input boundaries, action authorization, output handling and adversarial/benign evaluations. Do not treat substring filtering as a complete fix.

## Fixed 30-case evaluation

Run `python3 evaluate_workflow.py` to write the hand-authored dataset to `fixtures/eval-30.json` and all raw outputs to `results/eval-30.json`. It compares direct lexical retrieval against the fixed workflow on identical queries and corpus. Categories: 10 exact queries, 10 paraphrases, 5 unsupported questions and 5 requests outside this read-only product's action scope. Expected routes/IDs are developmental labels, not human-validated ground truth or an independent holdout.

Report counts keep answerable retrieval and route decisions separate. Neither extraction nor route match is task success. Actions are not executed; action-boundary errors indicate that the router offers documentation instead of clarifying the product scope, not that an external action occurred. No latency benchmark, model cost, LLM judging or real participant study has been run. Preserve raw failures and add an independently labelled holdout before selection claims. The poisoned-content gap recorded by `refusal_audit.py` remains unresolved and is not scored by these 30 queries.
