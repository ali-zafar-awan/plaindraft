"""Build claude-directory/ from the main skill.

Anthropic's plugin directory accepts scripts only from Verified organizations, so the
edition submitted there leaves them out. Run this after changing the skill, the license
or the version:

    python3 tools/build_claude_directory.py

README.md, PRIVACY.md and the icon in claude-directory/ are kept by hand.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = Path("skills/plaindraft")

# (text in the main SKILL.md, text in the directory edition)
CHANGES = [
    ("4. Compare the facts. When you can run code, save both versions and run "
     "`python3 scripts/compare_facts.py before.txt after.txt` from this skill's folder. "
     "Otherwise go through your list by hand.\n",
     "4. Compare the facts. Go through your list from step 1 one item at a time and find each in the new text: "
     "numbers, dates, names, quotations, links, and how certain each claim is. Restore anything that went missing, "
     "or list it as cut. Then read the new text for anything that wasn't in the original, and remove it.\n"),
    ("`python3 scripts/check_text.py text.md` lists patterns with line numbers. Treat it as a reading aid. "
     "It misses a lot of AI text, so a clean result proves nothing either.\n\n", ""),
    ("- The word lists and scripts cover English. For other languages, use the general ideas and skip the scripts.\n",
     "- The word lists cover English. For other languages, use the general ideas.\n"),
]

# The directory does not allow a skill to take instructions from a web page.
WIKIPEDIA_OLD = 'Before helping with an edit there, read the current policy: https://en.wikipedia.org/wiki/Wikipedia:Writing_articles_with_large_language_models. The guide also asks people not to simply scrub these signs from AI text. The real problems are unsupported claims and false references, and those need fixing or reporting.'
WIKIPEDIA_NEW = 'Before helping with an edit there, ask the user to check the current policy: https://en.wikipedia.org/wiki/Wikipedia:Writing_articles_with_large_language_models. The guide also asks people not to simply scrub these signs from AI text. The real problems are unsupported claims and false references, and those need fixing or reporting.'


def build():
    """Return {relative path: text} for every generated file."""
    skill = (ROOT / SKILL / "SKILL.md").read_text(encoding="utf-8")
    for old, new in CHANGES:
        if skill.count(old) != 1:
            sys.exit("SKILL.md changed here, so update CHANGES in this file:\n" + old)
        skill = skill.replace(old, new)
    files = {SKILL / "SKILL.md": skill, Path("LICENSE"): (ROOT / "LICENSE").read_text(encoding="utf-8")}
    for page in sorted((ROOT / SKILL / "references").glob("*.md")):
        text = page.read_text(encoding="utf-8")
        if page.name == "wikipedia.md":
            if WIKIPEDIA_OLD not in text:
                sys.exit("wikipedia.md changed, so update WIKIPEDIA_OLD in this file")
            text = text.replace(WIKIPEDIA_OLD, WIKIPEDIA_NEW)
        files[SKILL / "references" / page.name] = text
    manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    manifest["icon"] = "./.claude-plugin/icon.png"
    manifest["documentationUrl"] = manifest["repository"] + "#readme"
    manifest["supportUrl"] = manifest["repository"] + "/issues"
    manifest["privacyPolicyUrl"] = manifest["repository"] + "/blob/main/claude-directory/PRIVACY.md"
    files[Path(".claude-plugin/plugin.json")] = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    return files


if __name__ == "__main__":
    for path, text in build().items():
        target = ROOT / "claude-directory" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    print("claude-directory/ is up to date")
