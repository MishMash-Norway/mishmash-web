#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from report_wikidata_diff import norm_url, wikidata_writeback_status


class WikidataReportSafetyTests(unittest.TestCase):
    def test_writeback_opt_in_is_explicit(self):
        self.assertEqual(wikidata_writeback_status({"wikidata_writeback": True}), "opt-in")

    def test_writeback_opt_out_is_honoured(self):
        self.assertEqual(wikidata_writeback_status({"wikidata_writeback": False}), "opt-out")

    def test_missing_writeback_permission_is_unknown(self):
        self.assertEqual(wikidata_writeback_status({}), "unknown")

    def test_url_normalisation_preserves_identity(self):
        self.assertEqual(norm_url("https://www.uio.no/english/"), "uio.no")


if __name__ == "__main__":
    unittest.main()
