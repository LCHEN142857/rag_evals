from __future__ import annotations

import json
from pathlib import Path

from .schemas import EvalCase


def load_cases(path: Path) -> list[EvalCase]:
    cases: list[EvalCase] = []
    seen_ids: set[str] = set()
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            case = EvalCase.model_validate(json.loads(line))
            if case.id in seen_ids:
                raise ValueError(f"Duplicate eval case id {case.id!r} at {path}:{line_number}")
            if not case.question.strip():
                raise ValueError(f"Question must not be blank at {path}:{line_number}")
            if not case.ground_truth.strip():
                raise ValueError(f"Ground truth must not be blank at {path}:{line_number}")
            seen_ids.add(case.id)
            cases.append(case)
    if not cases:
        raise ValueError(f"No eval cases found in {path}")
    return cases
