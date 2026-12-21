"""Zero-dependency Python client for Alertadata live open data and daily figures."""
from __future__ import annotations

import csv
import io
import json
import os
import re
import urllib.request
from collections import Counter
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

__version__ = "0.2.0"

BASE_URL = "https://alertadata.com"
_USER_AGENT = f"alertadata-python/{__version__}"

_FIELD_MAP: dict[str, str] = {
    "t": "title",
    "k": "kind",
    "c": "country_code",
    "cn_en": "country",
    "cn": "country_local",
    "loc": "location",
    "cat_en": "category",
    "cat": "category_local",
    "org": "organisation",
    "src": "source",
    "d": "date",
    "a": "amount",
}

FIELDS: tuple[str, ...] = tuple(_FIELD_MAP.values())

_EMPTY_VALUES = {"", "null", "n/a", "-", "—", "none", "undefined"}
_AMOUNT_RE = re.compile(r"([0-9][0-9.,]*)(?:\s*([A-Za-z]{3}|[€$£]))?")


@dataclass(frozen=True)
class Record:
    """Structured representation of a live Alertadata sample record."""

    title: str
    kind: str = ""
    country_code: str = ""
    country: str = ""
    country_local: str = ""
    location: str = ""
    category: str = ""
    category_local: str = ""
    organisation: str = ""
    source: str = ""
    date: str = ""
    amount: str = ""

    @classmethod
    def from_dict(cls, row: Mapping[str, Any]) -> "Record":
        return cls(
            title=str(row.get("title", "")),
            kind=str(row.get("kind", "")),
            country_code=str(row.get("country_code", "")),
            country=str(row.get("country", "")),
            country_local=str(row.get("country_local", "")),
            location=str(row.get("location", "")),
            category=str(row.get("category", "")),
            category_local=str(row.get("category_local", "")),
            organisation=str(row.get("organisation", "")),
            source=str(row.get("source", "")),
            date=str(row.get("date", "")),
            amount=str(row.get("amount", "")),
        )

    def to_dict(self) -> dict[str, str]:
        return {
            field: value
            for field in FIELDS
            if not _is_empty(value := getattr(self, field, ""))
        }


def _is_empty(value: Any) -> bool:
    if value is None:
        return True
    return str(value).strip().lower() in _EMPTY_VALUES


def _get(path: str, timeout: int = 20) -> dict[str, Any]:
    req = urllib.request.Request(
        BASE_URL + path,
        headers={"User-Agent": _USER_AGENT, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _normalise_item(item: Mapping[str, Any]) -> dict[str, str]:
    row: dict[str, str] = {}
    for raw_key, clean_key in _FIELD_MAP.items():
        val = item.get(raw_key)
        if not _is_empty(val):
            row[clean_key] = str(val).strip()
    return row


def parse_amount(value: str | None) -> tuple[float | None, str | None]:
    """Parse an amount string like '4,284 BRL' or '125,000 EUR' into (value, currency)."""
    if _is_empty(value):
        return None, None
    match = _AMOUNT_RE.search(str(value).strip())
    if not match:
        return None, None
    num_str = match.group(1)
    curr = match.group(2).upper() if match.group(2) else None
    # Handle thousands separators vs decimal separators
    if "," in num_str and "." in num_str:
        if num_str.rfind(",") > num_str.rfind("."):
            num_str = num_str.replace(".", "").replace(",", ".")
        else:
            num_str = num_str.replace(",", "")
    elif "," in num_str:
        parts = num_str.split(",")
        if len(parts[-1]) == 3:
            num_str = num_str.replace(",", "")
        else:
            num_str = num_str.replace(",", ".")
    try:
        return float(num_str), curr
    except ValueError:
        return None, curr


def summary(timeout: int = 20) -> dict[str, Any]:
    """Return active records per data category from the live figures feed (/cifras.json)."""
    data = _get("/cifras.json", timeout=timeout)
    idx = data.get("indice_diario") or {}
    categories: dict[str, dict[str, Any]] = {}
    for name, cat_data in (idx.get("categorias") or {}).items():
        if isinstance(cat_data, Mapping):
            categories[name] = {k: v for k, v in cat_data.items() if not _is_empty(v)}
    total = sum(int(c.get("registros", 0) or 0) for c in categories.values())
    out: dict[str, Any] = {
        "date": idx.get("fecha"),
        "generated_utc": idx.get("generado_utc") or data.get("generado_utc"),
        "total_records": total,
        "categories": categories,
    }
    return {k: v for k, v in out.items() if v is not None}


def fetch_records(
    *,
    kind: str | None = None,
    country: str | None = None,
    sector: str | None = None,
    query: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    currency: str | None = None,
    limit: int | None = None,
    timeout: int = 20,
) -> list[dict[str, str]]:
    """Download and filter the live public sample from /buscador-muestra.json.

    Every returned row contains only populated fields (never empty strings or placeholders).
    """
    payload = _get("/buscador-muestra.json", timeout=timeout)
    items = payload.get("items") or []
    rows: list[dict[str, str]] = []

    kind_l = kind.strip().lower() if kind else None
    country_l = country.strip().lower() if country else None
    sector_l = sector.strip().lower() if sector else None
    query_l = query.strip().lower() if query else None
    currency_u = currency.strip().upper() if currency else None

    for item in items:
        row = _normalise_item(item)
        if not row.get("title"):
            continue

        if kind_l and row.get("kind", "").lower() != kind_l:
            continue

        if country_l:
            candidates = {
                row.get("country", "").lower(),
                row.get("country_local", "").lower(),
                row.get("country_code", "").lower(),
            }
            if country_l not in candidates:
                continue

        if sector_l:
            sector_hay = " ".join(
                (row.get("category", ""), row.get("category_local", ""))
            ).lower()
            if sector_l not in sector_hay:
                continue

        if query_l:
            hay = " ".join(row.values()).lower()
            if query_l not in hay:
                continue

        if min_amount is not None or max_amount is not None or currency_u is not None:
            amount_val, amount_curr = parse_amount(row.get("amount"))
            if currency_u and amount_curr != currency_u:
                continue
            if min_amount is not None and (amount_val is None or amount_val < min_amount):
                continue
            if max_amount is not None and (amount_val is None or amount_val > max_amount):
                continue

        rows.append(row)
        if limit is not None and limit > 0 and len(rows) >= limit:
            break

    return rows


def sample(
    kind: str | None = None,
    country: str | None = None,
    query: str | None = None,
    limit: int = 50,
    *,
    sector: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    currency: str | None = None,
    timeout: int = 20,
) -> list[dict[str, str]]:
    """Backward-compatible alias for fetch_records with a default limit of 50."""
    return fetch_records(
        kind=kind,
        country=country,
        sector=sector,
        query=query,
        min_amount=min_amount,
        max_amount=max_amount,
        currency=currency,
        limit=limit,
        timeout=timeout,
    )


def search(
    query: str,
    *,
    kind: str | None = None,
    country: str | None = None,
    sector: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    currency: str | None = None,
    limit: int = 50,
    timeout: int = 20,
) -> list[dict[str, str]]:
    """Search live sample records by keyword across title, location, organisation and source."""
    return fetch_records(
        kind=kind,
        country=country,
        sector=sector,
        query=query,
        min_amount=min_amount,
        max_amount=max_amount,
        currency=currency,
        limit=limit,
        timeout=timeout,
    )


def countries(
    records: Sequence[Mapping[str, Any]] | None = None,
    *,
    timeout: int = 20,
) -> dict[str, int]:
    """Return record counts per country, sorted descending by count."""
    rows = records if records is not None else fetch_records(timeout=timeout)
    counts = Counter(
        str(r["country"]) for r in rows if not _is_empty(r.get("country"))
    )
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def sectors(
    records: Sequence[Mapping[str, Any]] | None = None,
    *,
    timeout: int = 20,
) -> dict[str, int]:
    """Return record counts per sector/category, sorted descending by count."""
    rows = records if records is not None else fetch_records(timeout=timeout)
    counts = Counter(
        str(r["category"]) for r in rows if not _is_empty(r.get("category"))
    )
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def _active_columns(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    ordered = [f for f in FIELDS if any(not _is_empty(r.get(f)) for r in rows)]
    extras: list[str] = []
    seen = set(ordered)
    for row in rows:
        for key, val in row.items():
            if key not in seen and not _is_empty(val):
                seen.add(key)
                extras.append(key)
    return ordered + extras


def to_csv(rows: Sequence[Mapping[str, Any]]) -> str:
    """Serialize rows (list of dicts) to a UTF-8 CSV string containing only populated columns."""
    if not rows:
        return ""
    cols = _active_columns(rows)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: row.get(c, "") for c in cols})
    return buf.getvalue()


def export_csv(rows: Sequence[Mapping[str, Any]], path: str | os.PathLike[str]) -> int:
    """Write rows (list of dicts) to a UTF-8 CSV file. Returns number of rows written."""
    csv_text = to_csv(rows)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        fh.write(csv_text)
    return len(rows)
