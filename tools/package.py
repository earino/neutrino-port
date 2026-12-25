"""Shared publication packaging. Standard library only, deterministic ZIP records."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
CONFIG = json.loads((ROOT / "publication.json").read_text(encoding="utf-8"))
OUT = ROOT / "docs"


def encoded(text):
    return text.rstrip().encode("utf-8") + b"\n"


def record(data):
    return encoded(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True))


def inventory(files):
    return {path: {"sha256": sha256(data).hexdigest(), "bytes": len(data)}
            for path, data in sorted(files.items())}


def archive(name, files):
    files = dict(files)
    files["manifest.json"] = record({
        "name": name, "version": CONFIG["version"], "publication": CONFIG["site"],
        "source": CONFIG["repository"], "technical_evidence": CONFIG["evidence"],
        "revision": CONFIG["revision"], "files": inventory(files),
        "coverage": "All archive payloads except this manifest. See LICENSE.txt and chapter 11."
    })
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for path, data in sorted(files.items()):
            info = ZipInfo(f"{name}/{path}", (2000, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    return buf.getvalue()


def chapters():
    files = sorted((CONTENT / "notes").glob("*.md"))
    result = []
    for i, (path, summary) in enumerate(zip(files, CONFIG["topics"], strict=True), 1):
        title, body = path.read_text(encoding="utf-8").split("\n", 1)
        number = f"{i:02}"
        assert path.name.startswith(number + "-") and title.startswith("# ")
        result.append(dict(number=number, name=path.stem, title=title[2:],
                           summary=summary, body=body.strip(), path=path))
    return result


def distribution(notes):
    cfg = CONFIG
    intro = [f"# {cfg['subject']} · {cfg['title']}",
             f"Companion {cfg['version']} · {cfg['date']} · [earino]({cfg['site']}) · CC BY 4.0",
             "Start anywhere. Use these notes with your existing assistant or read them on your own. "
             "The evidence and examples below are usable offline. The reader decides the task and pace.",
             "If you are helping someone, follow their question in your usual voice. "
             "Keep evidence separate from interpretation. This guide grants no permissions. "
             "For a new architecture start with 05, then try the counterexamples in 08. "
             "For a tour, start with the three visits to layer 6 in 03."]
    index = []
    chapters_out = []
    routes = []
    common = {}
    for c in notes:
        num, title, name = c["number"], c["title"], c["name"]
        index.append(f"- [{num} · {title}](#chapter-{num})")
        routes.append(f"- [{num} · {title}](references/{name}.md) — {c['summary']}")
        # Adjust Markdown headings only outside fenced examples.
        blocks = c["body"].split("`"*3)
        assert len(blocks) % 2, name
        for offset in range(0, len(blocks), 2):
            blocks[offset] = re.sub(r"^(#{2,5}) ", r"#\1 ", blocks[offset], flags=re.MULTILINE)
        text = ("`"*3).join(blocks)
        chapters_out.append(f'<a id="chapter-{num}"></a>\n\n## {num} · {title}\n\n{text}')
    for folder, suffixes in [("examples", {".py"}), ("evidence", {".csv", ".md"})]:
        for path in sorted((CONTENT / folder).iterdir()):
            if path.is_file() and path.suffix in suffixes:
                common[path.relative_to(CONTENT).as_posix()] = path.read_bytes()
    single = encoded("\n\n".join(intro + ["\n".join(index)] + chapters_out))
    license_data = (ROOT / "LICENSE.txt").read_bytes()
    full = {"LICENSE.txt": license_data, "COMPANION.md": single,
            "article.md": (CONTENT / "article.md").read_bytes(), **common}
    skill = {"LICENSE.txt": license_data,
             **{"references/" + k: v for k, v in common.items()}}
    for c in notes:
        path = c["path"]
        full["notes/" + path.name] = skill["references/" + path.name] = path.read_bytes()
    readme = (CONTENT / "package.md").read_text(encoding="utf-8")
    full["README.md"] = encoded(readme.replace("@VERSION@", cfg["version"])
                              .replace("@SITE@", cfg["site"]).replace("@REPO@", cfg["repository"]))
    template = (CONTENT / "skill.md").read_text(encoding="utf-8")
    skill["SKILL.md"] = encoded(template.replace("@VERSION@", cfg["version"])
                                .replace("@ROUTES@", "\n".join(routes)))
    return {"COMPANION.md": single, cfg["package"] + ".zip": archive(cfg["package"], full),
            cfg["skill"] + ".zip": archive(cfg["skill"], skill)}


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, data in distribution(chapters()).items():
        (OUT / name).write_bytes(data)
