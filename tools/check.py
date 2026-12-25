"""Verify the checked-in site, archives and public payload without live services."""
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
from urllib.parse import urljoin, urlsplit, unquote
from zipfile import ZipFile

from build import build
from package import CONTENT, OUT, ROOT, CONFIG, chapters, inventory

if not __debug__:
    sys.exit("Run the checks without Python optimization flags.")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = []
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if "id" in info:
            assert info["id"] not in self.ids, info["id"]
            self.ids.add(info["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "img":
            assert "alt" in info
        for key in ("href", "src"):
            if key in info:
                self.targets.append(info[key])


def scan(name, data):
    text = data.decode("utf-8")
    # Guard against common mistakes. Human review still matters.
    forbidden = [r"/(?:Users|home|private/var)/[^/\s]+/", r"\bgh[pousr]_[A-Za-z0-9]{20,}",
                 r"\bgithub_pat_[A-Za-z0-9_]{20,}", r"-----BEGIN [A-Z ]*PRIVATE KEY",
                 r"(?i)authorization:\s*bearer\s+\S+", r"\bsk-[a-zA-Z0-9_-]{30,}",
                 r"\b[^\s@]+@[A-Za-z0-9.-]+\.[a-zA-Z]{2,}\b"]
    assert not any(re.search(pat, text) for pat in forbidden), f"Check public content of {name}"
    assert not re.search(r"@(VERSION|ROUTES|URL|SITE|REPO)@", text), name


def archives(site):
    with tempfile.TemporaryDirectory() as tmp:
        for folder in (CONFIG["package"], CONFIG["skill"]):
            with ZipFile(BytesIO(site[folder+".zip"])) as z:
                assert z.testzip() is None
                names = z.namelist()
                assert len(names) == len(set(names))
                for n in names:
                    parts = PurePosixPath(n).parts
                    assert parts[0] == folder and ".." not in parts
                    scan(n, z.read(n))
                z.extractall(tmp)
            base = Path(tmp)/folder
            manifest = json.loads((base/"manifest.json").read_bytes())
            assert manifest["version"] == CONFIG["version"]
            contents = {p.relative_to(base).as_posix():p.read_bytes() for p in base.rglob("*")
                        if p.is_file() and p.name != "manifest.json"}
            assert inventory(contents) == manifest["files"]
            if folder == CONFIG["package"]:
                assert contents["COMPANION.md"] == site["COMPANION.md"]
                assert contents["article.md"] == site["article.md"]
                parent = "notes/"
                for program in sorted((base/"examples").glob("*.py")):
                    subprocess.run([sys.executable, "-I", "-B", str(program)], check=True)
            else:
                front, body = contents["SKILL.md"].decode().split("---\n", 2)[1:]
                fields = dict(line.split(": ",1) for line in front.splitlines() if ": " in line)
                assert fields["name"] == folder and len(folder) <= 64
                assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder)
                assert 1 <= len(fields["description"]) <= 1024
                assert len(body.splitlines()) < 500
                parent = "references/"
            for c in chapters():
                name = c["path"].name
                assert contents[parent+name] == site["notes/"+name] == c["path"].read_bytes()
                if folder == CONFIG["skill"]:
                    assert f"({parent}{name})" in body


def check():
    site = build()
    actual = {f.relative_to(OUT).as_posix():f.read_bytes() for f in OUT.rglob("*") if f.is_file()}
    assert set(actual) == set(site), set(actual) ^ set(site)
    pages = {}
    for name, data in site.items():
        assert actual[name] == data, f"Regenerate {name}"
        if not name.endswith(".zip"):
            scan(name, data)
        if name.endswith(".html"):
            doc = Links()
            doc.feed(data.decode())
            assert doc.h1 == 1
            pages[name] = doc
    root = CONFIG["site"]
    for name, doc in pages.items():
        for link in doc.targets:
            absolute = urljoin(root+name,link)
            assert not link.startswith("/"), link
            if absolute.startswith(root):
                target = urlsplit(absolute[len(root):])
                path = target.path + ("index.html" if target.path.endswith("/") or not target.path else "")
                assert path in site, (name,link)
                if target.fragment:
                    assert unquote(target.fragment) in pages[path].ids, (name,link)
            else:
                assert absolute.startswith("https://"), link
    for name, info in json.loads(site["publication.json"])["downloads"].items():
        assert info["url"] == root+name
        assert info["sha256"] == inventory({name:site[name]})[name]["sha256"]
    archives(site)
    print(f"Verified {len(pages)} pages, {len(site)} files, both archives and examples.")


if __name__ == "__main__":
    check()
