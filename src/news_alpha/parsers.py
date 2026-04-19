from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from news_alpha.contracts import ParserContract
from news_alpha.models import ParsedDocument, ProvenanceRef, RawDocument
from news_alpha.serialization import canonical_json_dumps


def _parsed_document_id(
    *,
    raw_document_id: str,
    parser_name: str,
    parser_version: str,
    canonical_payload: dict[str, Any],
) -> str:
    canonical = canonical_json_dumps(canonical_payload)
    payload_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return f"parsed_{raw_document_id}_{parser_name}_{parser_version}_{payload_hash[:16]}"


class PlainTextParser(ParserContract):
    parser_name = "plaintext"
    parser_version = "1.0.0"

    def supports(self, raw_document: RawDocument) -> bool:
        return raw_document.content_type.startswith("text/")

    def parse(self, raw_document: RawDocument, artifacts_dir: Path) -> ParsedDocument:
        content_path = artifacts_dir / raw_document.raw_content_path
        content = content_path.read_bytes().decode("utf-8", errors="replace")
        title = content.splitlines()[0].strip() if content.strip() else ""
        provenance_refs = [
            ProvenanceRef(
                raw_document_id=raw_document.raw_document_id,
                raw_content_sha256=raw_document.raw_content_sha256,
            )
        ]
        serialized_refs = [
            item.model_dump(mode="json", exclude_none=True) for item in provenance_refs
        ]
        canonical_payload = {
            "raw_document_id": raw_document.raw_document_id,
            "raw_content_sha256": raw_document.raw_content_sha256,
            "parser_name": self.parser_name,
            "parser_version": self.parser_version,
            "title": title,
            "language": "unknown",
            "body_text": content,
            "entities": [],
            "parse_warnings": [],
            "provenance_refs": serialized_refs,
        }
        parsed_id = _parsed_document_id(
            raw_document_id=raw_document.raw_document_id,
            parser_name=self.parser_name,
            parser_version=self.parser_version,
            canonical_payload=canonical_payload,
        )
        return ParsedDocument(
            parsed_document_id=parsed_id,
            raw_document_id=raw_document.raw_document_id,
            raw_content_sha256=raw_document.raw_content_sha256,
            parser_name=self.parser_name,
            parser_version=self.parser_version,
            processed_at=raw_document.ingested_at,
            title=title,
            language="unknown",
            body_text=content,
            entities=[],
            parse_warnings=[],
            provenance_refs=provenance_refs,
        )


class MetadataOnlyParser(ParserContract):
    parser_name = "metadata_only"
    parser_version = "1.0.0"

    def supports(self, raw_document: RawDocument) -> bool:
        del raw_document
        return True

    def parse(self, raw_document: RawDocument, artifacts_dir: Path) -> ParsedDocument:
        del artifacts_dir
        provenance_refs = [
            ProvenanceRef(
                raw_document_id=raw_document.raw_document_id,
                raw_content_sha256=raw_document.raw_content_sha256,
            )
        ]
        title = str(raw_document.metadata.get("title", ""))
        warning = f"unsupported_content_type:{raw_document.content_type}"
        serialized_refs = [
            item.model_dump(mode="json", exclude_none=True) for item in provenance_refs
        ]
        canonical_payload = {
            "raw_document_id": raw_document.raw_document_id,
            "raw_content_sha256": raw_document.raw_content_sha256,
            "parser_name": self.parser_name,
            "parser_version": self.parser_version,
            "title": title,
            "language": "unknown",
            "body_text": "",
            "entities": [],
            "parse_warnings": [warning],
            "provenance_refs": serialized_refs,
        }
        parsed_id = _parsed_document_id(
            raw_document_id=raw_document.raw_document_id,
            parser_name=self.parser_name,
            parser_version=self.parser_version,
            canonical_payload=canonical_payload,
        )
        return ParsedDocument(
            parsed_document_id=parsed_id,
            raw_document_id=raw_document.raw_document_id,
            raw_content_sha256=raw_document.raw_content_sha256,
            parser_name=self.parser_name,
            parser_version=self.parser_version,
            processed_at=raw_document.ingested_at,
            title=title,
            language="unknown",
            body_text="",
            entities=[],
            parse_warnings=[warning],
            provenance_refs=provenance_refs,
        )
