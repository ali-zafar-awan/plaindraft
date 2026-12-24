"""The edition for Anthropic's plugin directory must match the main skill and hold no scripts."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build_claude_directory import build  # noqa: E402

FOLDER = ROOT / "claude-directory"
BY_HAND = {Path("README.md"), Path("PRIVACY.md"), Path(".claude-plugin/icon.png")}


class ClaudeDirectory(unittest.TestCase):
    def test_matches_the_main_skill(self):
        for path, text in build().items():
            with self.subTest(path=str(path)):
                self.assertEqual((FOLDER / path).read_text(encoding="utf-8"), text,
                                 "run: python3 tools/build_claude_directory.py")

    def test_holds_only_expected_files(self):
        found = {p.relative_to(FOLDER) for p in FOLDER.rglob("*") if p.is_file()}
        self.assertEqual(found, set(build()) | BY_HAND)

    def test_mentions_no_scripts_or_commands(self):
        for page in FOLDER.rglob("*.md"):
            with self.subTest(page=page.name):
                self.assertIsNone(re.search(r"python3?\b|\bnpx\b|\bcurl\b|\.py\b|\bscripts?/", page.read_text(encoding="utf-8")))

    def test_icon_is_a_square_png_of_the_right_size(self):
        data = (FOLDER / ".claude-plugin/icon.png").read_bytes()
        width, height = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(width, height)
        self.assertTrue(512 <= width <= 2048 and len(data) < 2_000_000)


if __name__ == "__main__":
    unittest.main()
