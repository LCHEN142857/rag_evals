# RAG Evals

A configurable Python + RAGAS evaluation harness for RAG applications.

The tool evaluates a real RAG service over HTTP. It does not reimplement retrieval or generation in Python. You describe your service contract in YAML/CLI options: endpoint paths, auth header, request field names, and response JSON paths for answer and retrieved contexts.

## Install

```bash
cd D:/workspace/Projects/github/rag_evals
python -m venv .venv
source .venv/Scripts/activate
pip install -e .[dev]
```

If RAGAS should use an OpenAI-compatible evaluator LLM, install the optional adapter too:

```bash
pip install -e .[openai]
```

## Configure a RAG service

Copy `configs/local.yml` and edit it for your project:

```yaml
base_url: http://localhost:8000
auth_token: your-token-or-null
auth_header_name: Authorization
auth_header_prefix: Bearer

query_endpoint: /rag/query
question_field: question
answer_path: answer
contexts_path: retrieval.contexts
context_text_path: text
context_file_path: fileName
sources_path: sources
latency_path: totalLatencyMs
```

JSON paths use dot notation. For example, if your service returns:

```json
{
  "data": {
    "answer": "...",
    "chunks": [
      { "content": "context text", "source": "manual.pdf" }
    ]
  }
}
```

configure:

```yaml
answer_path: data.answer
contexts_path: data.chunks
context_text_path: content
context_file_path: source
```

## Optional corpus upload

If your RAG project exposes upload/status endpoints, enable:

```yaml
upload_corpus: true
upload_endpoint: /documents/upload
upload_file_field: file
upload_response_document_id_path: documentId
status_endpoint_template: /documents/{document_id}
status_field_path: status
completed_status: COMPLETED
failed_status: FAILED
```

If the target project already has indexed data, keep `upload_corpus: false`.

## Run evaluation

```bash
RAG_EVALS_BASE_URL=http://localhost:8000 \
RAG_EVALS_AUTH_TOKEN=your-token \
rag-evals \
  --config configs/local.yml \
  --dataset datasets/sample_qa.jsonl \
  --corpus datasets/sample_corpus \
  --experiment baseline
```

To skip model-based RAGAS scoring and only collect deterministic metrics:

```bash
rag-evals --config configs/local.yml --skip-ragas
```

You can also run as a module:

```bash
python -m rag_evals.runner --config configs/local.yml
```

## Outputs

Each run writes:

```text
reports/{timestamp}_{experiment}/
  raw_results.jsonl
  deterministic_metrics.csv
  ragas_metrics.csv
  metrics.json
  summary.md
```

## Dataset schema

Each JSONL row should include:

```json
{
  "id": "refund-001",
  "question": "What is the refund window?",
  "ground_truth": "Customers can request a refund within 30 days of purchase.",
  "expected_context_files": ["product_knowledge.txt"],
  "expected_context_contains": ["30 days", "refund"],
  "tags": ["refund", "policy"],
  "difficulty": "easy"
}
```

## Metrics

RAGAS metrics:

- faithfulness
- answer_relevancy
- context_precision
- context_recall
- answer_correctness

Deterministic metrics:

- expected_file_hit_rate
- expected_context_contains_rate
- empty_retrieval_rate
- avg_context_count
- latency_p50_ms / latency_p95_ms
- reference_only_refusal_rate
- general_answer_rate

## Environment variables

Supported overrides use the `RAG_EVALS_` prefix:

- `RAG_EVALS_BASE_URL`
- `RAG_EVALS_AUTH_TOKEN`
- `RAG_EVALS_DATASET`
- `RAG_EVALS_CORPUS`
- `RAG_EVALS_EXPERIMENT`
- `RAG_EVALS_MODEL`
- `RAG_EVALS_REPORTS_DIR`
- `RAG_EVALS_QUERY_ENDPOINT`
- `RAG_EVALS_ANSWER_PATH`
- `RAG_EVALS_CONTEXTS_PATH`
- `RAG_EVALS_CONTEXT_TEXT_PATH`
