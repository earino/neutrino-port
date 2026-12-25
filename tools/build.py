"""Generate a static project site and all downloads from the same content."""
from datetime import date
from html import escape as esc
import re
from string import Template
import subprocess
from urllib.parse import quote

from package import ROOT, OUT, CONTENT, CONFIG as cfg, chapters, distribution, encoded, record, inventory

SITE = cfg["site"]
REPO = cfg["repository"]


def render(markdown):
    output = subprocess.run(
        ["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none", "--no-highlight"],
        input=markdown, check=True, text=True, encoding="utf-8", capture_output=True
    ).stdout
    # Label wide tables for keyboard users, without a JS dependency.
    def label(match):
        heading = esc(re.sub("<[^>]+>", "", match.group(1)))
        return (f'<div class="scroll" tabindex="0" role="region" aria-label="Table · {heading}">'
                '<table>')
    output = re.sub(r"<table>(?=\s*<thead>\s*<tr[^>]*>\s*<th[^>]*>(.*?)</th>)", label, output)
    return output.replace("</table>", "</table></div>")


def layout(name, **values):
    return Template((ROOT / "templates" / (name + ".html")).read_text(encoding="utf-8")).substitute(values)


def page(path, body, title, description):
    url = SITE + path.removesuffix("index.html")
    return encoded(layout("layout", title=esc(title), series=esc(cfg["series"]),
                          canonical=esc(url), description=esc(description), main=body,
                          version=cfg["version"], root=".." if "/" in path else ".", repo=REPO))


def home(notes, downloads):
    title, lead, rest = (CONTENT / "article.md").read_text(encoding="utf-8").split("\n\n", 2)
    assert title == "# " + cfg["title"]
    prompt = cfg["prompt"].replace("@URL@", SITE + "COMPANION.md")
    starters = "".join(
        f'<li><span id="q{i}">{esc(text)}</span>'
        f'<button data-copy="q{i}" aria-label="Copy starter {i}">Copy</button></li>'
        for i, text in enumerate(cfg["starters"], 1))
    full = cfg["package"] + ".zip"
    skill = cfg["skill"] + ".zip"

    def size(name):
        return f"{len(downloads[name])/1024:.0f} KiB"

    fields = {k: esc(cfg[k]) for k in ("category", "subject", "title", "figure_alt", "figure_caption",
                                        "byline", "date", "skill", "version", "deeplinkdocs")}
    return layout("home", **fields, lead=render(lead), article=render(rest), repo=REPO,
                  url=SITE+"COMPANION.md", prompt=esc(prompt), starters=starters, count=len(notes),
                  deep=esc(cfg["deep"] + quote(prompt, safe="")), evidence=cfg["evidence"],
                  words=len((lead+" "+rest).split()), full=full, skillzip=skill, full_size=size(full),
                  skill_size=size(skill), single_size=size("COMPANION.md"),
                  human_date=date.fromisoformat(cfg["date"]).strftime("%d %B %Y"))


def index(notes):
    items = "".join(
        f'<li><a href="{c["name"]}.html"><span class="eyebrow">{c["number"]}</span>'
        f'<span>{esc(c["title"])}</span><small>{esc(c["summary"])}</small></a></li>' for c in notes)
    return f"""<header class="note-header"><div class="eyebrow">{esc(cfg["subject"])} / Companion</div>
<h1>Field notes</h1>
<p>Pick a question or read in order. These are the chapters of the <a href="../COMPANION.md" download>single-file guide</a>.
For a new port, start with <a href="{notes[4]['name']}.html">chapter 05</a>. <a href="../#downloads">Download the evidence and examples</a> to work offline.</p></header>
<ol class="chapters">{items}</ol>"""


def chapter(notes, i):
    c = notes[i]
    links = []
    for j, entry in enumerate(notes):
        current = ' aria-current="page"' if i == j else ""
        links.append(f'<li><a{current} href="{entry["name"]}.html">{entry["number"]} · {esc(entry["title"])}</a></li>')
    prev = f'<a href="{notes[i-1]["name"]}.html">← Previous</a>' if i else '<a href="./">← Index</a>'
    nxt = f'<a href="{notes[i+1]["name"]}.html">Next chapter →</a>' if i+1 < len(notes) else '<a href="../#downloads">Downloads →</a>'
    return f"""<header class="note-header"><a class="eyebrow" href="./">Field notes / {c['number']} of {len(notes)}</a>
<h1>{esc(c['title'])}</h1></header>
<div class="note"><div><article class="prose">{render(c['body'])}</article>
<nav class="next" aria-label="Chapters">{prev}<a href="../COMPANION.md" download>Download guide</a>{nxt}</nav></div>
<aside aria-label="Chapter list"><div class="eyebrow">In the companion</div><ol>{''.join(links)}</ol>
<a href="{REPO}/blob/v{cfg['version']}/content/notes/{c['name']}.md">Markdown source ↗</a></aside></div>"""


def build():
    notes = chapters()
    downloads = distribution(notes)
    files = {**downloads, ".nojekyll": b"", "LICENSE.txt": (ROOT/"LICENSE.txt").read_bytes(),
             "figure.svg": (CONTENT/"figure.svg").read_bytes()}
    for name in ("style.css", "site.js", "mark.svg"):
        files[name] = (ROOT / "assets" / name).read_bytes()
    files["index.html"] = page("index.html", home(notes, downloads), cfg["title"], cfg["description"])
    files["notes/index.html"] = page("notes/index.html", index(notes), "Field notes", cfg["description"])
    entries = []
    for i, note in enumerate(notes):
        path = "notes/" + note["name"] + ".html"
        files[path] = page(path, chapter(notes, i), note["title"], note["summary"])
        entries.append({"title": note["title"], "summary": note["summary"], "url": SITE+path,
                        "markdown": SITE+"notes/"+note["path"].name})
        files["notes/"+note["path"].name] = note["path"].read_bytes()
    files["article.md"] = (CONTENT / "article.md").read_bytes()
    meta = {k: cfg[k] for k in ("version", "date", "title", "subject", "description", "site",
                                "repository", "evidence", "revision")}
    meta.update(license="CC-BY-4.0 (text), MIT (software)", article=SITE+"article.md",
                release=REPO+"/releases/tag/v"+cfg["version"], chapters=entries,
                downloads={k: {**v, "url": SITE+k} for k, v in inventory(downloads).items()})
    files["publication.json"] = record(meta)
    files["SHA256SUMS"] = encoded("\n".join(f"{r['sha256']}  {k}" for k,r in inventory(downloads).items()))
    nav = [f"# {cfg['title']}", "", "> " + cfg["description"], "", "## Start", "",
           f"- [Standalone Markdown companion]({SITE}COMPANION.md)", f"- [Short article]({SITE}article.md)",
           f"- [Edition, checksums and downloads]({SITE}publication.json)",
           f"- [Primary evidence]({cfg['evidence']})", "", "## Chapters", ""]
    nav.extend(f"- [{c['title']}]({c['markdown']}) — {c['summary']}" for c in entries)
    files["llms.txt"] = encoded("\n".join(nav))
    return files


if __name__ == "__main__":
    generated = build()
    for path, data in generated.items():
        dest = OUT / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    print(f"Wrote {len(generated)} files under docs/")
