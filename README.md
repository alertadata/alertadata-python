# alertadata

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/alertadata/alertadata-python/blob/main/examples/explorar_licitaciones.ipynb)
[![PyPI version](https://img.shields.io/pypi/v/alertadata.svg)](https://pypi.org/project/alertadata/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

<!-- alertadata-conversion-start -->
> **Explore & Download Full Daily Data on Alertadata**
> - **Interactive live explorer:** [Search public tenders, grants & new companies in your browser](https://alertadata.com/explorer/?ref=github)
> - **Free updated samples:** [Download fresh CSV/JSON samples](https://alertadata.com/samples?ref=github)
> - **Full catalog (53 unique products):** [44 live APIs & 31 daily CSV/JSON packs](https://alertadata.com/catalog?ref=github) · [AI Agents & MCP](https://alertadata.com/agents?ref=github)
> - **Launch offer:** **50% off** with code `LAUNCH50` until 16 March 2027 on standard Gumroad full data packs (excludes Apify API plans and the $9.90 Spain & Portugal starter pack).
<!-- alertadata-conversion-end -->

<!-- alertadata-quickstart-start -->
### 10-line quickstart (live sample -> clean CSV)
```python
import alertadata

# 1. Pull fresh public tenders & building permits (zero empty fields)
stats = alertadata.summary()
rows = alertadata.sample(country="Spain", kind="tender", limit=25)
print(f"Fetched {len(rows)} tenders | live explorer: https://alertadata.com/explorer/?ref=github")

# 2. Save clean CSV locally
alertadata.to_csv(rows, "alertadata_tenders.csv")
# Full daily catalog (53 unique products): https://alertadata.com/catalog?ref=github
```
<!-- alertadata-quickstart-end -->

Official zero-dependency Python client for **[Alertadata](https://alertadata.com/?ref=github)** — daily-refreshed public tenders, building permits, job postings, and company registries.

- **Zero external dependencies**: pure Python standard library (`urllib`, `csv`, `json`, `dataclasses`), compatible with Python 3.9+.
- **Clean data**: empty fields and placeholder values are stripped automatically.
- **Interactive notebook**: explore live tenders in 1 click in [Google Colab](https://colab.research.google.com/github/alertadata/alertadata-python/blob/main/examples/explorar_licitaciones.ipynb).

## Installation

From PyPI:

```bash
pip install alertadata
```

Latest version directly from GitHub:

```bash
pip install git+https://github.com/alertadata/alertadata-python.git
```

## Quick start

```python
import alertadata

# Daily active record counts across categories
print(alertadata.summary())

# Download and filter live sample records
rows = alertadata.fetch_records(kind="tender", country="Spain", limit=20)

# Search by keyword and minimum budget
results = alertadata.search("obra", min_amount=1000, limit=10)

# Counts by country and sector
print(alertadata.countries(rows))
print(alertadata.sectors(rows))

# Export clean CSV (only populated columns)
alertadata.export_csv(rows, "spain_tenders.csv")
```

### Command-line interface

```bash
alertadata summary
alertadata countries
alertadata sectors
alertadata sample --kind tender --country Spain --limit 10 --csv out.csv
```

## Links

- Website & free search: https://alertadata.com/?ref=github
- Full data catalog: https://alertadata.com/catalog?ref=github
- Telegram daily alerts channel: https://t.me/alertadata
- Google Colab quickstart: https://colab.research.google.com/github/alertadata/alertadata-python/blob/main/examples/explorar_licitaciones.ipynb
- Support: soporte@alertadata.com

---

## Feedback

Found the package useful? A star on GitHub or a short issue on what you use it for helps other analysts find it. If you need an extra field, country or source, let us know at soporte@alertadata.com.

## En español

Cliente oficial en Python sin dependencias externas para **[Alertadata](https://alertadata.com/?ref=github)**: licitaciones públicas, licencias de obra, ofertas de empleo y registros mercantiles actualizados a diario.

- **Abre el cuaderno interactivo en un clic en Google Colab:** [Explorar licitaciones públicas](https://colab.research.google.com/github/alertadata/alertadata-python/blob/main/examples/explorar_licitaciones.ipynb)
- **Instalación desde PyPI:** `pip install alertadata`
- **Instalación directa desde GitHub:** `pip install git+https://github.com/alertadata/alertadata-python.git`

### Ejemplo rápido

```python
import alertadata

resumen = alertadata.summary()
registros = alertadata.fetch_records(kind="tender", min_amount=1000, limit=25)
print(alertadata.countries(registros))
print(alertadata.sectors(registros))
alertadata.export_csv(registros, "licitaciones.csv")
```

- Web y buscador gratuito: https://alertadata.com/?ref=github
- Catálogo completo: https://alertadata.com/catalog · Muestras gratuitas: https://alertadata.com/samples
- Canal de avisos en Telegram: https://t.me/alertadata
- Soporte: soporte@alertadata.com · Licencia MIT.


## Cross-Vertical Corporate Intelligence Recipes

See [cross-vertical-cases.md](cross-vertical-cases.md) (or the [live interactive page](https://alertadata.com/cases?ref=github_casos)) for 3 copy-paste SQL & Python examples verified on official records: UK Companies House x The Gazette insolvencies, France INSEE Sirene x Sitadel2 building permits, and EU/UK/OFAC sanctions.
