"""Export pages from the configured Zensical navigation to PDF and Word."""

import argparse
import functools
import http.server
import re
import subprocess
import sys
import tempfile
import threading
import tomllib
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

import pypandoc
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
MERMAID = ROOT / "node_modules" / "mermaid" / "dist" / "mermaid.min.js"


def flatten_nav(items):
    pages = []
    for item in items:
        if isinstance(item, str):
            pages.append(item)
        elif isinstance(item, dict):
            for value in item.values():
                pages.extend(flatten_nav(value) if isinstance(value, list) else [value])
        else:
            raise ValueError(f"Unsupported navigation entry: {item!r}")
    return pages


def page_path(source):
    path = Path(source)
    if path.suffix != ".md" or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Navigation entry is not a local Markdown page: {source}")
    if not (ROOT / "docs" / path).is_file():
        raise FileNotFoundError(f"Navigation page does not exist: {source}")
    candidates = [SITE / path.with_suffix(".html")]
    if path.name != "index.md":
        candidates.insert(0, SITE / path.with_suffix("") / "index.html")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"No built page found for {source}")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", help="Top-level navigation group name (default: entire site)")
    parser.add_argument("--format", choices=("pdf", "docx", "both"), default="both")
    parser.add_argument("--list", action="store_true", help="List available navigation groups")
    args = parser.parse_args()

    with (ROOT / "zensical.toml").open("rb") as file:
        project = tomllib.load(file)["project"]
    nav = project["nav"]
    groups = {
        name: value
        for item in nav if isinstance(item, dict)
        for name, value in item.items() if isinstance(value, list)
    }
    if args.list:
        for name in groups:
            print(name)
        return
    if args.group and args.group not in groups:
        parser.error(f"Unknown group {args.group!r}; use --list to see available groups")

    sources = flatten_nav(groups[args.group] if args.group else nav)
    if not sources or len(set(sources)) != len(sources):
        raise ValueError("Selected navigation must contain at least one page, without duplicates")
    if not MERMAID.is_file():
        raise FileNotFoundError("Mermaid is not installed; run npm install")

    subprocess.run([sys.executable, "-m", "zensical", "build"], cwd=ROOT, check=True)
    pages = [page_path(source) for source in sources]
    routes = {
        "/" + path.relative_to(SITE).as_posix().removesuffix("index.html"): index
        for index, path in enumerate(pages)
    }
    if len(routes) != len(pages):
        raise ValueError("Selected navigation contains multiple entries for the same built page")

    handler = functools.partial(QuietHandler, directory=str(SITE))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = f"http://127.0.0.1:{server.server_port}"

    try:
        with tempfile.TemporaryDirectory(prefix="zensical-export-") as temp_dir:
            temp = Path(temp_dir)
            articles = []
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=2)
                def route_request(route):
                    url = route.request.url
                    if url == "https://unpkg.com/mermaid@12/dist/mermaid.min.js":
                        route.fulfill(path=str(MERMAID), content_type="application/javascript")
                    elif url.startswith((origin + "/", "data:", "file:")):
                        route.continue_()
                    else:
                        route.abort()

                page.route("**/*", route_request)
                for index, path in enumerate(pages):
                    route = "/" + path.relative_to(SITE).as_posix().removesuffix("index.html")
                    url = origin + route
                    source_html = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
                    definitions = [
                        element.get_text()
                        for element in source_html.select("article .mermaid")
                    ]
                    response = page.goto(url, wait_until="networkidle")
                    if response is None or response.status != 200:
                        raise RuntimeError(f"Could not load built page: {url}")
                    diagrams = page.locator("article .mermaid")
                    for number, definition in enumerate(definitions):
                        diagram = diagrams.first
                        diagram.evaluate(
                            """async (element, input) => {
                                const result = await window.mermaid.render(input.id, input.definition);
                                element.innerHTML = result.svg;
                            }""",
                            {"id": f"export-diagram-{index}-{number}", "definition": definition},
                        )
                        image = temp / f"diagram-{index}-{number}.png"
                        diagram.screenshot(path=str(image))
                        diagram.evaluate(
                            """(element, src) => {
                                const image = document.createElement('img');
                                image.src = src;
                                image.alt = 'Diagram';
                                element.replaceWith(image);
                            }""",
                            image.as_uri(),
                        )
                    articles.append(BeautifulSoup(page.locator("article").inner_html(), "html.parser"))

                anchor_sets = [
                    {tag["id"] for tag in article.select("[id]")}
                    for article in articles
                ]
                missing_links = set()
                for index, article in enumerate(articles):
                    for tag in article.select("[id]"):
                        tag["id"] = f"page-{index}-{tag['id']}"
                    base = origin + "/" + pages[index].relative_to(SITE).as_posix().removesuffix("index.html")
                    for image in article.select("img[src]"):
                        src = urlsplit(urljoin(base, image["src"]))
                        if src.netloc == urlsplit(origin).netloc:
                            image_path = (SITE / unquote(src.path).lstrip("/")).resolve()
                            if not image_path.is_relative_to(SITE.resolve()) or not image_path.is_file():
                                raise FileNotFoundError(f"Image not found in built site: {src.path}")
                            image["src"] = image_path.as_uri()
                        elif src.scheme != "file":
                            raise ValueError(f"Export requires a local image, not {image['src']}")
                    for link in article.select("a[href]"):
                        target = urlsplit(urljoin(base, link["href"]))
                        if target.netloc != urlsplit(origin).netloc:
                            continue
                        target_index = routes.get(target.path)
                        fragment = unquote(target.fragment)
                        if target_index is not None and (not fragment or fragment in anchor_sets[target_index]):
                            link["href"] = f"#page-{target_index}" + (f"-{fragment}" if fragment else "")
                        elif project.get("site_url"):
                            link["href"] = urljoin(project["site_url"].rstrip("/") + "/", target.path.lstrip("/"))
                            if fragment:
                                link["href"] += "#" + fragment
                        else:
                            missing_links.add(link["href"])
                            link.unwrap()
                if missing_links:
                    print(
                        "Warning: links outside the export were rendered as text; "
                        "set site_url to retain them: " + ", ".join(sorted(missing_links)),
                        file=sys.stderr,
                    )

                title = args.group or project["site_name"]
                from html import escape
                body = "\n".join(
                    f'<section id="page-{index}">{article}</section>'
                    for index, article in enumerate(articles)
                )
                document = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{escape(title)}</title>
<style>
body {{ font-family: Arial, sans-serif; color: #222; line-height: 1.5; }}
section {{ break-before: page; }} section:first-child {{ break-before: auto; }}
h1, h2, h3 {{ break-after: avoid; }} img {{ max-width: 100%; height: auto; }}
table {{ border-collapse: collapse; width: 100%; }} th, td {{ border: 1px solid #aaa; padding: 5px; text-align: left; }}
pre {{ white-space: pre-wrap; }} .admonition {{ border-left: 4px solid #7257ca; padding: 4px 12px; margin: 1em 0; }}
.admonition-title {{ font-weight: bold; }} a {{ color: #3155a3; }}
</style></head><body>{body}</body></html>"""
                html = temp / "export.html"
                html.write_text(document, encoding="utf-8")
                output = ROOT / "exports"
                output.mkdir(exist_ok=True)
                name = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "export"
                if args.format in ("docx", "both"):
                    destination = output / f"{name}.docx"
                    pypandoc.convert_file(str(html), "docx", outputfile=str(destination))
                    print(f"Created {destination}")
                if args.format in ("pdf", "both"):
                    destination = output / f"{name}.pdf"
                    page.goto(html.as_uri(), wait_until="load")
                    page.pdf(path=str(destination), format="A4", print_background=True, margin={
                        "top": "15mm", "right": "15mm", "bottom": "15mm", "left": "15mm",
                    })
                    print(f"Created {destination}")
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == "__main__":
    main()
