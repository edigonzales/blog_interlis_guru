"""Prepare Thoth Blog's root-relative output for a GitHub Pages project URL."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

mode, site_url = sys.argv[1:3]
url = urlsplit(site_url)
if url.scheme != "https" or not url.netloc or url.query or url.fragment:
    raise SystemExit("Expected an HTTPS site URL without query or fragment")
prefix = url.path.rstrip("/")
if mode == "config":
    config = Path("thoth.properties")
    content, count = re.subn(r"(?m)^site\.baseUrl=.*$", "site.baseUrl=" + site_url.rstrip("/"), config.read_text())
    if count != 1:
        raise SystemExit("Expected one site.baseUrl")
    config.write_text(content)
    raise SystemExit
if mode != "output":
    raise SystemExit("Expected config or output")
if not prefix:
    raise SystemExit

root = Path("output")
attributes = re.compile(r"""(\b(?:href|src|action|value|data-light|data-dark|data-search-index-url)\s*=\s*["'])/(?!/)""")
css_urls = re.compile(r"""(url\(\s*["']?)/(?!/)""", re.I)
for path in root.rglob("*"):
    if path.suffix.lower() in (".html", ".css", ".xml"):
        content = path.read_text(encoding="utf-8")
        if path.suffix.lower() == ".html":
            content = attributes.sub(lambda m: m[1] + prefix + "/", content)
        if path.suffix.lower() in (".html", ".css"):
            content = css_urls.sub(lambda m: m[1] + prefix + "/", content)
        path.write_text(content, encoding="utf-8")

index = root / "assets/search-index.json"
documents = json.loads(index.read_text(encoding="utf-8"))
for document in documents:
    if document.get("url", "").startswith("/"):
        document["url"] = prefix + document["url"]
index.write_text(json.dumps(documents, ensure_ascii=False), encoding="utf-8")
search = root / "assets/search.js"
content = search.read_text(encoding="utf-8")
search.write_text(content.replace('"/assets/search-index.json"', '"' + prefix + '/assets/search-index.json"'), encoding="utf-8")
