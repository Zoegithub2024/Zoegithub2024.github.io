"""Read-only SEO preflight for the static portfolio (standard library only)."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree
import json
import sys

BASE = "https://zoegithub2024.github.io/"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class Head(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta = {}
        self.links = {}
        self.data = []
        self.script = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            name = a.get("name") or a.get("property")
            if name:
                self.meta.setdefault(name, []).append(a.get("content", ""))
        elif tag == "link":
            self.links.setdefault(a.get("rel"), []).append(a.get("href", ""))
        elif tag == "script" and a.get("type") == "application/ld+json":
            self.script = True
            self.data.append("")

    def handle_data(self, data):
        if self.script:
            self.data[-1] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.script = False


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    errors = []
    expected = set()
    descs = {}
    for page in sorted(root.rglob("*.html")):
        rel = page.relative_to(root).as_posix()
        redirect = rel == "reading/index.html"
        url = BASE + ("" if rel == "index.html" else "blog/index.html" if redirect else rel)
        h = Head()
        h.feed(page.read_text(encoding="utf-8"))
        if h.links.get("canonical") != [url]:
            errors.append(f"{rel}: incorrect or duplicate canonical")
        description = h.meta.get("description", [])
        if len(description) != 1 or not description[0].strip():
            errors.append(f"{rel}: missing or duplicate description")
        elif description[0] in descs:
            errors.append(f"{rel}: description duplicated by {descs[description[0]]}")
        else:
            descs[description[0]] = rel
        for icon in h.links.get("icon", []):
            if not (page.parent / icon).is_file():
                errors.append(f"{rel}: missing favicon")
        if len(h.links.get("icon", [])) != 1:
            errors.append(f"{rel}: missing or duplicate favicon declaration")
        if not redirect:
            expected.add(url)
            for key in ("og:title", "og:description", "og:url", "og:type", "og:image", "twitter:card"):
                if len(h.meta.get(key, [])) != 1 or not h.meta[key][0]:
                    errors.append(f"{rel}: missing or duplicate {key}")
            if h.meta.get("og:url") != [url]:
                errors.append(f"{rel}: og:url differs from canonical")
            for image in h.meta.get("og:image", []):
                if not image.startswith(BASE) or not (root / urlsplit(image).path.lstrip("/")).is_file():
                    errors.append(f"{rel}: social share image missing")
        for content in h.data:
            try:
                json.loads(content)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}: invalid JSON-LD: {exc}")
    try:
        tree = ElementTree.parse(root / "sitemap.xml")
        urls = [e.text for e in tree.findall("s:url/s:loc", NS)]
        if len(urls) != len(set(urls)):
            errors.append("sitemap: duplicate URLs")
        if set(urls) != expected:
            errors.append(f"sitemap: missing={sorted(expected-set(urls))}; unexpected={sorted(set(urls)-expected)}")
    except (OSError, ElementTree.ParseError) as exc:
        errors.append(f"sitemap: {exc}")
    robots = root / "robots.txt"
    if not robots.is_file() or f"Sitemap: {BASE}sitemap.xml" not in robots.read_text(encoding="utf-8"):
        errors.append("robots.txt: sitemap declaration missing")
    print(f"SEO preflight: {len(expected)} indexable pages; {len(errors)} errors")
    for error in errors:
        print(error)
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
