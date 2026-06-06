from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from .schemas import EvalConfig, EvalRunRow


def create_report_dir(config: EvalConfig) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_experiment = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in config.experiment)
    report_dir = config.reports_dir / f"{timestamp}_{safe_experiment}"
    report_dir.mkdir(parents=True, exist_ok=True)
    return report_dir


def write_reports(
    report_dir: Path,
    config: EvalConfig,
    rows: list[EvalRunRow],
    deterministic_summary: dict[str, Any],
    deterministic_frame: pd.DataFrame,
    ragas_frame: pd.DataFrame | None,
) -> None:
    raw_path = report_dir / "raw_results.jsonl"
    with raw_path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(row.model_dump_json() + "\n")

    deterministic_frame.to_csv(report_dir / "deterministic_metrics.csv", index=False)
    metrics_summary: dict[str, Any] = {"deterministic": deterministic_summary}
    if ragas_frame is not None:
        ragas_frame.to_csv(report_dir / "ragas_metrics.csv", index=False)
        numeric = ragas_frame.select_dtypes(include="number")
        metrics_summary["ragas"] = {column: float(numeric[column].mean()) for column in numeric.columns}

    (report_dir / "metrics.json").write_text(
        json.dumps(metrics_summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (report_dir / "summary.md").write_text(
        build_summary(config, rows, metrics_summary),
        encoding="utf-8",
    )


def build_summary(config: EvalConfig, rows: list[EvalRunRow], metrics_summary: dict[str, Any]) -> str:
    lines = [
        f"# RAG eval summary: {config.experiment}",
        "",
        "## Run configuration",
        "",
        f"- Base URL: `{config.base_url}`",
        f"- Query endpoint: `{config.query_endpoint}`",
        f"- Dataset: `{config.dataset}`",
        f"- Corpus: `{config.corpus}`",
        f"- Model: `{config.model or 'service default'}`",
        f"- Cases: {len(rows)}",
        "",
        "## Metrics",
        "",
    ]
    for group, values in metrics_summary.items():
        lines.append(f"### {group}")
        lines.append("")
        for key, value in values.items():
            if isinstance(value, float):
                lines.append(f"- {key}: {value:.4f}")
            else:
                lines.append(f"- {key}: {value}")
        lines.append("")

    lines.extend([
        "## Lowest-signal cases",
        "",
        "Review cases with empty retrievals, missing expected files, or low RAGAS scores first. Raw results and per-case metric CSV files are stored beside this summary.",
        "",
        "## Optimization guidance",
        "",
        "- Low context recall / expected contains rate: increase retrieval depth, lower similarity thresholds, improve query rewriting, or improve corpus chunking.",
        "- Low context precision: reduce noisy top-k, enable reranking, improve filters, or improve chunking.",
        "- Low faithfulness: tighten prompts, require reference-grounded answers, or improve reranking/context packing.",
        "- High latency: compare retrieval depth, hybrid retrieval, reranking, and generation model variants with the same dataset.",
    ])
    return "\n".join(lines)
