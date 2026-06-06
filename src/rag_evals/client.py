from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx

from .auth import build_auth_headers
from .mapping import as_dict, as_list, compact_headers, get_path
from .schemas import DocumentStatus, EvalConfig, RagResponse, RetrievedContext, SourceReference, UploadResponse


class RagServiceClient:
    def __init__(self, config: EvalConfig, timeout: float = 60.0) -> None:
        self.config = config
        headers = dict(config.headers)
        headers.update(build_auth_headers(config.auth_token, config.auth_header_name, config.auth_header_prefix))
        self.client = httpx.Client(
            base_url=config.base_url.rstrip("/"),
            headers=compact_headers(headers),
            timeout=timeout,
        )

    def close(self) -> None:
        self.client.close()

    def __enter__(self) -> "RagServiceClient":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def upload_document(self, path: Path) -> UploadResponse:
        with path.open("rb") as handle:
            response = self.client.post(
                self.config.upload_endpoint,
                files={self.config.upload_file_field: (path.name, handle)},
            )
        response.raise_for_status()
        data = response.json()
        return UploadResponse(
            document_id=string_or_none(get_path(data, self.config.upload_response_document_id_path)),
            file_name=string_or_none(get_path(data, self.config.upload_response_file_name_path, path.name)),
            status=string_or_none(get_path(data, self.config.upload_response_status_path)),
            raw=as_dict(data),
        )

    def document_status(self, document_id: str) -> DocumentStatus:
        endpoint = self.config.status_endpoint_template.format(document_id=document_id)
        response = self.client.get(endpoint)
        response.raise_for_status()
        data = response.json()
        return DocumentStatus(
            document_id=document_id,
            file_name=string_or_none(get_path(data, self.config.status_file_name_path)),
            status=string_or_none(get_path(data, self.config.status_field_path, "")) or "",
            error_message=string_or_none(get_path(data, self.config.status_error_path)),
            raw=as_dict(data),
        )

    def query(self, question: str) -> RagResponse:
        payload: dict[str, Any] = {self.config.question_field: question}
        if self.config.model:
            payload[self.config.model_field] = self.config.model
        if self.config.session_id:
            payload[self.config.session_id_field] = self.config.session_id

        response = self.client.post(self.config.query_endpoint, json=payload)
        response.raise_for_status()
        data = response.json()
        return self._parse_query_response(question, as_dict(data))

    def _parse_query_response(self, question: str, data: dict[str, Any]) -> RagResponse:
        contexts = []
        for index, item in enumerate(as_list(get_path(data, self.config.contexts_path)), start=1):
            raw = as_dict(item)
            contexts.append(RetrievedContext(
                rank=index,
                id=string_or_none(get_path(raw, self.config.context_id_path)),
                text=string_or_none(get_path(raw, self.config.context_text_path, "")) or "",
                file_name=string_or_none(get_path(raw, self.config.context_file_path)),
                document_id=string_or_none(get_path(raw, self.config.context_document_id_path)),
                url=string_or_none(get_path(raw, self.config.context_url_path)),
                metadata=as_dict(get_path(raw, self.config.context_metadata_path, {})),
                raw=raw,
            ))

        sources = []
        for item in as_list(get_path(data, self.config.sources_path)):
            raw = as_dict(item)
            sources.append(SourceReference(
                fileName=string_or_none(get_path(raw, self.config.source_file_path)),
                url=string_or_none(get_path(raw, self.config.source_url_path)),
                preview=string_or_none(get_path(raw, self.config.source_preview_path)),
                raw=raw,
            ))

        return RagResponse(
            question=question,
            answer=string_or_none(get_path(data, self.config.answer_path, "")) or "",
            contexts=contexts,
            sources=sources,
            latency_ms=get_path(data, self.config.latency_path),
            raw=data,
        )


def string_or_none(value: Any) -> str | None:
    if value is None:
        return None
    return str(value)
