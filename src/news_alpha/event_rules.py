from __future__ import annotations

import re
from dataclasses import dataclass

from news_alpha.models import EventType


@dataclass(frozen=True)
class EventRule:
    event_type: EventType
    keywords: tuple[str, ...]


EVENT_RULES: tuple[EventRule, ...] = (
    EventRule(
        EventType.PROTOCOL_SECURITY,
        ("exploit", "hack", "breach", "outage", "vulnerability", "fork"),
    ),
    EventRule(
        EventType.REGULATORY_LEGAL,
        ("sec", "regulator", "regulation", "lawsuit", "ban", "etf"),
    ),
    EventRule(
        EventType.EXCHANGE_MARKET_STRUCTURE,
        ("listing", "delisting", "trading halt", "exchange outage"),
    ),
    EventRule(
        EventType.TREASURY_TOKENOMICS,
        ("unlock", "burn", "mint", "emission", "treasury"),
    ),
    EventRule(
        EventType.CORPORATE_INSTITUTIONAL,
        ("partnership", "adoption", "investment", "acquisition"),
    ),
    EventRule(
        EventType.MACRO_CROSS_ASSET,
        ("cpi", "inflation", "fed", "interest rate", "macro"),
    ),
)

SYMBOL_RE = re.compile(
    r"\b(BTC|ETH|SOL|BNB|XRP|ADA|DOGE|DOT|AVAX|MATIC)\b",
    flags=re.IGNORECASE,
)
NAME_TO_SYMBOL: dict[str, str] = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL",
    "binance coin": "BNB",
    "ripple": "XRP",
    "cardano": "ADA",
    "dogecoin": "DOGE",
    "polkadot": "DOT",
    "avalanche": "AVAX",
    "polygon": "MATIC",
}


def normalize_text(text: str) -> str:
    return " ".join(text.lower().split())


def extract_asset_symbols(text: str) -> list[str]:
    found = {match.group(1).upper() for match in SYMBOL_RE.finditer(text)}
    lowered = text.lower()
    for name, symbol in NAME_TO_SYMBOL.items():
        if name in lowered:
            found.add(symbol)
    return sorted(found)


def classify_event_type(text: str) -> tuple[EventType, list[str]]:
    normalized = normalize_text(text)
    traces: list[str] = []
    for rule in EVENT_RULES:
        for keyword in rule.keywords:
            if keyword in normalized:
                traces.append(f"matched:{rule.event_type}:{keyword}")
                return rule.event_type, traces
    traces.append("matched:none")
    return EventType.OTHER_UNKNOWN, traces


def evidence_snippets(text: str, keywords: list[str], max_snippets: int = 3) -> list[str]:
    lines = [line.strip() for line in re.split(r"[\n\r\.]+", text) if line.strip()]
    snippets: list[str] = []
    lowered_keywords = [item.lower() for item in keywords]
    for line in lines:
        lowered = line.lower()
        if any(keyword in lowered for keyword in lowered_keywords):
            snippets.append(line)
        if len(snippets) >= max_snippets:
            break
    if not snippets:
        return ["insufficient_information"]
    return snippets
