import os
import tempfile
import unittest
from unittest import mock

import generate_short
import video_renderer


class CtaText(unittest.TestCase):
    def test_unset_uses_default(self):
        with mock.patch.dict(os.environ, {"CTA_TEXT": ""}):
            self.assertEqual(video_renderer.resolve_cta_text("follow for daily drops"), "follow for daily drops")

    def test_custom_text_replaces_default(self):
        with mock.patch.dict(os.environ, {"CTA_TEXT": "new single out Friday"}):
            self.assertEqual(video_renderer.resolve_cta_text("follow for daily drops"), "new single out Friday")

    def test_off_hides_cta(self):
        for v in ("off", "none", "OFF"):
            with mock.patch.dict(os.environ, {"CTA_TEXT": v}):
                self.assertIsNone(video_renderer.resolve_cta_text("x"))


class CustomOverlayLines(unittest.TestCase):
    def _file(self, text):
        f = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False)
        f.write(text)
        f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_parses_lines_splits_and_skips_comments(self):
        path = self._file("# comment\n\nnew single out Friday\nheadphones on / for this one\n")
        self.assertEqual(
            generate_short.load_custom_overlay_lines(path),
            [["new single out Friday"], ["headphones on", "for this one"]],
        )

    def test_missing_file_returns_empty(self):
        self.assertEqual(generate_short.load_custom_overlay_lines("/nonexistent/overlay.txt"), [])

    def test_custom_lines_used_and_rotate_per_short(self):
        path = self._file("line one\nline two\n")
        env = {"OVERLAY_LINES_FILE": path, "OVERLAY_MODE_ROTATION": "vibe"}
        with mock.patch.dict(os.environ, env):
            a = generate_short.generate_overlay_text(short_num=1)
            b = generate_short.generate_overlay_text(short_num=2)
        self.assertIn(a, [["line one"], ["line two"]])
        self.assertIn(b, [["line one"], ["line two"]])
        self.assertNotEqual(a, b)

    def test_none_mode_still_means_no_text(self):
        path = self._file("line one\n")
        with mock.patch.dict(os.environ, {"OVERLAY_LINES_FILE": path, "OVERLAY_MODE_ROTATION": "none"}):
            self.assertEqual(generate_short.generate_overlay_text(short_num=1), [])

    def test_no_file_falls_back_to_built_in(self):
        with mock.patch.dict(os.environ, {"OVERLAY_LINES_FILE": "/nonexistent.txt", "OVERLAY_MODE_ROTATION": "vibe"}):
            self.assertTrue(generate_short.generate_overlay_text(short_num=1))


if __name__ == "__main__":
    unittest.main()
