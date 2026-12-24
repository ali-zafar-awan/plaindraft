#!/usr/bin/env python3
"""Find common AI writing patterns in a text, with line numbers.

Usage:
    python3 check_text.py draft.md
    python3 check_text.py - < draft.txt
    python3 check_text.py draft.md --json
    python3 check_text.py draft.md --strict

This is an editing aid. It cannot tell who wrote a text. See the README for
how often it is wrong on real human writing.

Exit codes: 0 finished, 1 problems found with --strict, 2 could not run.
"""

import argparse
import json
import re
import sys

MIN_WORDS = 150  # below this, style says too little to rate the text

# Words the Wikipedia guide lists as overused by chatbots. One or two mean
# nothing, so they are reported only when several different ones appear.
STOCK_WORDS = {
    "additionally": r"(?:(?<=[.!?]\s)|(?<=\n)|^)Additionally\b",
    "align with": r"\balign(?:s|ed|ing)?\s+with\b",
    "bolster": r"\bbolster(?:s|ed|ing)?\b",
    "crucial": r"\bcrucial(?:ly)?\b",
    "deep dive": r"\bdeep\s+dives?\b",
    "delve": r"\bdelv(?:e|es|ed|ing)\b",
    "emphasizing": r"\bemphasi[sz]ing\b",
    "enduring": r"\benduring\b",
    "enhance": r"\benhanc(?:e|es|ed|ing|ement|ements)\b",
    "foster": r"\bfoster(?:s|ed|ing)\b",
    "garner": r"\bgarner(?:s|ed|ing)?\b",
    "highlight": r"\bhighlight(?:s|ed|ing)\b",
    "interplay": r"\binterplay\b",
    "intricate": r"\bintrica(?:te|tely|cies|cy)\b",
    "landscape": r"\b(?:digital|political|cultural|evolving|changing|scientific|media|modern|"
                 r"competitive|technological|programming|business|global)\s+landscape\b",
    "meticulous": r"\bmeticulous(?:ly)?\b",
    "pivotal": r"\bpivotal\b",
    "robust": r"\brobust\b",
    "showcase": r"\bshowcas(?:e|es|ed|ing)\b",
    "tapestry": r"\btapestry\b",
    "testament": r"\btestament\s+to\b",
    "underscore": r"\bunderscor(?:e|es|ed|ing)\b",
    "valuable": r"\bvaluable\s+(?:insights?|lessons?|resources?|contributions?)\b",
    "vibrant": r"\bvibrant\b",
}

# (name, regex, what to do). Matched ignoring case.
LEFTOVERS = [
    ("chat phrase",
     r"\bas an AI (?:language )?model\b|"
     r"\bas a large language model\b|\bas of my last (?:knowledge |training )?update\b|"
     r"\bup to my last training update\b|\bwould you like me to (?:rewrite|revise|expand|shorten|draft|format|refine|summari[sz]e|turn this)\b|"
     r"^\s*(?:certainly|of course|absolutely|sure)! (?:here|below|I)\b|"
     r"^\s*ChatGPT said:|\blet me know if you(?:'|\u2019)d like (?:a deeper dive|me to (?:dive|expand|rewrite|revise|adjust))\b",
     "Delete it. It was meant for the person using the chatbot."),
    ("unfilled blank",
     r"\[(?:your|insert|add|company|recipient|client|name of|date of)\b[^\]\n]{0,60}\]|"
     r"\b20\d\d-XX(?:-XX)?\b|\bINSERT_[A-Z_]+\b",
     "Fill it in or remove it."),
    ("chatbot code",
     # ChatGPT
     r"contentReference\[oaicite:\d+\]|:contentReference|\boai_?cit(?:e|ation)\b|"
     r"(?:cite)?turn\d+(?:search|view|news|image|file)\d+|\"attributableIndex\"|[\uE200-\uE206]|"
     # Gemini
     r"\[cite:\s*\d+(?:,\s*\d+)*\]|\[span_\d+\]\((?:start|end)_span\)|"
     # Grok, DeepSeek, Perplexity, unknown
     r"\bgrok_(?:card|render_citation_card_json)\b|\u3010\d+\u2020[^\u3011\n]*\u3011|"
     r"\[(?:attached_file|web):\d+\]|\bppl-ai-file-upload\b|:::writing\{",
     "Delete it and check the citation it stood for."),
    ("chatbot link tag",
     r"utm_source=(?:chatgpt\.com|openai|copilot\.com)|referrer=grok\.com",
     "Remove the tag and open the link. It shows a chatbot found the link, not who wrote the text."),
]

PATTERNS = [
    ("inflated importance",
     r"\b(?:stands?|stood|serves?|served) as (?:a |an )?(?:\w+ )?(?:testament|reminder|beacon|symbol|cornerstone)\b|"
     r"\bis a testament to\b|\bplay(?:s|ed|ing)? (?:a|an) (?:\w+ )?(?:crucial|pivotal|vital|significant|key|central) role\b|"
     r"\bkey turning point\b|\bpivotal moment\b|\bwatershed moment\b|\bindelible mark\b|"
     r"\bdeeply rooted\b|\b(?:ever-)?evolving landscape\b|\bprofound impact\b|\blasting (?:impact|legacy)\b|"
     r"\bset(?:s|ting)? the stage for\b|\bunderscor(?:es|ed|ing) (?:the|its) (?:importance|significance|need)\b",
     "Say what happened. Leave its importance to the reader."),
    ("tacked-on analysis",
     r",\s+(?:thereby |thus |ultimately |further )?(?:highlighting|underscoring|emphasi[sz]ing|showcasing|reflecting|"
     r"symboli[sz]ing|ensuring|fostering|cultivating|solidifying|cementing|enhancing|demonstrating|"
     r"contributing to|shedding light on|paving the way)\b",
     "End the sentence at the fact."),
    ("contrast formula",
     r"\bnot (?:just|only|merely|simply)\b[^.!?\n]{1,90}?(?:\bbut\b|[,;\u2014-]\s*(?:it|they|this)(?:'|\u2019)?s?\b)|"
     r"\b(?:it|this|that)(?:(?:'|\u2019)s| is) not (?:about )?[^.!?,;\n]{1,60}[,;\u2014]\s*(?:it|this|that)(?:(?:'|\u2019)s| is)\b|"
     r"\b(?:isn|wasn)(?:'|\u2019)t (?:just|only|merely|simply)\b|"
     r"\b(?:it|this|that)(?:(?:'|\u2019)s| is) not (?:just|only|merely|simply)\b|"
     r"\bless about [^.!?\n]{1,40}(?:,| and) more about\b",
     "State the real point on its own."),
    ("influence on debate",
     r"\b(?:spark(?:s|ed|ing)?|shap(?:es|ed|ing)|prompt(?:s|ed|ing)?|contribut(?:es|ed|ing) to|generat(?:es|ed|ing)) "
     r"(?:\w+ ){0,3}(?:discussions?|conversations?|debates?|reflection)\b",
     "Name who said what, or cut it."),
    ("online presence",
     r"\b(?:maintains?|has) (?:an? )?(?:active |strong |robust )?(?:social media|digital|online) presence\b",
     "Cut it, or say what they post."),
    ("vague authority",
     r"\b(?:experts?|observers|critics|scholars|researchers|analysts|many people|studies) "
     r"(?:have )?(?:argued?|believe|suggest(?:ed)?|noted?|agree|claim|contend|shown?|cited)\b(?! by)|"
     r"\b(?:industry )?experts say\b|\bindustry reports\b|\bit is widely (?:believed|regarded|considered)\b",
     "Name the source, or drop the claim."),
    ("dressed-up is or has",
     r"\b(?:serv(?:es|ed)|function(?:s|ed)|operat(?:es|ed)) as (?:a|an|the)\b|\bboasts? (?:a|an|over|more)\b",
     "Use is or has."),
    ("sales tone",
     r"\bnestled\b|\bin the heart of\b|\brich (?:cultural )?(?:heritage|history|tapestry)\b|\bgroundbreaking\b|"
     r"\bcutting-edge\b|\bseamless(?:ly)?\b|\bgame[- ]chang(?:er|ing)\b|\bunlock(?:s|ing)? the (?:power|potential)\b|"
     r"\bdiverse array\b|\bbreathtaking\b|\bmust-(?:see|visit)\b",
     "Describe it plainly."),
    ("formula ending",
     r"^\s*(?:in conclusion|in summary|to sum up|overall),|\bdespite (?:these|its|their) (?:\w+ ){0,3}challenges\b|"
     r"^#+\s*(?:conclusion|future (?:outlook|prospects)|challenges and [\w ]+)\s*$",
     "Stop when the content is finished."),
    ("needless caveat",
     r"\bit(?:(?:'|\u2019)s| is) (?:important|worth|crucial|essential) (?:to )?(?:not(?:e|ing)|remember(?:ing)?|consider(?:ing)?)\b|"
     r"\bshould be (?:treated|presented|understood) as [^.\n]{1,60} rather than\b|"
     r"\bdoes not (?:by itself |on its own )?establish that\b|"
     r"\bspecific details (?:about [^.\n]{1,40} )?(?:are|remain) (?:limited|scarce)\b|"
     r"\bmaintain(?:s|ed|ing)? a low profile\b|\bnot (?:publicly|widely) (?:available|documented|disclosed)\b|\bkeeps (?:his|her|their) personal (?:life|details) private\b",
     "Keep it only if readers would be misled without it."),
]

# Habits that people have too. They are worth a look when editing, and they never
# count toward the rating, because they say nothing about who wrote the text.
HABITS = [
    ("chat-style phrase",
     r"\bI hope this (?:helps|email finds you well|message finds you well)\b|^\s*great question!|"
     r"\byou(?:'|\u2019)re absolutely right!|\bhere(?:'|\u2019)s (?:a|the|your) (?:revised|polished|improved) (?:version|draft)\b",
     "Normal in a message to someone. Delete it from an essay, report or article."),
    ("staged opening",
     r"\bhere(?:'|\u2019)s (?:what you need to know|the thing|the kicker|the catch)\b|\blet(?:'|\u2019)s (?:dive in|dive into|unpack)\b|"
     r"\b(?:I|we)(?:(?:'|\u2019)(?:m|re)| am| are) (?:thrilled|excited|delighted|proud) to (?:announce|share|unveil|introduce)\b|"
     r"\bthe part (?:nobody|no one) (?:tells you|talks about)\b",
     "Start with the point itself."),
    ("punchline ending",
     r"\blet that sink in\b|\bthat(?:'|\u2019)s the (?:real |true )?(?:win|magic|beauty|power of|kind of)\b|"
     r"\bthat changes everything\b|\bNo [\w ]{2,25}\. No [\w ]{2,25}\.",
     "End on the fact, unless the line adds something new."),
    ("deep-sounding saying",
     r"\bat its core\b|\bthe (?:deeper|real) (?:issue|question|truth) is\b|\bis the (?:currency|language|heartbeat|backbone) of\b|"
     r"\bin today(?:'|\u2019)s (?:fast-paced|digital|modern|ever-changing) (?:world|age|landscape)\b",
     "Say the plain claim underneath it."),
    ("arguing with nobody",
     r"\bI(?:(?:'|\u2019)m| am) not saying\b|\bdon(?:'|\u2019)t get me wrong\b|\bsome (?:might|may) (?:say|argue)\b",
     "Keep it only if a reader would really object."),
    ("stacked hedge",
     r"\b(?:could|may|might|can) (?:potentially|possibly|perhaps|arguably|conceivably)\b|\bit could be argued that\b",
     "Keep one hedge, and keep the same amount of doubt."),
    ("vague link",
     r"\b(?:was|is|were|are|been) (?:widely |closely |particularly )?associated with\b",
     "Name the relationship if you know it. In a study, associated may be the exact finding."),
    ("telling readers what they know", r"^\s*as (?:you(?: may)?|we all) (?:already )?know,",
     "Lead with what is new."),
    ("talking about the document",
     r"\bthe (?:table|chart|figure|list) below (?:compares|shows|outlines|summari[sz]es|provides)\b|"
     r"\bthis (?:article|post|document|guide|section) (?:will )?(?:explores?|delves?|discuss(?:es)?|outlines?|examines?)\b",
     "Go straight to the subject. Fine where a report must state its plan."),
]

EMOJI = "[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705]"
FORMATTING = [
    ("bold label list", rf"^\s*(?:[-*+]|\d+\.)\s+(?:{EMOJI}\ufe0f?\s*)?\*\*[^*\n]{{1,60}}(?::\*\*|\*\*\s*:)", 3,
     "Write a paragraph unless readers need to scan."),
    ("emoji heading", rf"^#+\s*{EMOJI}", 1, "Remove the emoji."),
    ("emoji list", rf"^\s*(?:[-*+]\s+)?{EMOJI}", 2, "Remove the emoji."),
]


def blank(match):
    """Replace text with spaces so positions and line numbers stay the same."""
    return re.sub(r"[^\n]", " ", match.group(0))


def hide_code(text):
    text = re.sub(r"\A---\n.*?\n---(?=\n|\Z)", blank, text, flags=re.S)
    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", blank, text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]+`", blank, text)


def hide_quotes(text):
    """Quoted text belongs to someone else, so it is not checked for style."""
    text = re.sub(r"^\s*>[^\n]*$", blank, text, flags=re.M)
    return re.sub(r"\"[^\"\n]{1,300}\"|\u201c[^\u201d\n]{1,300}\u201d", blank, text)


def find(rules, text, original, strength):
    found = []
    for name, regex, advice in rules:
        for match in re.finditer(regex, text, flags=re.I | re.M):
            lead = len(match.group(0)) - len(match.group(0).lstrip())
            found.append({
                "line": original.count("\n", 0, match.start() + lead) + 1,
                "pattern": name,
                "strength": strength,
                "text": " ".join(original[match.start():match.end()].split())[:100],
                "advice": advice,
            })
    return found


def check(text):
    text = text.replace("\r\n", "\n")
    visible = hide_code(text)
    prose = hide_quotes(visible)
    words = len(re.findall(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*", prose))

    findings = find(LEFTOVERS, visible, text, "strong")
    style = find(PATTERNS, prose, text, "weak")

    stock = []
    for name, regex in STOCK_WORDS.items():
        for match in re.finditer(regex, prose, flags=re.I | re.M):
            stock.append((match.start(), name))
    kinds = sorted({name for _, name in stock})
    per_1000 = 1000 * len(stock) / words if words else 0
    cluster = len(kinds) >= 3 and per_1000 >= 6
    if cluster:
        lines = sorted({text.count("\n", 0, pos) + 1 for pos, _ in stock})
        style.append({
            "line": lines[0], "pattern": "stock word cluster", "strength": "moderate",
            "text": ", ".join(kinds), "lines": lines,
            "advice": "Put a specific fact back where these words stand. Synonyms do not help.",
        })

    different = len({f["pattern"] for f in style})
    rate = 1000 * len(style) / words if words else 0

    # Added after the rating is worked out, so that they cannot change it.
    style += find(HABITS, prose, text, "habit")
    for name, regex, minimum, advice in FORMATTING:
        hits = list(re.finditer(regex, visible, flags=re.M))
        if len(hits) >= minimum:
            style.append({
                "line": text.count("\n", 0, hits[0].start()) + 1, "pattern": name, "strength": "weak",
                "text": f"{len(hits)} times", "advice": advice,
            })
    dashes = prose.count("\u2014")
    if dashes >= 4 and 1000 * dashes / max(words, 1) > 8:
        style.append({
            "line": text.count("\n", 0, prose.index("\u2014")) + 1, "pattern": "many em dashes",
            "strength": "weak", "text": f"{dashes} in {words} words",
            "advice": "Use a comma, colon or full stop where it reads as well.",
        })

    findings = sorted(findings + style, key=lambda f: (f["line"], f["pattern"]))
    if words < MIN_WORDS:
        rating = "too short to rate"
    elif different >= 4 and rate >= 10:
        rating = "many signs"
    elif different >= 3 and rate >= 5:
        rating = "some signs"
    else:
        rating = "few signs"
    return {
        "words": words,
        "style_rating": rating,
        "chat_leftovers": sum(f["strength"] == "strong" for f in findings),
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser(description="Find common AI writing patterns in a text.")
    parser.add_argument("file", help="text or Markdown file, or - for standard input")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("--strict", action="store_true",
                        help="exit with 1 on chat leftovers or a rating of many signs")
    args = parser.parse_args()
    try:
        if args.file == "-":
            text = sys.stdin.buffer.read().decode("utf-8-sig")
        else:
            with open(args.file, encoding="utf-8-sig") as handle:
                text = handle.read()
    except (OSError, UnicodeDecodeError) as error:
        print(f"Could not read {args.file}: {error}", file=sys.stderr)
        return 2

    result = check(text)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for f in result["findings"]:
            print(f"line {f['line']}: [{f['strength']}] {f['pattern']}: {f['text']}")
            print(f"    {f['advice']}")
        print(f"\n{result['words']} words. Style: {result['style_rating']}. "
              f"Chat leftovers: {result['chat_leftovers']}.")
        print("These are editing notes. They do not show who wrote the text.")
    failed = result["chat_leftovers"] or result["style_rating"] == "many signs"
    return 1 if args.strict and failed else 0


if __name__ == "__main__":
    sys.exit(main())
