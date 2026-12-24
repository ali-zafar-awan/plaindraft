"""Measure how check_text.py rates folders of text files.

    python3 tests/measure.py path/to/human path/to/ai

The figures in the README come from https://github.com/vivek3141/ghostbuster-data
Files were shuffled with seed 1. The first half was used while writing the rules,
and only the second half is reported. Pass --all to use every file.
"""

import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "plaindraft" / "scripts"))
from check_text import check  # noqa: E402

RATINGS = ("many signs", "some signs", "few signs")


def main():
    folders = [a for a in sys.argv[1:] if a != "--all"]
    if not folders:
        sys.exit(__doc__)
    for folder in folders:
        files = sorted(str(f) for f in Path(folder).rglob("*.txt") if "logprobs" not in str(f))
        random.Random(1).shuffle(files)
        if "--all" not in sys.argv:
            files = files[len(files) // 2:]
        count = Counter(check(Path(f).read_text(encoding="utf-8", errors="replace"))["style_rating"] for f in files)
        rated = sum(count[r] for r in RATINGS)
        print(f"{folder}: {rated} rated, {len(files) - rated} too short; "
              + ", ".join(f"{r} {count[r]}" for r in RATINGS))


if __name__ == "__main__":
    main()
