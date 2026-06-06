from __future__ import annotations

import time
from pathlib import Path

from rich.console import Console

from .client import RagServiceClient
from .schemas import DocumentStatus, EvalConfig

SUPPORTED_SUFFIXES = {".pdf", ".docx", ".xlsx", ".xls", ".txt", ".csv", ".md"}
console = Console()


def upload_and_wait(client: RagServiceClient, config: EvalConfig) -> list[DocumentStatus]:
    files = sorted(path for path in config.corpus.iterdir() if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES)
    if not files:
        raise ValueError(f"No supported corpus files found in {config.corpus}")

    uploads = []
    for path in files:
        console.print(f"Uploading corpus file: {path.name}")
        upload = client.upload_document(path)
        if not upload.document_id:
            raise ValueError(
                f"Upload response for {path.name} did not contain a document id at "
                f"{config.upload_response_document_id_path!r}."
            )
        uploads.append(upload)

    deadline = time.monotonic() + config.poll_timeout_seconds
    completed: dict[str, DocumentStatus] = {}
    while time.monotonic() < deadline:
        for upload in uploads:
            document_id = upload.document_id or ""
            if document_id in completed:
                continue
            status = client.document_status(document_id)
            if status.status == config.failed_status:
                raise RuntimeError(
                    f"Document {status.file_name or upload.file_name or document_id} failed processing: "
                    f"{status.error_message or 'unknown error'}"
                )
            if status.status == config.completed_status:
                completed[document_id] = status
        if len(completed) == len(uploads):
            return [completed[upload.document_id or ""] for upload in uploads]
        time.sleep(config.poll_interval_seconds)

    pending = [upload.file_name or upload.document_id for upload in uploads if upload.document_id not in completed]
    raise TimeoutError(f"Timed out waiting for documents to complete: {pending}")
