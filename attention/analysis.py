from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re
from typing import Iterable

from .parse import AttentionRow


_VOLUME_MULT_RE = re.compile(r"(?:放大|為|之)\s*([0-9]+(?:\.[0-9]+)?)\s*倍")
_PCT_CHANGE_RE = re.compile(r"漲幅(?:達)?\s*([0-9]+(?:\.[0-9]+)?)%")
_CLAUSE_1_3_RE = re.compile(r"第(?:一|二|三|1|2|3)款")
_CLAUSE_10_RE = re.compile(r"第(?:十|10)款")
_TSE_FIRST_RE = re.compile(r"(第一款|第1款|累積收盤價漲幅)")


@dataclass
class AggregatedRow:
    market: str
    code: str
    name: str
    last_date: date
    reason: str
    volume_multiplier: float | None
    pct_change: float | None
    tse_clause1: int


def _extract_max(pattern: re.Pattern[str], text: str) -> float | None:
    matches = pattern.findall(text or "")
    if not matches:
        return None
    values = [float(value) for value in matches]
    return max(values) if values else None


def _has_clause_1_3(text: str) -> bool:
    return bool(_CLAUSE_1_3_RE.search(text or ""))


def _has_clause_10(text: str) -> bool:
    return bool(_CLAUSE_10_RE.search(text or ""))


def _tse_first_clause(text: str) -> int:
    return 1 if _TSE_FIRST_RE.search(text or "") else 0


def get_latest_dates(rows: Iterable[AttentionRow], count: int) -> list[date]:
    dates = sorted({row.date for row in rows})
    if not dates:
        return []
    if count <= 0:
        return []
    return dates[-count:]


def filter_by_latest_dates(rows: list[AttentionRow], count: int) -> tuple[list[AttentionRow], list[date]]:
    latest_dates = get_latest_dates(rows, count)
    if not latest_dates:
        return [], []
    date_set = set(latest_dates)
    filtered = [row for row in rows if row.date in date_set]
    return filtered, latest_dates


def build_report(rows: list[AttentionRow]) -> list[AggregatedRow]:
    if not rows:
        return []

    six_dates = get_latest_dates(rows, 6)
    six_set = set(six_dates)
    tse_dates = [row.date for row in rows if row.market == "TSE"]
    tse_latest_date = max(tse_dates) if tse_dates else None

    grouped: dict[tuple[str, str], list[dict[str, object]]] = {}
    for row in rows:
        key = (row.market, row.code)
        grouped.setdefault(key, []).append(
            {
                "row": row,
                "volume_multiplier": _extract_max(_VOLUME_MULT_RE, row.info),
                "pct_change": _extract_max(_PCT_CHANGE_RE, row.info),
                "tse_clause1": _tse_first_clause(row.info),
                "has_clause_10": _has_clause_10(row.info),
                "has_clause_1_3": _has_clause_1_3(row.info),
            }
        )

    results: list[AggregatedRow] = []
    for (market, code), items in grouped.items():
        last_item = max(items, key=lambda item: item["row"].date)
        last_date = last_item["row"].date
        name = last_item["row"].name

        count = 0
        for item in items:
            row = item["row"]
            if row.date in six_set and not item["has_clause_10"]:
                count += 1

        has_tse_clause = False
        if market == "TSE" and tse_latest_date is not None:
            for item in items:
                if item["row"].date == tse_latest_date and item["has_clause_1_3"]:
                    has_tse_clause = True
                    break

        reasons: list[str] = []
        if count >= 3:
            reasons.append("近六日三次注意")
        if market == "TSE" and has_tse_clause:
            reasons.append("昨日第一到第三款")
        if not reasons:
            continue

        volume_values = [item["volume_multiplier"] for item in items if item["volume_multiplier"] is not None]
        pct_values = [item["pct_change"] for item in items if item["pct_change"] is not None]
        volume_multiplier = max(volume_values) if volume_values else None
        pct_change = max(pct_values) if pct_values else None
        tse_clause1 = 1 if any(item["tse_clause1"] for item in items) else 0

        results.append(
            AggregatedRow(
                market=market,
                code=code,
                name=name,
                last_date=last_date,
                reason="；".join(reasons),
                volume_multiplier=volume_multiplier,
                pct_change=pct_change,
                tse_clause1=tse_clause1,
            )
        )

    return results
