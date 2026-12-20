# alertadata

Tiny, dependency-free Python client for [Alertadata](https://alertadata.com/?ref=pypi): daily-refreshed public tenders, building permits, job postings, company registries and official economic calendars.

## Install

    pip install alertadata

## Usage

~~~python
import alertadata
print(alertadata.summary())                          # active records per category
rows = alertadata.sample(country="Spain", limit=20)  # clean live sample, no empty fields
alertadata.export_csv(rows, "spain_sample.csv")
~~~

Command line:

    alertadata summary
    alertadata sample --country Spain --kind tender --limit 10 --csv out.csv

kind is "tender" or "permit"; country accepts a country name (English or Spanish) or ISO code; query searches title, place, organisation and source.

## Get the full data

- Catalog: https://alertadata.com/catalog?ref=pypi
- Free search: https://alertadata.com/?ref=pypi
- One-click Google Colab notebook: https://colab.research.google.com/github/alertadata/alertadata-mcp/blob/main/notebooks/alertadata_public_tenders_permits_quickstart.ipynb
- Spain & Portugal tenders + BORME pack (USD 9.90): https://alertadata.gumroad.com/l/espana-portugal-licitaciones-borme?ref=pypi
- Data packs (50% launch discount): https://alertadata.gumroad.com/l/ijcciz/LAUNCH50?ref=pypi · https://alertadata.gumroad.com/l/grukcz/LAUNCH50?ref=pypi · https://alertadata.gumroad.com/l/sequc/LAUNCH50?ref=pypi

Support: soporte@alertadata.com · MIT licensed.
