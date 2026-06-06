from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

from .schemas import EvalConfig

ENV_PREFIX = "RAG_EVALS_"


def load_config(argv: list[str] | None = None) -> EvalConfig:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Run configurable RAG evaluation")
    parser.add_argument("--config", default="configs/local.yml")
    parser.add_argument("--base-url")
    parser.add_argument("--token")
    parser.add_argument("--dataset")
    parser.add_argument("--corpus")
    parser.add_argument("--experiment")
    parser.add_argument("--model")
    parser.add_argument("--reports-dir")
    parser.add_argument("--query-endpoint")
    parser.add_argument("--answer-path")
    parser.add_argument("--contexts-path")
    parser.add_argument("--context-text-path")
    parser.add_argument("--skip-upload", action="store_true")
    parser.add_argument("--upload", action="store_true")
    parser.add_argument("--skip-ragas", action="store_true")
    args = parser.parse_args(argv)

    config_path = Path(args.config)
    data: dict[str, Any] = {}
    if config_path.exists():
        data = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}

    env_mapping = {
        "base_url": getenv("BASE_URL"),
        "auth_token": getenv("AUTH_TOKEN"),
        "dataset": getenv("DATASET"),
        "corpus": getenv("CORPUS"),
        "experiment": getenv("EXPERIMENT"),
        "model": getenv("MODEL"),
        "reports_dir": getenv("REPORTS_DIR"),
        "query_endpoint": getenv("QUERY_ENDPOINT"),
        "answer_path": getenv("ANSWER_PATH"),
        "contexts_path": getenv("CONTEXTS_PATH"),
        "context_text_path": getenv("CONTEXT_TEXT_PATH"),
    }
    data.update({key: value for key, value in env_mapping.items() if value})

    cli_mapping = {
        "base_url": args.base_url,
        "auth_token": args.token,
        "dataset": args.dataset,
        "corpus": args.corpus,
        "experiment": args.experiment,
        "model": args.model,
        "reports_dir": args.reports_dir,
        "query_endpoint": args.query_endpoint,
        "answer_path": args.answer_path,
        "contexts_path": args.contexts_path,
        "context_text_path": args.context_text_path,
    }
    data.update({key: value for key, value in cli_mapping.items() if value})

    if args.upload:
        data["upload_corpus"] = True
    if args.skip_upload:
        data["upload_corpus"] = False
    if args.skip_ragas:
        data["run_ragas"] = False

    return EvalConfig.model_validate(data)


def getenv(name: str) -> str | None:
    return os.getenv(f"{ENV_PREFIX}{name}")
