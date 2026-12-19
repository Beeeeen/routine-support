"""Check the static support pages locally, without following external links."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "a":
            self.links.append(dict(attrs).get("href") or "")


root = Path(__file__).resolve().parents[1]
for name, other in [("index.html", "privacy.html"), ("privacy.html", "index.html")]:
    page = Page()
    page.feed((root / name).read_text(encoding="utf-8"))
    page.close()
    for tag in ("title", "main", "h1"):
        if page.tags.count(tag) != 1:
            raise SystemExit(f"{name} needs exactly one {tag}")
    if other not in page.links:
        raise SystemExit(f"{name} must link to {other}")
    if name == "index.html" and not any(h.startswith("mailto:") and "@" in h for h in page.links):
        raise SystemExit("Missing support address")
    for href in page.links:
        url = urlsplit(href)
        if url.scheme in ("https", "mailto"):
            continue
        if url.scheme or url.netloc or not href or (url.path and url.path not in (name, other)):
            raise SystemExit(f"Unexpected or broken link in {name}")
    print(f"{name} passed structural and local navigation checks")
