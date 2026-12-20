"""Tiny, dependency-free client for Alertadata open samples and live figures."""
import csv
import json
import urllib.request

__version__ = "0.1.0"
__all__ = ["summary", "sample", "export_csv", "BASE_URL"]

BASE_URL = "https://alertadata.com"
_UA = "alertadata-python/" + __version__
_FIELDS = {"t": "title", "k": "kind", "c": "country_code", "cn_en": "country",
           "loc": "location", "cat_en": "category", "org": "organisation",
           "src": "source", "d": "date"}


def _get(path, timeout=20):
    req = urllib.request.Request(BASE_URL + path, headers={"User-Agent": _UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def summary():
    """Active records per data category, from the live figures feed."""
    data = _get("/cifras.json")
    idx = data.get("indice_diario", {})
    out = {"date": idx.get("fecha"), "categories": {}}
    for name, c in (idx.get("categorias") or {}).items():
        out["categories"][name] = {k: v for k, v in c.items() if v not in (None, "")}
    out["total_records"] = sum(c.get("registros", 0) or 0 for c in out["categories"].values())
    return out


def sample(kind=None, country=None, query=None, limit=50):
    """Filter the clean live sample (tenders and building permits)."""
    items = _get("/buscador-muestra.json").get("items", [])
    rows = []
    for it in items:
        row = {new: it.get(old) for old, new in _FIELDS.items() if it.get(old) not in (None, "")}
        if kind and row.get("kind", "").lower() != kind.lower():
            continue
        if country:
            cc = country.lower()
            if cc not in (row.get("country", "").lower(), row.get("country_code", "").lower(), str(it.get("cn", "")).lower()):
                continue
        if query:
            hay = " ".join(str(row.get(f, "")) for f in ("title", "location", "organisation", "source")).lower()
            if query.lower() not in hay:
                continue
        rows.append(row)
        if limit and len(rows) >= limit:
            break
    return rows


def export_csv(rows, path):
    """Write rows (list of dicts) to a UTF-8 CSV file. Returns number of rows."""
    cols = [f for f in _FIELDS.values() if any(f in r for r in rows)]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return len(rows)
