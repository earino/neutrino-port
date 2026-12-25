# What a looped model can’t reuse

[Read the article](https://earino.github.io/neutrino-port/) · [Field notes](https://earino.github.io/neutrino-port/notes/) · [Technical evidence](https://github.com/lunaroute/lunatic-local/pull/196) · [Releases](https://github.com/earino/neutrino-port/releases)

A short article and a portable engineering companion about bringing Fermion Research’s Neutrino-2 Mac checkpoint to lunatic-local with Rust and Metal. The project asks whether a reader can learn more by discussing a real engineering record with a familiar assistant than by reading a long tutorial.

## Explore this with your AI

1. Download [COMPANION.md](https://earino.github.io/neutrino-port/COMPANION.md).
2. Upload that one file to an assistant you already use.
3. Ask a question. Try “Why did our fastest-looking loop schedule lose its advantage?” or “Help me assess this other architecture.”

If your client cannot open files, paste a [chapter](content/notes/). The guide works offline. No site account, backend, API key, analytics or embedded chat is involved. The optional links to other services follow those services’ own terms.

| Download | Intended use |
|---|---|
| [Single Markdown file](https://earino.github.io/neutrino-port/COMPANION.md) | All eleven chapters, prompts and explanations |
| [Complete ZIP](https://earino.github.io/neutrino-port/neutrino-companion.zip) | Article, companion, chapters, two Python examples, evidence CSVs and manifest |
| [Optional skill ZIP](https://earino.github.io/neutrino-port/port-lunatic-model.zip) | An Agent Skills entry point and selectively loaded references |

[Publication metadata](https://earino.github.io/neutrino-port/publication.json) · [llms.txt](https://earino.github.io/neutrino-port/llms.txt) · [SHA-256 sums](https://earino.github.io/neutrino-port/SHA256SUMS)

## Start engineering

For an unfamiliar model, begin with [the porting procedure](content/notes/05-port.md). Test your assumptions with [the worked cases](content/notes/08-transfer.md). Check [the numerical validation guide](content/notes/06-validation.md) before comparing speed. For exact versions, model hashes and testimony versus evidence, see [the register](content/notes/11-sources.md).

Inspect the skill before installing it. Unzip it and place the entire `port-lunatic-model` directory under `~/.agents/skills/` for [Codex](https://developers.openai.com/codex/skills/) or `~/.claude/skills/` for [Claude Code](https://code.claude.com/docs/en/skills). Keep `SKILL.md` and `references/` together. Check your client’s current policy and restart if required. Ask the agent to use the skill for an assessment. The [format specification](https://agentskills.io/specification) defines packaging. Installing a skill gives no additional permissions.

## Rebuild or verify

The website is static. Local builds require Python 3.10+ and [Pandoc 3.8.2.1](https://github.com/jgm/pandoc/releases/tag/3.8.2.1). Run from the repository root with a UTF-8 environment.

```sh
python3 -B tools/build.py
python3 -B tools/check.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open `http://127.0.0.1:8000/`. To rebuild only the downloads, `python3 -B tools/package.py` needs just Python. Run the full build before committing. The check regenerates in memory, compares all output bytes, verifies site links and archive digests, extracts both distributions and runs the teaching programs. Inspect code before running it.

Use [publication architecture](ARCHITECTURE.md) for the release procedure, reuse boundaries and limitations. See [evaluation](EVALUATION.md) for agent tests and validation evidence.

## Rights

Original text, illustration and measurement compilation are available under CC BY 4.0. Original software uses MIT. See [LICENSE.txt](LICENSE.txt). The article credits the contributor’s work with an AI coding assistant. This publication is independent of LunaRoute and Fermion Research. It does not redistribute lunatic-local source, Fermion software, model weights, model data, original prompts, generated replies, raw conversations or system traces.

Powered by Neutrino, Fermion Research.
