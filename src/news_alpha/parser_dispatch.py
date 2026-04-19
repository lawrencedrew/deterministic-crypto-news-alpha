from __future__ import annotations

from pathlib import Path

from news_alpha.contracts import ParserContract
from news_alpha.models import ParsedDocument, RawDocument


class ParserDispatcher(ParserContract):
    """Deterministic parser dispatch with explicit fallback behavior."""

    parser_name = "dispatcher"
    parser_version = "1.0.0"

    def __init__(self, parsers: list[ParserContract], fallback_parser: ParserContract) -> None:
        self._ordered_parsers = sorted(parsers, key=lambda p: (p.parser_name, p.parser_version))
        self._fallback_parser = fallback_parser

    def supports(self, raw_document: RawDocument) -> bool:
        del raw_document
        return True

    def parse(self, raw_document: RawDocument, artifacts_dir: Path) -> ParsedDocument:
        for parser in self._ordered_parsers:
            if parser.supports(raw_document):
                return parser.parse(raw_document, artifacts_dir)
        return self._fallback_parser.parse(raw_document, artifacts_dir)
