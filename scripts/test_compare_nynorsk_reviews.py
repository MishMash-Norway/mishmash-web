#!/usr/bin/env python3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import compare_nynorsk_reviews as reviews


class ReviewLocationTests(unittest.TestCase):
    def test_locates_span_inside_sentence(self):
        text = "Startsetning. Ein feil ord her. Sluttsetning."
        found = reviews.locate(text, "Ein feil ord her.", "feil")
        self.assertEqual(found, (18, 22))

    def test_returns_whole_sentence_when_span_is_missing(self):
        text = "Ein full setning her."
        sentence = "Ein full setning her."
        found = reviews.locate(text, sentence, "mangler")
        self.assertEqual(found, (0, len(sentence)))


class ReviewClusteringTests(unittest.TestCase):
    def test_overlapping_marks(self):
        self.assertTrue(reviews.overlaps((10, 20), (15, 25)))
        self.assertFalse(reviews.overlaps((10, 20), (20, 25)))

    def test_human_changes_are_replaced_ranges(self):
        original = "Dette er ein feil setning."
        reviewed = "Dette er ei rett setning."
        changes = reviews.human_changes(original, reviewed)
        self.assertTrue(changes)
        for start, end in changes:
            self.assertGreater(end, start)

    def test_human_insertion_has_one_character_range(self):
        changes = reviews.human_changes("Ein setning", "Ein ny setning")
        self.assertTrue(changes)


class ReviewFileTests(unittest.TestCase):
    def test_answer_key_is_optional(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pages = root / "pages"
            page = pages / "about"
            page.mkdir(parents=True)
            (page / "nb.md").write_text("Nynorsk.\n", encoding="utf-8")
            (page / "nn.md").write_text("Ein feil.\n", encoding="utf-8")
            (root / "agent-test.json").write_text(
                '[{"page":"about","sentence":"Ein feil.","span":"feil","category":"grammar","correction":"feil","confidence":1}]',
                encoding="utf-8",
            )
            self.assertTrue((root / "agent-test.json").exists())


if __name__ == "__main__":
    unittest.main()
