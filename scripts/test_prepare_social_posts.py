#!/usr/bin/env python3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import prepare_social_posts as social


class SocialPostTests(unittest.TestCase):
    def test_short_text_stays_within_limit(self):
        title = "A" * 400
        post = social.short_text(title, "https://mishmash.no/news/example/", 300)
        self.assertLessEqual(len(post), 300)
        self.assertIn("https://mishmash.no/news/example/", post)

    def test_public_url_uses_collection_permalink(self):
        root = social.SITE_ROOT
        path = root / "_news" / "2026-11-19-example.md"
        url = social.public_url({"title": "Example"}, path)
        self.assertEqual(url, "https://mishmash.no/news/example/")

    def test_folder_event_url(self):
        root = social.SITE_ROOT
        path = root / "_events" / "kristiania2027" / "index.md"
        url = social.public_url({"title": "Example"}, path)
        self.assertEqual(url, "https://mishmash.no/events/kristiania2027/")

    def test_placeholder_event_is_skipped(self):
        original = social.SITE_ROOT
        with tempfile.TemporaryDirectory() as temp:
            social.SITE_ROOT = Path(temp) / "site"
            folder = social.SITE_ROOT / "_events"
            folder.mkdir(parents=True)
            (folder / "2026-12-01-placeholder.md").write_text(
                "---\ntitle: Placeholder gathering\ndate: 2026-12-01\ndescription: Placeholder for a future speaker.\n---\n",
                encoding="utf-8",
            )
            self.assertEqual(social.records("_events"), [])
        social.SITE_ROOT = original

    def test_since_filter(self):
        original = social.SITE_ROOT
        with tempfile.TemporaryDirectory() as temp:
            social.SITE_ROOT = Path(temp) / "site"
            folder = social.SITE_ROOT / "_news"
            folder.mkdir(parents=True)
            (folder / "2026-11-20-old.md").write_text("---\ntitle: Old\ndate: 2026-11-20\n---\n", encoding="utf-8")
            (folder / "2026-11-29-new.md").write_text("---\ntitle: New\ndate: 2026-11-29\n---\n", encoding="utf-8")
            found = social.records("_news", "2026-11-29")
            self.assertEqual([row["title"] for row in found], ["New"])
        social.SITE_ROOT = original

    def test_explicit_event_slug(self):
        root = social.SITE_ROOT
        path = root / "_events" / "2027-06-03-meshup54.md"
        url = social.public_url({"slug": "meshup-54"}, path)
        self.assertEqual(url, "https://mishmash.no/events/meshup-54/")


if __name__ == "__main__":
    unittest.main()
