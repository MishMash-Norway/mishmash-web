#!/usr/bin/env python3
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_open_data as b


def make_site(root: Path):
    (root / "_directory" / "people" / "kari").mkdir(parents=True)
    (root / "_directory" / "people" / "kari" / "index.md").write_text("""---
type: person
slug: kari
name: Kari Nordmann
position: Researcher
institution: university-of-oslo
institutions: [university-of-oslo, nord-university]
wps: [WP1]
roles: [Member]
urls:
  orcid: https://orcid.org/0000-0001-0000-0000
  linkedin: ''
image: /assets/images/portraits/Kari.jpg
---
Bio with a private phone number 12345678.
""", encoding="utf-8")
    (root / "_directory" / "people" / "hidden").mkdir(parents=True)
    (root / "_directory" / "people" / "hidden" / "index.md").write_text("---\ntype: person\nslug: hidden\nname: Hidden\npublished: false\n---\n", encoding="utf-8")
    (root / "_events").mkdir()
    (root / "_events" / "2026-10-01-x.md").write_text("---\ntitle: X\ndate: 2026-10-01 12:00:00 +02:00\nend_date: 2026-10-01 13:00:00 +02:00\nlocation: Zoom\ncategories: [MeshUp]\nslug: x\n---\n", encoding="utf-8")


class RowTests(unittest.TestCase):
    def test_result_rows_keep_source_language(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            data_dir = root / "_data"
            data_dir.mkdir()
            (data_dir / "mishmash_results.yml").write_text(
                yaml.safe_dump({"results": [
                    {"title": "Nynorsk title", "lang": "nn"},
                    {"title": "Title without source language"},
                ]}),
                encoding="utf-8",
            )
            self.assertEqual([row["lang"] for row in b.result_rows(root)], ["nn", "und"])

    def test_people_professional_fields_only(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); make_site(root)
            rows = b.people_rows(root)
            self.assertEqual([r["slug"] for r in rows], ["kari"])
            r = rows[0]
            self.assertEqual(r["institutions"], ["university-of-oslo", "nord-university"])
            self.assertEqual(r["identifiers"], {"orcid": "https://orcid.org/0000-0001-0000-0000"})
            self.assertNotIn("image", r)
            self.assertNotIn("bio", r)
            self.assertNotIn("12345678", json.dumps(r))

    def test_events(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); make_site(root)
            rows = b.event_rows(root)
            self.assertEqual(rows[0]["url"], "https://mishmash.no/events/x/")
            self.assertTrue(rows[0]["start"].startswith("2026-10-01"))
            self.assertEqual(rows[0]["lang"], "en")

            (root / "_events" / "2026-10-02-nynorsk.md").write_text(
                "---\ntitle: Nynorsk event\nlang: nn\ndate: 2026-10-02 12:00:00 +02:00\n"
                "end_date: 2026-10-02 13:00:00 +02:00\nlocation: Zoom\ncategories: [Workshop]\n"
                "slug: nynorsk\n---\n",
                encoding="utf-8",
            )
            rows = {row["slug"]: row for row in b.event_rows(root)}
            self.assertEqual(rows["nynorsk"]["lang"], "nn")

    def test_course_rows_include_institution_facts(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); make_site(root)
            (root / "_data").mkdir(exist_ok=True)
            (root / "_data" / "courses.yml").write_text("""- code: IN3050
  title: Introduction to Artificial Intelligence
  institution: university-of-oslo
  level: bachelor
  credits: 10
  language: English
  semesters: [autumn, spring]
  work_packages: [WP1]
  tags: [artificial intelligence]
""", encoding="utf-8")
            rows = b.course_rows(root)
            self.assertEqual(rows[0]["code"], "IN3050")
            self.assertEqual(rows[0]["institution"], "university-of-oslo")
            self.assertEqual(rows[0]["institution_url"], "https://mishmash.no/institutions/university-of-oslo/")
            self.assertEqual(rows[0]["semesters"], ["autumn", "spring"])
            self.assertEqual(rows[0]["url"], "")

    def test_cpd_course_row_carries_its_page_and_course_url(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); make_site(root)
            (root / "_data").mkdir(exist_ok=True)
            (root / "_data" / "courses.yml").write_text("""- slug: creative-interplay
  title: Creative Interplay
  title_nb: Skapende samspill
  institution: university-of-oslo
  level: cpd
  credits: 7.5
  semesters: [spring]
  delivery: online
  url: https://example.org/course
""", encoding="utf-8")
            row = b.course_rows(root)[0]
            self.assertEqual(row["level"], "cpd")
            self.assertEqual(row["title_nb"], "Skapende samspill")
            self.assertEqual(row["url"], "https://mishmash.no/education/courses/creative-interplay/")
            self.assertEqual(row["course_url"], "https://example.org/course")
            self.assertEqual((row["code"], row["language"], row["year"]), ("", "", None))
            self.assertEqual(row["work_packages"], [])

    def test_flatten_for_csv(self):
        flat = b.flatten({"slug": "a", "institutions": ["x", "y"], "identifiers": {"orcid": "o"}})
        self.assertEqual(flat, {"slug": "a", "institutions": "x; y", "identifiers_orcid": "o"})

    def test_write_json_and_csv(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); make_site(root)
            b.OUT = root / "data"
            b.write("people", b.people_rows(root))
            data = json.loads((root / "data" / "people.json").read_text(encoding="utf-8"))
            self.assertEqual(data["count"], 1)
            self.assertIn("licence", data)
            with (root / "data" / "people.csv").open(encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(rows[0]["name"], "Kari Nordmann")


if __name__ == "__main__":
    unittest.main()
