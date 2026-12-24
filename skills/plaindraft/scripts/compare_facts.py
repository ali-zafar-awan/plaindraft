#!/usr/bin/env python3
"""Compare a text before and after editing, and list facts that changed.

Usage:
    python3 compare_facts.py before.txt after.txt
    python3 compare_facts.py before.txt after.txt --json

It compares numbers, names, quotations, links, and words that carry certainty
or denial (may, perhaps, not, never). It cannot judge meaning, so read both
texts too.

Exit codes: 0 nothing to check, 1 something changed, 2 could not run.
"""

import argparse
import json
import re
import sys
from collections import Counter

UNITS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split(), start=2)}
SCALES = {"hundred": 100, "thousand": 1000, "million": 10**6, "billion": 10**9, "trillion": 10**12}

HEDGES = ("may might could perhaps possibly probably likely unlikely appears appear seems seem "
          "suggests suggest approximately about around roughly almost nearly often sometimes "
          "usually generally some most").split()
DENIALS = "not no never none neither nor without cannot nobody nothing".split()

# Capitalised words that are not names when they stand alone.
NOT_NAMES = set("I I'm I've I'll I'd OK".split())

URL = re.compile(r"https?://[^\s<>\"')\]]+")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
QUOTE = re.compile(r"\"([^\"\n]{2,300})\"|\u201c([^\u201d\n]{2,300})\u201d")


def tidy(text):
    return text.replace("\u2019", "'").replace("\u2018", "'").replace("\r\n", "\n")


def number(value):
    return f"{value:.10f}".rstrip("0").rstrip(".")


def numbers(text):
    found = Counter()
    # Times and scores keep their form: 10:30 is one fact.
    for match in re.finditer(r"\b\d{1,2}:\d{2}\b", text):
        found[match.group(0)] += 1
    text = re.sub(r"\b\d{1,2}:\d{2}\b", " ", text)

    pattern = re.compile(
        r"(?<![\w.])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?:st|nd|rd|th)?"
        r"(?:[\s-]*(hundred|thousand|million|billion|trillion))?\b(\s*%|\s+per\s?cent\b)?", re.I)
    for match in pattern.finditer(text):
        value = float(match.group(1).replace(",", ""))
        value *= SCALES.get((match.group(2) or "").lower(), 1)
        found[number(value) + ("%" if match.group(3) else "")] += 1
    text = pattern.sub(" # ", text)

    word = "|".join([*UNITS, *TENS, *SCALES])
    for match in re.finditer(rf"\b(?:{word})(?:(?:[\s-]+|\s+and\s+)(?:{word}))*\b(\s+per\s?cent\b)?", text, re.I):
        parts = [p for p in re.split(r"[\s-]+", match.group(0).lower()) if p in UNITS or p in TENS or p in SCALES]
        if parts == ["one"]:  # usually a pronoun: "one of them"
            continue
        total = current = 0
        for part in parts:
            if part == "hundred":
                current = max(current, 1) * 100
            elif part in SCALES:
                total += max(current, 1) * SCALES[part]
                current = 0
            else:
                current += UNITS.get(part, TENS.get(part, 0))
        found[number(float(total + current)) + ("%" if match.group(1) else "")] += 1
    return found


def name_words(text):
    """Return words capitalised mid-sentence, where a capital usually means a name."""
    text = QUOTE.sub(lambda m: " " + (m.group(1) or m.group(2)) + " ", text)
    text = re.sub(r"^\s*(?:#+|[-*+>]|\d+\.)\s+", "", text, flags=re.M)
    names = set()
    for sentence in re.split(r"(?<=[.!?:])\s+|\n+", text):
        words = re.findall(r"[^\W\d_][\w'&-]*", sentence)
        for i, word in enumerate(words):
            word = re.sub(r"'s$|'$", "", word)
            if not word[:1].isupper() or word in NOT_NAMES or len(word) < 2:
                continue
            if i > 0 or sum(c.isupper() for c in word) > 1:
                names.add(word)
    return names


def compare(before, after):
    before, after = tidy(before), tidy(after)
    result = {"missing": {}, "added": {}, "check": []}

    def record(kind, old, new):
        missing, added = sorted(old - new), sorted(new - old)
        if missing:
            result["missing"][kind] = missing
        if added:
            result["added"][kind] = added

    def links(text):
        return {u.rstrip(".,;:") for u in URL.findall(text)} | set(EMAIL.findall(text))

    record("links", links(before), links(after))
    before, after = (EMAIL.sub(" ", URL.sub(" ", t)) for t in (before, after))
    record("numbers", set(numbers(before)), set(numbers(after)))

    def quotes(text):
        return {" ".join((a or b).split()).strip(" .,;") for a, b in QUOTE.findall(text)}

    record("quotations", quotes(before), quotes(after))

    old_all = {w.lower() for w in re.findall(r"[^\W\d_][\w'&-]*", re.sub(r"'s\b", "", before))}
    new_all = {w.lower() for w in re.findall(r"[^\W\d_][\w'&-]*", re.sub(r"'s\b", "", after))}
    missing = sorted(w for w in name_words(before) if w.lower() not in new_all)
    added = sorted(w for w in name_words(after) if w.lower() not in old_all)
    if missing:
        result["missing"]["names"] = missing
    if added:
        result["added"]["names"] = added

    def count(words, text):
        tokens = Counter(re.findall(r"[a-z]+", re.sub(r"n't\b", " not", text.lower())))
        return Counter({w: tokens[w] for w in words if tokens[w]})

    for label, words in (("certainty", HEDGES), ("denial", DENIALS)):
        old, new = count(words, before), count(words, after)
        lost, gained = old - new, new - old
        if lost or gained:
            changes = [f"-{w}" for w in lost.elements()] + [f"+{w}" for w in gained.elements()]
            result["check"].append(f"{label} words changed: {', '.join(changes)}")
    return result


def main():
    parser = argparse.ArgumentParser(description="List facts that changed between two versions of a text.")
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args()
    texts = []
    for path in (args.before, args.after):
        try:
            with open(path, encoding="utf-8-sig") as handle:
                texts.append(handle.read())
        except (OSError, UnicodeDecodeError) as error:
            print(f"Could not read {path}: {error}", file=sys.stderr)
            return 2

    result = compare(*texts)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for side, note in (("added", "not in the original, so remove it or confirm it"),
                           ("missing", "restore it, or tell the user it was cut")):
            for kind, items in result[side].items():
                print(f"{side.upper()} {kind}: {', '.join(items)}\n    {note}")
        for item in result["check"]:
            print(f"CHECK {item}\n    make sure the claim is no stronger or weaker than before")
        if not any(result.values()):
            print("No changed numbers, names, quotations or links found. Read both texts for meaning.")
    return 1 if any(result.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
