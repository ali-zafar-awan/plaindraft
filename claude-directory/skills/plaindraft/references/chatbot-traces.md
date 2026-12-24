# Traces left by chatbots

These are leftovers from copying out of a chatbot. Remove them from anything being finished. In a review, codes are the strongest evidence there is, because people don't type them.

## Chat phrases

Text meant for the person using the chatbot: "I hope this helps", "Of course!", "Certainly!", "You're absolutely right!", "Would you like...", "is there anything else", "let me know", "more detailed breakdown", "here is a...", "a Wikipedia-style article".

Some of these are normal between people. "I hope this helps" and "let me know" belong in an email or a forum reply. In an essay, article or report they are leftovers. "As an AI language model" and "Certainly! Here is your essay" are leftovers anywhere.

Pasted logs may also contain "You said:" and "ChatGPT said:".

## Unfilled blanks

- `[Your Name]`, `[Company]`, `[insert statistic]`
- **Dates:** `2025-XX-XX`
- **Links:** `URL`, `example.com/article`, `https://www.example.com/...` where a real address belongs

Ordinary templates have blanks too, so in a review look for other signs before you conclude anything.

## Notes to the editor

Hidden comments, or notes in the text, that tell someone to finish the work: "Verify before publishing", "Add source once confirmed", "Check this figure", "Editor's note", "source audit". Do what the note asks, then delete it. In a web page or wiki, look inside `<!-- -->`. Some templates ship with their own comments, so check that first.

## Codes by chatbot

| Chatbot | What it leaves |
|---|---|
| ChatGPT | `:contentReference[oaicite:0]{index=0}`, `oai_citation`, `citeturn0search0`, `iturn0image0`, `turn0news0`, `turn1file0`, `Example+1` after a source name, `({"attribution":{"attributableIndex":"0-1"}})`, and invisible private-use characters |
| Gemini | `[cite: 1]`, `[cite: 2, 6]`, bare `[1, 2]` markers with no list, `[span_1](start_span)`, `[span_1](end_span)`, text wrapped in `<mark>` |
| Grok | `grok_card` tags, `grok_render_citation_card_json` |
| DeepSeek | `【85†L261-269】` |
| Perplexity | `[attached_file:1]`, `[web:1]`, links containing `ppl-ai-file-upload` |
| Not yet known | `:::writing{variant="document" id="12345"}` with `:::` at the end |

Each code stands where a source or link used to be. After you delete it, that claim has no source, so check it.

## Link tags

`utm_source=chatgpt.com`, `utm_source=openai`, `utm_source=copilot.com`, `referrer=grok.com`.

They show that a chatbot found the link. They don't show who wrote the text, because people also use chatbots to look for sources. Gemini and Claude add such tags less often.

## Markdown in the wrong place

Markdown symbols in a place that doesn't display them, such as an email, a form or a wiki:

- `**bold**` with the asterisks showing
- `##` in front of headings
- `[text](address)` links
- `---` between sections
- three backticks around the whole text, sometimes with a word such as `wikitext` after them

Developers, researchers and people who use Reddit, Discord, Slack or Obsidian write Markdown by hand, so it is weak evidence alone.

## References

| Fault | What to check |
|---|---|
| Links that never worked | Several dead links in new text, with no archived copy. A link can also be blocked for you or cut off in copying. |
| Full citation, link to a home page | The citation names an article but the address stops at `example.com`. |
| Bad DOI or ISBN | The DOI doesn't open, or the ISBN fails its check digit. |
| DOI for another paper | It opens, but the title and authors differ. |
| Book with no page or link | The book may be real and still not contain the claim. General textbooks are common here. |
| Page numbers that don't fit | Search the book for a key word from the claim. |
| Odd reference marks | `↩` after footnotes, or the same source repeated with broken reuse codes. |
| Sources listed but never used | Entries in the reference list that nothing in the text points to, or the reverse. |
| Old access dates | "Accessed 12 December 2024" in text written a year later. Mostly older models. Copied citations do this too. |

Say which references you checked, and mark the rest as unchecked. Never invent a replacement.
