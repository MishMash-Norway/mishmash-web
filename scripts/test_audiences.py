#!/usr/bin/env python3
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


class AudienceTranslationsTests(unittest.TestCase):
    def test_all_reading_levels_have_three_language_fields(self):
        data = yaml.safe_load((ROOT / "site/_data/audiences.yml").read_text(encoding="utf-8"))
        for group in data["groups"]:
            self.assertTrue({"en", "nb", "nn"}.issubset(group["label"]))
            self.assertTrue({"en", "nb", "nn"}.issubset(group["description"]))

    def test_switcher_has_nynorsk_label(self):
        text = (ROOT / "site/_includes/audience-switcher.html").read_text(encoding="utf-8")
        self.assertIn("elsif _lang == 'nn'", text)
        self.assertIn("'Tekstversjon:'", text)


if __name__ == "__main__":
    unittest.main()
