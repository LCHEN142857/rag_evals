from __future__ import annotations

from typing import Any

import pandas as pd
from datasets import Dataset

from .schemas import EvalRunRow


RAGAS_METRIC_NAMES = [
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
    "answer_correctness",
]


def evaluate_with_ragas(rows: list[EvalRunRow]) -> pd.DataFrame:
    try:
        from ragas import evaluate
        from ragas.metrics import (
            answer_correctness,
            answer_relevancy,
            context_precision,
            context_recall,
            faithfulness,
        )
    except ImportError as exc:
        raise RuntimeError("RAGAS is not installed. Run `pip install -e .` in the project root.") from exc

    dataset = Dataset.from_list([
        {
            "question": row.question,
            "answer": row.answer,
            "contexts": row.contexts,
            "ground_truth": row.ground_truth,
        }
        for row in rows
    ])
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision, context_recall, answer_correctness],
    )
    frame = result.to_pandas()
    frame.insert(0, "id", [row.id for row in rows])
    return frame


def deterministic_metrics(rows: list[EvalRunRow]) -> tuple[dict[str, Any], pd.DataFrame]:
    records: list[dict[str, Any]] = []
    for row in rows:
        joined_context = "\n".join(row.contexts).lower()
        context_files = {name for name in row.context_files if name}
        expected_files = set(row.expected_context_files)
        expected_contains = row.expected_context_contains
        file_hit = not expected_files or bool(expected_files & context_files)
        contains_hits = [text for text in expected_contains if text.lower() in joined_context]
        contains_rate = 1.0 if not expected_contains else len(contains_hits) / len(expected_contains)
        records.append({
            "id": row.id,
            "expected_file_hit": file_hit,
            "expected_context_contains_rate": contains_rate,
            "empty_retrieval": len(row.contexts) == 0,
            "context_count": len(row.contexts),
            "latency_ms": row.latency_ms,
            "reference_only_refusal": "当前文档信息不足，无法回答这个问题。" in row.answer,
            "general_answer": "未匹配到可用参考文档" in row.answer,
        })

    frame = pd.DataFrame.from_records(records)
    summary = {
        "case_count": len(rows),
        "expected_file_hit_rate": float(frame["expected_file_hit"].mean()) if len(frame) else 0.0,
        "expected_context_contains_rate": float(frame["expected_context_contains_rate"].mean()) if len(frame) else 0.0,
        "empty_retrieval_rate": float(frame["empty_retrieval"].mean()) if len(frame) else 0.0,
        "avg_context_count": float(frame["context_count"].mean()) if len(frame) else 0.0,
        "reference_only_refusal_rate": float(frame["reference_only_refusal"].mean()) if len(frame) else 0.0,
        "general_answer_rate": float(frame["general_answer"].mean()) if len(frame) else 0.0,
    }
    if "latency_ms" in frame and frame["latency_ms"].notna().any():
        summary["latency_p50_ms"] = float(frame["latency_ms"].quantile(0.5))
        summary["latency_p95_ms"] = float(frame["latency_ms"].quantile(0.95))
    return summary, frame
