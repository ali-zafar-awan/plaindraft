# Plaindraft

An honest AI humanizer, as a skill and a plugin, for Claude, ChatGPT, Codex, Cursor, Gemini, Copilot and other AI tools. It removes common AI writing patterns from your text, keeps your facts, and tells you what it cut. It can also review a text for AI signs without accusing anyone.

It is based on Wikipedia's guide [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), as read in December 2026. It covers all four pages of that guide, and [COVERAGE.md](COVERAGE.md) shows where each of the 133 sections is handled. It also fixes eleven everyday habits the guide doesn't list, such as "Here's what you need to know".

## Example

Before:

> The 2019 Lahore Science Festival stands as a testament to the city's vibrant scientific landscape. Held over two days in January, it attracted 40 exhibitors, showcasing innovation, creativity, and collaboration. Experts argue that it was not just an event, but a pivotal movement, fostering a deeper appreciation for science among students.

After:

> The 2019 Lahore Science Festival was held over two days in January and had 40 exhibitors.

Cut, because the text gives no support for them:

- "Experts argue": which experts?
- Students gained "a deeper appreciation for science": is there a survey or a quote?
- "Innovation, creativity, and collaboration": what did the exhibitors show?

The result is shorter because the original had little to say. Answer the questions and the paragraph gets longer with real content.

## What it does

- **Write:** drafts from your facts and asks when there aren't enough of them.
- **Edit:** fixes the patterns, compares facts before and after, and lists every claim it cut.
- **Match your voice:** give it a sample of your writing and it follows your style. Casual messages are left almost alone.
- **Review:** quotes each sign, says how strong it is, and gives the other side too. It never gives a percentage.

## Install

You can install this as a **skill** (one folder of instructions) or as a **plugin** (the same skill in a package your tool can update). Pick one. Two copies in the same tool do the same job and can get out of step.

| Your tool | Quickest way |
|---|---|
| Any coding agent | [One command for all of them](#any-tool-one-command) |
| Claude app or Claude Code | [Claude](#claude) |
| ChatGPT or Codex | [ChatGPT and Codex](#chatgpt-and-codex) |
| Cursor or Grok Build | [Cursor](#cursor) |
| Gemini CLI | [Gemini CLI](#gemini-cli) |
| GitHub Copilot or VS Code | [GitHub Copilot and VS Code](#github-copilot-and-vs-code) |
| No command line | [Copy the folder](#copy-the-folder) |
| A chatbot with no skills | [Paste it](#any-other-chatbot) |

### Any tool, one command

The [skills CLI](https://github.com/vercel-labs/skills) needs [Node.js](https://nodejs.org). It finds the tools on your computer and asks where to install:

```bash
npx skills add ali-zafar-awan/plaindraft
```

To choose yourself, name the tools with `-a`. Add `-g` to install for all your projects:

```bash
npx skills add ali-zafar-awan/plaindraft -g -a claude-code -a codex -a cursor -a gemini-cli -a github-copilot -a windsurf -a opencode
```

Use `-a '*'` for every tool it supports, which includes Cline, Roo Code, Kilo Code, Amp, Goose, Kiro and many more.

The [GitHub CLI](https://cli.github.com) does the same from version 2.90. Change `cursor` to your tool:

```bash
gh skill install ali-zafar-awan/plaindraft plaindraft --agent cursor --scope user
```

### Claude

**Claude Code, plugin:**

```bash
claude plugin marketplace add ali-zafar-awan/plaindraft
claude plugin install plaindraft@plaindraft
```

Inside a session, use `/plugin marketplace add` and `/plugin install` with the same names.

**Claude Code, skill:**

```bash
npx skills add ali-zafar-awan/plaindraft -g -a claude-code
```

**Claude app, plugin:** open Plugins, choose Add, then Add marketplace. Enter `ali-zafar-awan/plaindraft` and add the plugin.

**Claude app, skill:** [make the ZIP](#make-a-zip-to-upload), then open Plugins, choose Add, then Upload plugin. It accepts skill ZIPs too.

### ChatGPT and Codex

**Codex, plugin:**

```bash
codex plugin marketplace add ali-zafar-awan/plaindraft
codex plugin add plaindraft@plaindraft
```

**Codex, skill:**

```bash
npx skills add ali-zafar-awan/plaindraft -g -a codex
```

**ChatGPT, skill:** [make the ZIP](#make-a-zip-to-upload). Open Plugins, then the Skills tab, choose Add, then Upload from your computer. Not every account has this.

### Cursor

**Plugin:** open Customize, choose From GitHub Repository, and enter `https://github.com/ali-zafar-awan/plaindraft`. Then install the plugin. Grok Build uses the same steps and folders.

**Skill:**

```bash
npx skills add ali-zafar-awan/plaindraft -g -a cursor
```

### Gemini CLI

**Extension (Gemini's name for a plugin):**

```bash
gemini extensions install https://github.com/ali-zafar-awan/plaindraft
```

**Skill:**

```bash
gemini skills install https://github.com/ali-zafar-awan/plaindraft --path skills/plaindraft
```

### GitHub Copilot and VS Code

**Copilot CLI, plugin:**

```bash
copilot plugin marketplace add ali-zafar-awan/plaindraft
copilot plugin install plaindraft@plaindraft
```

**VS Code, plugin:** open the Command Palette, run `Chat: Install Plugin From Source`, and enter `https://github.com/ali-zafar-awan/plaindraft`.

**Skill for both:**

```bash
npx skills add ali-zafar-awan/plaindraft -g -a github-copilot
```

### Copy the folder

This works in any tool that reads skills. On the GitHub page, choose Code, then Download ZIP, and unzip it. Copy the folder `skills/plaindraft` into the right place:

| Tool | For all projects | For one project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.gemini/skills/` |
| GitHub Copilot, VS Code | `~/.copilot/skills/` | `.github/skills/` |
| Many others | `~/.agents/skills/` | `.agents/skills/` |

`~` is your home folder, such as `C:\Users\you` on Windows. `SKILL.md` must end up directly inside a folder called `plaindraft`. Restart the tool afterwards.

The same thing with commands, for Claude Code on macOS or Linux:

```bash
git clone https://github.com/ali-zafar-awan/plaindraft
mkdir -p ~/.claude/skills
cp -r plaindraft/skills/plaindraft ~/.claude/skills/
```

And in Windows PowerShell:

```powershell
git clone https://github.com/ali-zafar-awan/plaindraft
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
Copy-Item -Recurse plaindraft\skills\plaindraft "$HOME\.claude\skills\"
```

### Make a ZIP to upload

Download and unzip the repo, open its `skills` folder, and compress the `plaindraft` folder inside it. Compress the folder itself, so the ZIP contains `plaindraft/SKILL.md`.

### Any other chatbot

For a chatbot that has no skills, attach `SKILL.md` and `references/patterns.md` to a chat and write:

> Follow the instructions in SKILL.md. Edit this text: ...

If the chatbot saves custom instructions, you can paste `SKILL.md` there, if it fits. The scripts won't run this way, so the fact check is done by hand.

### Use it

Ask in plain words, such as "edit this so it doesn't sound like AI" or "does this look AI-written?". You can also call it by name:

| Tool | Type |
|---|---|
| Claude Code, plugin | `/plaindraft:plaindraft` |
| Claude Code, skill | `/plaindraft` |
| Codex | `$plaindraft` |
| Cursor | `/`, then pick it |

### Update or remove

| Installed with | Update | Remove |
|---|---|---|
| `npx skills` | `npx skills update plaindraft -g` | `npx skills remove plaindraft -g` |
| `gh skill` | `gh skill update plaindraft` | delete the folder |
| Claude Code | `claude plugin update plaindraft@plaindraft` | `claude plugin uninstall plaindraft@plaindraft` |
| Codex | `codex plugin marketplace upgrade plaindraft` | `codex plugin remove plaindraft@plaindraft` |
| Copilot CLI | `copilot plugin update plaindraft` | `copilot plugin uninstall plaindraft` |
| Gemini CLI | `gemini extensions update plaindraft` | `gemini extensions uninstall plaindraft` |

### What was tested

On 25 December 2026, installs from a local copy worked in Claude Code 2.1.358, Codex 0.180.0, Copilot CLI 1.0.129, Gemini CLI 0.74.1 (as an extension), skills CLI 1.12.2 and GitHub CLI 2.95.0. The steps for the Claude app, ChatGPT, Cursor, VS Code and `gemini skills install` come from each tool's documentation. If one has changed, please open an issue.

## The scripts

Both need Python 3 and nothing else. They are in `skills/plaindraft/scripts`. They read only the files you give them and use no network.

`compare_facts.py` lists numbers, names, quotations and links that changed in an edit. It also flags lost doubt, such as "may reduce" turning into "reduces".

```console
$ python3 scripts/compare_facts.py before.txt after.txt
ADDED numbers: 50
    not in the original, so remove it or confirm it
MISSING numbers: 40
    restore it, or tell the user it was cut
```

`check_text.py` lists patterns with line numbers. Everyday habits are listed too, but they never affect the rating, because everyone writes them. Add `--strict` to use it in CI.

```bash
python3 scripts/check_text.py draft.md
```

## How often the checker is wrong

I ran it on the public [Ghostbuster dataset](https://github.com/vivek3141/ghostbuster-data) of human and AI texts. The rules were tuned on one half of the files, and the table shows the other half. Texts under 150 words are not rated.

| Texts | Rated | Many signs | Some signs | Few signs |
|---|---|---|---|---|
| Human: essays | 491 | 0 | 1 | 490 |
| Human: university students (BAWE) | 713 | 0 | 1 | 712 |
| Human: learners of English (PELIC, Lang-8) | 170 | 0 | 0 | 170 |
| Human: news | 495 | 0 | 0 | 495 |
| Human: stories | 430 | 0 | 0 | 430 |
| ChatGPT: essays | 500 | 87 | 217 | 196 |
| ChatGPT: news | 513 | 1 | 19 | 493 |
| ChatGPT: stories | 455 | 1 | 15 | 439 |
| Claude: essays | 500 | 0 | 22 | 478 |
| Claude: news | 500 | 0 | 1 | 499 |
| Claude: stories | 488 | 0 | 0 | 488 |

It rarely flags human writing, and it misses most AI writing. "Few signs" therefore doesn't mean a person wrote the text. The AI texts come from 2023 models, and newer models write differently.

To repeat the test, clone the dataset and run `python3 tests/measure.py` with the folders you want.

## Limits

- It won't get text past AI detectors. That isn't its job.
- Rules on AI use at your school or job still apply to edited text.
- The word lists and scripts cover English only.
- `compare_facts.py` can't judge meaning. It misses an invented claim that has no number, name, quotation or link.

## Other skills like this

[blader/humanizer](https://github.com/blader/humanizer) is the best known one. It does the same main job and puts more work into tone and voice. Read in December 2026, the two differ like this:

| | Plaindraft | humanizer 5.0.2 |
|---|---|---|
| Facts not in your draft | never added; it asks you | may be added if the AI knows them to be true |
| What was cut | always listed | shown if you ask |
| Fact check after an edit | a script, plus reading | reading |
| "Did AI write this?" | evidence, strength, the other side | points to passages worth changing |
| Chatbot codes and false references | listed by chatbot | not covered in detail |
| Track record | new | widely used, with many releases |

[ultimate-humanizer](https://github.com/DrARaj/ultimate-humanizer) has a larger rule set and a linter.

## Contributing

Bug reports are most useful with a short text sample: a human sentence that was flagged, or a fact the comparison missed. Run the tests before a pull request:

```bash
python3 -m unittest discover -s tests
```

When you release a change, raise `version` in all four files: `plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json` and `gemini-extension.json`. A test checks that they match. In Claude Code, people only get the update when that number changes.

The `evals` folder has seven prompts with pass conditions for testing the skill itself. They are written for `claude plugin eval . --allow-tools Write,Edit,Bash` in Claude Code 2.1.269 or later. Those are real model runs and count toward your usage.

## Credits and licence

The patterns come from [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) by Wikipedia contributors, used under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). They were shortened, reworded and turned into instructions, and the examples are new. This repo uses the same licence, so you can share and adapt it if you give credit and keep the licence.

The idea of covering everyday habits, and several of the habits themselves, came from reading [blader/humanizer](https://github.com/blader/humanizer) (MIT). The wording and examples here are new.

The skill was written with help from Claude. Wikipedia and Anthropic don't endorse it.
