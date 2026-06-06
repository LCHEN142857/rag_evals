from __future__ import annotations

from rich.console import Console
from rich.progress import track

from .client import RagServiceClient
from .config import load_config
from .dataset import load_cases
from .ragas_eval import deterministic_metrics, evaluate_with_ragas
from .report import create_report_dir, write_reports
from .schemas import EvalRunRow
from .uploader import upload_and_wait

console = Console()


def run(argv: list[str] | None = None) -> None:
    config = load_config(argv)
    cases = load_cases(config.dataset)
    report_dir = create_report_dir(config)

    with RagServiceClient(config) as client:
        if config.upload_corpus:
            uploaded = upload_and_wait(client, config)
            console.print(f"Indexed {len(uploaded)} corpus documents.")

        rows: list[EvalRunRow] = []
        for case in track(cases, description="Running eval cases"):
            response = client.query(case.question)
            rows.append(EvalRunRow(
                id=case.id,
                question=case.question,
                ground_truth=case.ground_truth,
                answer=response.answer,
                contexts=[context.text for context in response.contexts],
                context_files=[context.file_name or "" for context in response.contexts],
                sources=response.sources,
                expected_context_files=case.expected_context_files,
                expected_context_contains=case.expected_context_contains,
                tags=case.tags,
                difficulty=case.difficulty,
                latency_ms=response.latency_ms,
                raw_response=response.raw,
            ))

    deterministic_summary, deterministic_frame = deterministic_metrics(rows)
    ragas_frame = None
    if config.run_ragas:
        ragas_frame = evaluate_with_ragas(rows)

    write_reports(report_dir, config, rows, deterministic_summary, deterministic_frame, ragas_frame)
    console.print(f"Report written to: {report_dir}")


def main() -> None:
    run()


if __name__ == "__main__":
    main()
