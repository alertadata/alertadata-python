"""Command-line interface for Alertadata."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from .client import countries, export_csv, fetch_records, sectors, summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="alertadata",
        description="Alertadata open data client (public tenders & building permits)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("summary", help="active records per category")
    sub.add_parser("countries", help="live sample counts by country")
    sub.add_parser("sectors", help="live sample counts by sector/category")

    s = sub.add_parser("sample", help="filter the live public sample")
    s.add_argument("--kind", choices=["tender", "permit"])
    s.add_argument("--country")
    s.add_argument("--sector")
    s.add_argument("--query")
    s.add_argument("--min-amount", type=float)
    s.add_argument("--max-amount", type=float)
    s.add_argument("--currency")
    s.add_argument("--limit", type=int, default=20)
    s.add_argument("--csv", help="write results to this CSV file")

    args = parser.parse_args(argv)
    if args.cmd == "summary":
        print(json.dumps(summary(), indent=2, ensure_ascii=False))
    elif args.cmd == "countries":
        print(json.dumps(countries(), indent=2, ensure_ascii=False))
    elif args.cmd == "sectors":
        print(json.dumps(sectors(), indent=2, ensure_ascii=False))
    else:
        rows = fetch_records(
            kind=args.kind,
            country=args.country,
            sector=args.sector,
            query=args.query,
            min_amount=args.min_amount,
            max_amount=args.max_amount,
            currency=args.currency,
            limit=args.limit,
        )
        if args.csv:
            count = export_csv(rows, args.csv)
            print(f"wrote {count} rows to {args.csv}")
        else:
            print(json.dumps(rows, indent=2, ensure_ascii=False))

    print("Full catalog: https://alertadata.com/catalog?ref=pypi", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
