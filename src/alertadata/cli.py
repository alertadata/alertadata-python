import argparse
import json
import sys

from . import summary, sample, export_csv


def main(argv=None):
    p = argparse.ArgumentParser(prog="alertadata", description="Alertadata open data client")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("summary", help="active records per category")
    s = sub.add_parser("sample", help="filter the clean live sample")
    s.add_argument("--kind", choices=["tender", "permit"])
    s.add_argument("--country")
    s.add_argument("--query")
    s.add_argument("--limit", type=int, default=20)
    s.add_argument("--csv", help="write results to this CSV file")
    a = p.parse_args(argv)
    if a.cmd == "summary":
        print(json.dumps(summary(), indent=2, ensure_ascii=False))
    else:
        rows = sample(a.kind, a.country, a.query, a.limit)
        if a.csv:
            print("wrote %d rows to %s" % (export_csv(rows, a.csv), a.csv))
        else:
            print(json.dumps(rows, indent=2, ensure_ascii=False))
    print("Full data: https://alertadata.com/catalog?ref=pypi", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
