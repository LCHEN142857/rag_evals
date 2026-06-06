from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    id: str
    question: str
    ground_truth: str
    expected_context_files: list[str] = Field(default_factory=list)
    expected_context_contains: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    difficulty: str | None = None
    notes: str | None = None


class SourceReference(BaseModel):
    fileName: str | None = None
    url: str | None = None
    preview: str | None = None
    raw: dict[str, Any] = Field(default_factory=dict)


class UploadResponse(BaseModel):
    document_id: str | None = None
    file_name: str | None = None
    status: str | None = None
    raw: dict[str, Any] = Field(default_factory=dict)


class DocumentStatus(BaseModel):
    document_id: str | None = None
    file_name: str | None = None
    status: str
    error_message: str | None = None
    raw: dict[str, Any] = Field(default_factory=dict)


class RetrievedContext(BaseModel):
    rank: int
    id: str | None = None
    text: str
    file_name: str | None = None
    document_id: str | None = None
    url: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    raw: dict[str, Any] = Field(default_factory=dict)


class RagResponse(BaseModel):
    question: str
    answer: str
    contexts: list[RetrievedContext] = Field(default_factory=list)
    sources: list[SourceReference] = Field(default_factory=list)
    latency_ms: int | float | None = None
    raw: dict[str, Any] = Field(default_factory=dict)


class EvalRunRow(BaseModel):
    id: str
    question: str
    ground_truth: str
    answer: str
    contexts: list[str]
    context_files: list[str]
    sources: list[SourceReference]
    expected_context_files: list[str] = Field(default_factory=list)
    expected_context_contains: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    difficulty: str | None = None
    latency_ms: int | float | None = None
    raw_response: dict[str, Any]


class EvalConfig(BaseModel):
    base_url: str = "http://localhost:8000"
    auth_token: str | None = None
    auth_header_name: str = "Authorization"
    auth_header_prefix: str | None = "Bearer"
    headers: dict[str, str] = Field(default_factory=dict)

    dataset: Path = Path("datasets/sample_qa.jsonl")
    corpus: Path = Path("datasets/sample_corpus")
    experiment: str = "baseline"
    reports_dir: Path = Path("reports")
    run_ragas: bool = True

    upload_corpus: bool = False
    upload_endpoint: str = "/documents/upload"
    upload_file_field: str = "file"
    upload_response_document_id_path: str = "documentId"
    upload_response_file_name_path: str = "fileName"
    upload_response_status_path: str = "status"
    status_endpoint_template: str = "/documents/{document_id}"
    status_field_path: str = "status"
    status_file_name_path: str = "fileName"
    status_error_path: str = "errorMessage"
    completed_status: str = "COMPLETED"
    failed_status: str = "FAILED"
    poll_interval_seconds: float = 2.0
    poll_timeout_seconds: float = 180.0

    query_endpoint: str = "/rag/query"
    question_field: str = "question"
    model: str | None = None
    model_field: str = "model"
    session_id: str | None = None
    session_id_field: str = "sessionId"
    answer_path: str = "answer"
    contexts_path: str = "retrieval.contexts"
    context_text_path: str = "text"
    context_file_path: str = "fileName"
    context_id_path: str = "id"
    context_document_id_path: str = "documentId"
    context_url_path: str = "url"
    context_metadata_path: str = "metadata"
    sources_path: str = "sources"
    source_file_path: str = "fileName"
    source_url_path: str = "url"
    source_preview_path: str = "preview"
    latency_path: str = "totalLatencyMs"
