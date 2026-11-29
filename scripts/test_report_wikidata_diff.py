#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from report_wikidata_diff import (
    norm_url,
    unresolved_people_by_role,
    wikidata_writeback_status,
)


class WikidataReportSafetyTests(unittest.TestCase):
    def test_writeback_opt_in_is_explicit(self):
        self.assertEqual(wikidata_writeback_status({"wikidata_writeback": True}), "opt-in")

    def test_writeback_opt_out_is_honoured(self):
        self.assertEqual(wikidata_writeback_status({"wikidata_writeback": False}), "opt-out")

    def test_missing_writeback_permission_is_unknown(self):
        self.assertEqual(wikidata_writeback_status({}), "unknown")

    def test_url_normalisation_preserves_identity(self):
        self.assertEqual(norm_url("https://www.uio.no/english/"), "uio.no")

    def test_unresolved_people_are_grouped_by_role(self):
        people = [
            ("alpha", Path("alpha"), {"name": "Alpha Person", "roles": ["Professor"]}, ""),
            ("beta", Path("beta"), {"name": "Beta Person", "roles": ["Professor", "Artist"]}, ""),
            ("gamma", Path("gamma"), {"name": "Gamma Person", "roles": []}, ""),
            ("resolved", Path("resolved"), {"name": "Resolved Person", "roles": ["Professor"]}, ""),
        ]
        pq = {"alpha": None, "beta": None, "gamma": None, "resolved": "Q1"}
        self.assertEqual(
            unresolved_people_by_role(people, pq),
            {
                "Artist": ["Beta Person"],
                "No role listed": ["Gamma Person"],
                "Professor": ["Alpha Person", "Beta Person"],
            },
        )


if __name__ == "__main__":
    unittest.main()
