"""Convert the published WordPress pages (REST API JSON) into Eleventy Markdown pages.

Simple blocks (paragraphs, headings, lists, images) become Markdown.
Layout blocks (columns, buttons, covers, tables, details) stay as small, clean HTML
without WordPress classes or inline styles.

Usage: uv run --with beautifulsoup4 --with markdownify python wp2md.py <pages-full.json> <repo-dir>
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag
from markdownify import markdownify

PAGES_JSON, REPO = sys.argv[1], Path(sys.argv[2])
SRC = REPO / "src"

# slug in WordPress -> (file in src/, permalink, extra front matter)
PAGES = {
    "frontpage": ("index.md", "/", {}),
    "tap": ("tap/2026.md", "/tap/", {"serie": "tap", "anio": 2026}),
    "tap-2025": ("tap/2025.md", "/tap-2025/", {"serie": "tap", "anio": 2025}),
    "torneo-argentino-de-programacion-2": ("tap/2024.md", "/tap-2024/", {"serie": "tap", "anio": 2024}),
    "resultados-tap-2026": ("tap/resultados-2026.md", "/resultados-tap-2026/", {"serie": "tap", "anio": 2026}),
    "resultados-tap-2025": ("tap/resultados-2025.md", "/resultados-tap-2025/", {"serie": "tap", "anio": 2025}),
    "fotos-tap-2025": ("tap/fotos-2025.md", "/fotos-tap-2025/", {"serie": "tap", "anio": 2025}),
    "tap-ediciones-anteriores": ("tap/ediciones-anteriores.md", "/tap-ediciones-anteriores/", {"serie": "tap"}),
    "tc": ("tc/2026.md", "/tc/", {"serie": "tc", "anio": 2026}),
    "tc-2025": ("tc/2025.md", "/tc-2025/", {"serie": "tc", "anio": 2025}),
    "training-camp-argentina": ("tc/2024.md", "/tc-2024/", {"serie": "tc", "anio": 2024}),
    "training-camp-argentina-ediciones-anteriores": ("tc/ediciones-anteriores.md", "/training-camp-argentina-ediciones-anteriores/", {"serie": "tc"}),
    "icpc": ("icpc.md", "/icpc/", {}),
    "regional-latinoamericana": ("regional-latinoamericana.md", "/regional-latinoamericana/", {}),
    "institucional": ("institucional.md", "/institucional/", {}),
    "socios": ("socios.md", "/socios/", {}),
    "sumate": ("sumate.md", "/sumate/", {}),
    "rosario": ("rosario.md", "/rosario/", {}),
    "links-utiles": ("links-utiles.md", "/links-utiles/", {}),
    "centered-heading-with-contact-form": ("contacto.md", "/contacto/", {}),
    "seminario-de-entrenamiento-intensivo-para-olimpiadas-de-informatica": (
        "seminario-olimpiadas-de-informatica.md",
        "/seminario-de-entrenamiento-intensivo-para-olimpiadas-de-informatica/",
        {},
    ),
    "google-holiday-giving-campaign-2026": ("google-holiday-giving-campaign-2026.md", "/google-holiday-giving-campaign-2026/", {}),
}
# Old WordPress URLs that changed: served as redirect pages.
RENAMED = {
    "torneo-argentino-de-programacion-2": "/tap-2024/",
    "training-camp-argentina": "/tc-2024/",
    "centered-heading-with-contact-form": "/contacto/",
}
SLUG_TO_URL = {slug: url for slug, (_, url, _) in PAGES.items()}

UPLOAD_RE = re.compile(
    r"https?://(?:i[0-3]\.wp\.com/)?(?:www\.)?(?:aapc\.org\.ar|icpc\.com\.ar)/wp-content/uploads/([^?\"'\s#)]+)(?:\?[^\"'\s)]*)?"
)
INTERNAL_RE = re.compile(r"^https?://(?:www\.)?(?:aapc\.org\.ar|icpc\.com\.ar)(/[^?#]*)?([?#].*)?$")
uploads: set[str] = set()


def local_upload(url: str) -> str | None:
    m = UPLOAD_RE.fullmatch(url) or UPLOAD_RE.match(url)
    if not m:
        return None
    path = urllib.parse.unquote(m.group(1))
    uploads.add(path)
    return "/uploads/" + path


def rewrite_url(url: str) -> str:
    url = url.strip()
    up = local_upload(url)
    if up:
        return up
    m = INTERNAL_RE.match(url)
    if m:
        slug = (m.group(1) or "/").strip("/")
        tail = m.group(2) or ""
        if not slug:
            return "/" + tail
        return SLUG_TO_URL.get(slug, f"/{slug}/") + tail
    return url


def emoji_from_img(img: Tag) -> str | None:
    src = img.get("src", "")
    m = re.search(r"emoji[^\"]*/([0-9a-f]{4,5}(?:-[0-9a-f]{4,5})*)\.png", src)
    if m:
        return "".join(chr(int(c, 16)) for c in m.group(1).split("-"))
    return None


KEEP_ATTRS = {"id", "href", "src", "alt", "colspan", "rowspan", "open", "title", "width", "height"}


def clean(soup: BeautifulSoup) -> None:
    # Emoji images (Slack/WordPress emoji CDN) -> the character.
    for img in soup.find_all("img"):
        e = emoji_from_img(img)
        if e or "s.w.org/images/core/emoji" in img.get("src", ""):
            img.replace_with(e or img.get("alt", ""))

    # Photo galleries -> link to a Google Photos album. Small ones (sponsor logos, 2-3 pictures) stay as a grid.
    for g in [g for g in soup.find_all(class_=re.compile("gallery")) if not g.find_parent(class_=re.compile("gallery"))]:
        if len(g.find_all("img")) <= 3:
            continue
        g.replace_with(NavigableString('{% include "fotos.njk" %}'))
    for el in soup.find_all(class_=re.compile(r"wp-block-spacer")):
        el.decompose()
    for el in soup.find_all("p"):
        if not el.get_text(strip=True) and not el.find("img"):
            el.decompose()

    for el in soup.find_all(True):
        cls = " ".join(el.get("class", []))
        new_cls = []
        if "wp-block-columns" in cls:
            new_cls.append("cols")
        elif "wp-block-buttons" in cls:
            new_cls.append("buttons")
        elif "wp-block-button__link" in cls:
            new_cls.append("btn")
        elif "wp-block-cover" in cls and el.name == "div" and "__" not in cls:
            new_cls.append("cover")
        elif "wp-block-gallery" in cls or "tiled-gallery" in cls and el.find_parent(class_=re.compile("gallery")) is None:
            new_cls.append("gallery")
        elif "wp-block-file" in cls:
            new_cls.append("file")
        if "has-text-align-center" in cls or "aligncenter" in cls or "is-content-justification-center" in cls:
            new_cls.append("center")
        if el.name == "a" and el.get("href"):
            el["href"] = rewrite_url(el["href"])
        if el.name == "img":
            src = el.get("data-orig-file") or el.get("src", "")
            el["src"] = rewrite_url(src.replace("&#038;", "&"))
            # WordPress resized images with an inline style (width:225px): keep that as the display width.
            m = re.search(r"width:\s*(\d+)px", el.get("style", ""))
            el.attrs = {k: v for k, v in el.attrs.items() if k in {"src", "alt", "width", "height"}}
            if m:
                el["width"] = m.group(1)
                el.attrs.pop("height", None)
            el["loading"] = "lazy"
            continue
        el.attrs = {k: v for k, v in el.attrs.items() if k in KEEP_ATTRS}
        if new_cls:
            el["class"] = new_cls

    # Cover: background image + dim span -> <section class="cover"><img class="cover-bg">…
    for cover in soup.select("div.cover"):
        cover.name = "section"
        for span in cover.find_all("span"):
            if not span.get_text(strip=True):
                span.decompose()
        img = cover.find("img", recursive=False)
        if img:
            img["class"] = ["cover-bg"]
            img["alt"] = ""

    # Unwrap meaningless wrappers: groups, column inner containers, button wrappers.
    for _ in range(4):
        for div in soup.find_all("div"):
            if not div.get("class") and div.parent and "cols" not in (div.parent.get("class") or []):
                div.unwrap()
    for a in soup.select("a.btn"):
        a.attrs.pop("target", None)
    # Strip the <br><br> padding WordPress authors use for spacing at the end of headings.
    for h in soup.find_all(re.compile("^h[1-6]$")):
        while h.contents and getattr(h.contents[-1], "name", None) == "br":
            h.contents[-1].extract()


SIMPLE = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "hr", "blockquote"}


def html_block(el: Tag) -> str:
    # CommonMark ends an HTML block at a blank line: keep the HTML free of blank lines.
    s = str(el)
    s = re.sub(r"\n\s*\n", "\n", s)
    return s.strip()


def to_markdown(el) -> str:
    if isinstance(el, NavigableString):
        return el.strip()
    simple = el.name in SIMPLE and not el.get("class") and not el.find(["img", "table", "div", "details"])
    if el.name == "figure" and el.find("img") and not el.find("table") and not el.get("class"):
        img = el.find("img")
        cap = el.find("figcaption")
        md = f"![{img.get('alt', '')}]({img['src']})"
        if cap:
            return html_block(el)
        return md
    if simple:
        md = markdownify(str(el), heading_style="ATX", bullets="-", escape_underscores=False, escape_misc=False)
        return md.strip()
    if el.name == "table":
        return html_block(el)
    return html_block(el)


def yaml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def main() -> None:
    pages = {p["slug"]: p for p in json.load(open(PAGES_JSON))}
    for slug, (file, url, extra) in PAGES.items():
        p = pages[slug]
        soup = BeautifulSoup(p["content"]["rendered"], "html.parser")
        clean(soup)
        blocks = [to_markdown(el) for el in soup.contents]
        body = "\n\n".join(b for b in blocks if b)
        body = body.replace("&#8211;", "–")
        title = BeautifulSoup(p["title"]["rendered"], "html.parser").get_text()
        fm = {"title": title, "permalink": url, **extra}
        if soup.find("h1") or slug == "frontpage":
            fm["ocultarTitulo"] = True
        if "fotos.njk" in body:
            fm["fotos"] = ""
        front = "\n".join(f"{k}: {yaml_str(v) if isinstance(v, str) else str(v).lower() if isinstance(v, bool) else v}" for k, v in fm.items())
        out = SRC / file
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f"---\n{front}\n---\n\n{body}\n")
        print(f"{slug:45} -> src/{file}  ({len(body) // 1000} KB)")

    (SRC / "_data").mkdir(parents=True, exist_ok=True)
    (SRC / "_data" / "redirects.json").write_text(
        json.dumps([{"from": f"/{k}/", "to": v} for k, v in RENAMED.items()], indent=2, ensure_ascii=False) + "\n"
    )

    # Download every upload the pages reference (original size, not the CDN resize).
    for path in sorted(uploads):
        dest = SRC / "uploads" / path
        if dest.exists():
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        url = "https://aapc.org.ar/wp-content/uploads/" + urllib.parse.quote(path)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site migration)"})
            dest.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        except Exception as e:  # noqa: BLE001
            print("FAILED", url, e)
    print("uploads:", len(uploads))


main()
