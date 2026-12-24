# Plaindraft

Plaindraft makes AI-sounding text read like you wrote it. It removes common AI writing patterns, keeps your facts, and lists every claim it had to cut. It can also review a text for signs of AI writing without accusing anyone.

It is based on Wikipedia's guide [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing).

## Try it

Ask in your own words, or type `/plaindraft` and paste your text. For example:

1. "Edit this so it sounds like me, and tell me what you cut: The library serves as a vibrant hub for the community, offering workshops, events, and resources, highlighting its enduring commitment to lifelong learning."
2. "Write a short email to my professor asking for two more days on the lab report. I was ill on Monday and Tuesday."
3. "Does this paragraph look AI-written? Show me the evidence on both sides." Then paste the paragraph.

For the first one, expect something close to "The library runs workshops and events", followed by the claims it cut and a question about each.

## What it does

- **Write:** drafts from your facts, and asks when there aren't enough of them.
- **Edit:** fixes the patterns, compares the facts before and after, and lists what it cut.
- **Review:** quotes each sign, says how strong it is, and gives the other side too. It never gives a percentage or claims proof.

Share a sample of your own writing if you want the result to follow your style.

## What it reads and sends

The plugin is a set of written instructions for Claude. It has no scripts, servers or connectors, and it collects and stores nothing. If your text cites links and you ask about them, Claude may open those links to check them. The [privacy policy](PRIVACY.md) says the same in more detail.

## Limits

- It improves writing. It does not beat AI detectors, and detectors are often wrong.
- A review can't prove who wrote a text. Don't use one as the only reason to punish someone.
- The word lists cover English. Other languages get the general advice only.
- If your course, employer or publisher has rules on AI use, they still apply after an edit.

## If something goes wrong

- **It didn't start:** name it in your request, as in "use Plaindraft to edit this".
- **It changed too much:** ask it to change only the AI patterns and leave the rest.
- **It lost or added a fact:** tell it which one, then please report it.

Report problems at [github.com/ali-zafar-awan/plaindraft/issues](https://github.com/ali-zafar-awan/plaindraft/issues). A short sample of the text helps most.

## Credits and licence

By [Ali Zafar Awan](https://github.com/ali-zafar-awan), written with help from Claude. The patterns come from Wikipedia's editors, so this is shared under the same licence, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [full project](https://github.com/ali-zafar-awan/plaindraft) has versions for other AI tools.
