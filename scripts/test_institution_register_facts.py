#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import sync_institution_registers as registers


class InstitutionRegisterFactsTests(unittest.TestCase):
    def test_extracts_foundation_industry_employees_and_legal_form(self):
        entity = {
            "stiftelsesdato": "1991-08-01",
            "naeringskode1": {"beskrivelse": "Forskning og eksperimentell utvikling innen teknologi"},
            "antallAnsatte": 42,
            "organisasjonsform": {"beskrivelse": "Stiftelse"},
        }
        self.assertEqual(registers.register_facts(entity), {
            "founded": "1991",
            "industry": "Forskning og eksperimentell utvikling innen teknologi",
            "employees": 42,
            "legal_form": "Stiftelse",
        })

    def test_ignores_missing_values(self):
        self.assertEqual(registers.register_facts({}), {})


if __name__ == "__main__":
    unittest.main()
