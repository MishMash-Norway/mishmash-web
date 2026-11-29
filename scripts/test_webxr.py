#!/usr/bin/env python3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class WebXRPrototypeTests(unittest.TestCase):
    def test_page_has_flat_fallback_and_headset_control(self):
        text = (ROOT / "site/lab/webxr/index.html").read_text(encoding="utf-8")
        self.assertIn('id="webxr-canvas"', text)
        self.assertIn('id="webxr-enter"', text)
        self.assertIn('class="webxr-list"', text)

    def test_script_uses_self_hosted_three_and_directory_data(self):
        text = (ROOT / "site/assets/js/webxr.js").read_text(encoding="utf-8")
        self.assertIn('/assets/js/lib/three/three.module.min.js', text)
        self.assertIn('WEBXR_PEOPLE', text)
        self.assertIn('WEBXR_PROJECTS', text)

    def test_three_modules_are_vendored(self):
        self.assertTrue((ROOT / "site/assets/js/lib/three/three.module.min.js").exists())
        self.assertTrue((ROOT / "site/assets/js/lib/three/three.core.min.js").exists())


if __name__ == "__main__":
    unittest.main()
