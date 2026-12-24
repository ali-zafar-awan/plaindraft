"""Run with: python3 -m unittest discover -s tests"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "plaindraft" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_text import check  # noqa: E402
from compare_facts import compare  # noqa: E402

PLAIN = ("The bus was late again, so I walked to the lab. We repeated the experiment four times in order "
         "to reduce error. The third run was thrown out because someone had moved the thermometer. ")
PUFFED = ("The festival stands as a testament to the city's vibrant culture, highlighting its enduring spirit. "
          "Experts argue that it is not just an event, but a pivotal moment. It serves as a hub for artists, "
          "fostering intricate ties. Despite these challenges, it plays a crucial role in the region. ")


def patterns(text):
    return {f["pattern"] for f in check(text)["findings"]}


class CheckText(unittest.TestCase):
    def test_plain_text_is_clean(self):
        result = check(PLAIN * 5)
        self.assertEqual(result["style_rating"], "few signs")
        self.assertEqual(result["findings"], [])

    def test_puffed_text_has_many_signs(self):
        result = check(PUFFED * 4)
        self.assertEqual(result["style_rating"], "many signs")
        self.assertIn("stock word cluster", patterns(PUFFED * 4))

    def test_short_text_is_not_rated(self):
        self.assertEqual(check(PUFFED)["style_rating"], "too short to rate")

    def test_single_stock_word_is_ignored(self):
        self.assertEqual(patterns("Sleep is crucial. " + PLAIN), set())

    def test_leftovers_are_strong(self):
        for text in ("As an AI language model, I cannot.", "Dear [Your Name],", "See contentReference[oaicite:2] here.",
                     "https://example.com/a?utm_source=chatgpt.com", "Date: 2025-XX-XX", "Certainly! Here is your essay.",
                     "It opened in 1990. citeturn0search0", "It grew [cite: 2, 6].", "[span_1](start_span)It grew.",
                     "It grew.\u301085\u2020L261-269\u3011", "It grew. [web:1]", "grok_card", ':::writing{variant="document"'):
            with self.subTest(text=text):
                self.assertEqual([f["strength"] for f in check(text)["findings"]], ["strong"])

    def test_everyday_habits_never_change_the_rating(self):
        habits = ("I hope this helps! As you know, it could potentially rain. Here's the thing: I'm not saying we stop. "
                  "Let that sink in. At its core, it is associated with luck. ")
        result = check(habits * 10)
        self.assertEqual({f["strength"] for f in result["findings"]}, {"habit"})
        self.assertEqual(result["style_rating"], "few signs")
        self.assertEqual(result["chat_leftovers"], 0)

    def test_contrast_across_two_sentences(self):
        self.assertIn("contrast formula", patterns("It's not just a faster tool. It's a new way to work."))

    def test_ordinary_text_is_not_a_leftover(self):
        for text in ("Of course I went.", "See [the appendix] for details.", "- [x] done", "He certainly left.",
                     "I took a turn at the search desk.", "See [1, 2].", "I searched the web: 1 result."):
            with self.subTest(text=text):
                self.assertEqual(check(text)["findings"], [])

    def test_quotes_and_code_are_skipped(self):
        for text in ('She said "it is a testament to them" and left.', "> It is a testament to them.",
                     "```\nis a testament to\n```", "Use `is a testament to` here."):
            with self.subTest(text=text):
                self.assertEqual(check(text)["findings"], [])

    def test_line_numbers(self):
        text = "First line.\n\nThird line.\nThis is a testament to skill."
        self.assertEqual(check(text)["findings"][0]["line"], 4)
        self.assertEqual(check("One.\n\n\nIn conclusion, stop.")["findings"][0]["line"], 4)

    def test_empty_text(self):
        self.assertEqual(check("")["style_rating"], "too short to rate")


class CompareFacts(unittest.TestCase):
    def same(self, before, after):
        self.assertEqual(compare(before, after), {"missing": {}, "added": {}, "check": []})

    def test_same_numbers_in_other_forms(self):
        self.same("It drew four people and 1,200 fans.", "It drew 4 people and 1200 fans.")
        self.same("It cost 2 million, or 40 percent.", "It cost 2,000,000, or 40%.")
        self.same("There were twenty-five of them.", "There were 25 of them.")
        self.same("There were one hundred and five of them.", "There were 105 of them.")

    def test_changed_number(self):
        result = compare("It drew 40 exhibitors.", "It drew 45 exhibitors.")
        self.assertEqual(result["missing"]["numbers"], ["40"])
        self.assertEqual(result["added"]["numbers"], ["45"])

    def test_percent_is_not_a_plain_number(self):
        self.assertIn("numbers", compare("It rose 40%.", "It rose 40.")["missing"])

    def test_invented_name(self):
        result = compare("The library runs workshops.", "The library runs workshops with Oxfam.")
        self.assertEqual(result["added"]["names"], ["Oxfam"])

    def test_name_moved_to_sentence_start(self):
        self.same("The prize went to Aisha.", "Aisha won the prize.")
        self.same("We visited Lahore's museum.", "Lahore was where we went to a museum.")

    def test_lost_name(self):
        self.assertEqual(compare("We met Aisha in Lahore.", "We met in Lahore.")["missing"]["names"], ["Aisha"])

    def test_quotation_changed(self):
        self.assertIn("quotations", compare('He said "we failed badly".', 'He said "we failed".')["missing"])

    def test_curly_and_straight_quotes_match(self):
        self.same("He said \u201cwe\u2019re done\u201d.", "He said \"we're done\".")

    def test_link_lost(self):
        self.assertEqual(compare("See https://example.com/a.", "See the page.")["missing"]["links"],
                         ["https://example.com/a"])

    def test_lost_doubt_and_denial(self):
        self.assertIn("-may", compare("It may fail.", "It fails.")["check"][0])
        self.assertIn("-not", compare("It didn't work.", "It worked.")["check"][0])


class Repository(unittest.TestCase):
    """Keep the pattern list complete and the version numbers equal."""

    ROOT = SCRIPTS.parent.parent.parent

    def test_every_guide_section_is_covered(self):
        rows = re.findall(r"^\| (.+?) \| \[.+?\]\((skills/[^)#]+)(?:#([^)]+))?\) \|$",
                          (self.ROOT / "COVERAGE.md").read_text(encoding="utf-8"), flags=re.M)
        self.assertGreater(len(rows), 100)
        for section, path, anchor in rows:
            with self.subTest(section=section):
                text = (self.ROOT / path).read_text(encoding="utf-8")
                anchors = {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-")
                           for h in re.findall(r"^#+ (.+)$", text, flags=re.M)}
                self.assertIn(anchor, anchors)

    def test_versions_match(self):
        files = ["plugin.json", ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json", "gemini-extension.json"]
        versions = {json.loads((self.ROOT / f).read_text(encoding="utf-8"))["version"] for f in files}
        self.assertEqual(len(versions), 1, f"different versions: {versions}")


class CommandLine(unittest.TestCase):
    def run_script(self, name, *args, **kwargs):
        return subprocess.run([sys.executable, str(SCRIPTS / name), *args], capture_output=True, text=True,
                              encoding="utf-8", **kwargs)

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder, "a.txt"), Path(folder, "b.txt")
            a.write_text("It drew 40 people. As an AI language model, I can help.", encoding="utf-8")
            b.write_text("It drew 41 people.", encoding="utf-8")
            self.assertEqual(self.run_script("check_text.py", str(a)).returncode, 0)
            self.assertEqual(self.run_script("check_text.py", str(a), "--strict").returncode, 1)
            self.assertEqual(self.run_script("check_text.py", str(b), "--strict").returncode, 0)
            self.assertEqual(self.run_script("compare_facts.py", str(a), str(b)).returncode, 1)
            self.assertEqual(self.run_script("compare_facts.py", str(a), str(a)).returncode, 0)
            self.assertEqual(self.run_script("compare_facts.py", str(a), "missing.txt").returncode, 2)

    def test_reads_standard_input(self):
        done = self.run_script("check_text.py", "-", input="It is a testament to skill.")
        self.assertIn("inflated importance", done.stdout)


if __name__ == "__main__":
    unittest.main()
