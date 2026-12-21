"""Unit and live integration tests for the alertadata Python client."""
from __future__ import annotations

import os
import tempfile
import unittest
from unittest.mock import patch

import alertadata
from alertadata import client


MOCK_CIFRAS = {
    "generado_utc": "2026-12-20T07:30:20Z",
    "indice_diario": {
        "fecha": "2026-12-20",
        "generado_utc": "2026-12-20T07:30:20Z",
        "categorias": {
            "tenders": {"registros": 325030, "nuevas": 53205, "fuentes": 40},
            "jobs": {"registros": 890858, "nuevas": 13197, "fuentes": 154},
            "companies": {"registros": 364220, "retiradas": None, "fuentes": 25},
        },
    },
}

MOCK_MUESTRA = {
    "updated_at": "2026-12-20T07:30:00Z",
    "total": 3,
    "items": [
        {
            "t": "Servicio de mantenimiento de edificios públicos",
            "k": "tender",
            "c": "ES",
            "cn": "España",
            "cn_en": "Spain",
            "loc": "Madrid",
            "cat": "Servicios",
            "cat_en": "Services",
            "org": "Ayuntamiento de Madrid",
            "src": "PLACSP (ES)",
            "d": "2026-12-20",
            "a": "125,000 EUR",
        },
        {
            "t": "AQUISIÇÃO DE EQUIPAMENTOS DE INFORMÁTICA",
            "k": "tender",
            "c": "BR",
            "cn": "Brasil",
            "cn_en": "Brazil",
            "loc": "Salvador",
            "cat": "Licitación pública",
            "cat_en": "Public tender",
            "org": "UFBA",
            "src": "PNCP (BR)",
            "d": "2026-12-20",
            "a": "4,284 BRL",
        },
        {
            "t": "Commercial Roof Replacement Permit",
            "k": "permit",
            "c": "US",
            "cn": "Estados Unidos",
            "cn_en": "United States",
            "loc": "Austin, TX",
            "cat": "Licencia de obra",
            "cat_en": "Building permit",
            "org": "City of Austin",
            "src": "Austin Open Data",
            "d": "2026-12-19",
            "a": "",
        },
    ],
}


class TestAlertadataUnit(unittest.TestCase):
    def test_parse_amount(self) -> None:
        self.assertEqual(alertadata.parse_amount("4,284 BRL"), (4284.0, "BRL"))
        self.assertEqual(alertadata.parse_amount("125,000 EUR"), (125000.0, "EUR"))
        self.assertEqual(alertadata.parse_amount("1.250,50 EUR"), (1250.5, "EUR"))
        self.assertEqual(alertadata.parse_amount(""), (None, None))
        self.assertEqual(alertadata.parse_amount(None), (None, None))

    @patch.object(client, "_get", return_value=MOCK_CIFRAS)
    def test_summary(self, _mock_get) -> None:
        res = alertadata.summary()
        self.assertEqual(res["date"], "2026-12-20")
        self.assertEqual(res["total_records"], 325030 + 890858 + 364220)
        self.assertNotIn("retiradas", res["categories"]["companies"])

    @patch.object(client, "_get", return_value=MOCK_MUESTRA)
    def test_fetch_records_filters(self, _mock_get) -> None:
        all_rows = alertadata.fetch_records()
        self.assertEqual(len(all_rows), 3)
        # Empty amount must be omitted from the third record
        self.assertNotIn("amount", all_rows[2])

        spain = alertadata.fetch_records(country="España")
        self.assertEqual(len(spain), 1)
        self.assertEqual(spain[0]["country_code"], "ES")

        permits = alertadata.fetch_records(kind="permit")
        self.assertEqual(len(permits), 1)
        self.assertEqual(permits[0]["country"], "United States")

        services = alertadata.fetch_records(sector="Services")
        self.assertEqual(len(services), 1)

        high_budget = alertadata.fetch_records(min_amount=10000, currency="EUR")
        self.assertEqual(len(high_budget), 1)
        self.assertEqual(high_budget[0]["country"], "Spain")

    @patch.object(client, "_get", return_value=MOCK_MUESTRA)
    def test_search_countries_sectors(self, _mock_get) -> None:
        hits = alertadata.search("mantenimiento")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["organisation"], "Ayuntamiento de Madrid")

        by_country = alertadata.countries()
        self.assertEqual(by_country, {"Brazil": 1, "Spain": 1, "United States": 1})

        by_sector = alertadata.sectors()
        self.assertEqual(
            by_sector,
            {"Building permit": 1, "Public tender": 1, "Services": 1},
        )

    @patch.object(client, "_get", return_value=MOCK_MUESTRA)
    def test_to_csv_and_export_csv(self, _mock_get) -> None:
        rows = alertadata.sample(country="US", limit=5)
        csv_text = alertadata.to_csv(rows)
        self.assertIn("title,kind,country_code", csv_text)
        # amount is empty for US permit, so column should not be emitted
        self.assertNotIn("amount", csv_text.splitlines()[0])

        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = os.path.join(tmpdir, "sample.csv")
            written = alertadata.export_csv(rows, out_path)
            self.assertEqual(written, 1)
            with open(out_path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), csv_text)

    def test_record_dataclass(self) -> None:
        rec = alertadata.Record.from_dict({"title": "Demo", "country": "Spain", "amount": ""})
        self.assertEqual(rec.to_dict(), {"title": "Demo", "country": "Spain"})


class TestAlertadataLive(unittest.TestCase):
    def test_live_endpoints(self) -> None:
        info = alertadata.summary()
        self.assertGreater(info["total_records"], 0)
        self.assertIn("tenders", info["categories"])

        rows = alertadata.fetch_records(limit=25)
        self.assertGreater(len(rows), 0)
        self.assertIn("title", rows[0])
        self.assertIn("country", rows[0])

        c_counts = alertadata.countries(rows)
        s_counts = alertadata.sectors(rows)
        self.assertGreater(len(c_counts), 0)
        self.assertGreater(len(s_counts), 0)

        csv_out = alertadata.to_csv(rows[:5])
        self.assertGreater(len(csv_out.splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
