"""Builds librewispr.org: the front page, and every guide of the application as a page of its own. Plain files, nothing loaded from elsewhere, no analytics.

APP=../librewispr-app uv run --no-project --with markdown-it-py --with fonttools --with brotli python build.py [OUTPUT]      then open OUTPUT/index.html
"""
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

from fontTools import subset
from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("APP", HERE / "app")).resolve()  # the application's source: the guides, their pictures and the fonts are kept there
DOCS = ROOT / "docs"
SOURCE = "https://github.com/librewispr-org/librewispr-app"
BRANCH = "next"  # of the application: main, as soon as 0.9 is there. Also in .github/workflows/pages.yml
# Shown at the top of every page while the website is ahead of the download. Empty it with the release.
NEWS = f'This website describes version 0.9, which is in preparation. The <a href="{SOURCE}/releases/latest">current release</a> is version 0.6, published under the previous name, Sotto.'
# GNU LibreJS, a browser add-on, only runs scripts that say like this that they are free.
LICENSE = "// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-3.0-or-later\n"
GROUPS = {
    "Start": ["install", "coming-from-wispr-flow", "use-cases"],
    "Dictate": ["models", "learning", "editing"],
    "Record": ["recordings", "memory"],
    "Agents": ["agents", "connect"],
    "Your devices": ["sync", "self-hosting", "serve"],
    "Good to know": ["privacy", "comparison", "release-notes", "sync-protocol"],
}
FONTS = {"EBGaramond-Regular": ("Garamond", 400, "normal"), "EBGaramond-Italic": ("Garamond", 400, "italic"), "EBGaramond-Medium": ("Garamond", 500, "normal"),
         "Figtree-Regular": ("Figtree", 400, "normal"), "Figtree-Medium": ("Figtree", 500, "normal"), "Figtree-SemiBold": ("Figtree", 600, "normal")}


def slug(text: str) -> str:
    """The same names for headings that GitHub gives them, so that links work in both places."""
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def with_news(page: str) -> str:
    return re.sub(r'(<header class="bar)', f'<p class="news">{NEWS}</p>\n\\1', page, count=1) if NEWS else page


def link(to: str) -> str:
    """A link in docs/ as it has to be on the website."""
    to = to.removeprefix(f"{SOURCE}/blob/main/docs/")  # the release notes are also read on GitHub
    if re.match(r"[a-z]+:|#", to):
        return to
    file, hash_, at = to.partition("#")
    if file.startswith("images/"):
        return to
    if file.endswith(".md") and "/" not in file and any(file[:-3] in names for names in GROUPS.values()):
        return f"{file[:-3]}.html{hash_}{at}"
    if file == "README.md":
        return "index.html"
    target = (DOCS / file).resolve().relative_to(ROOT)
    return f"{SOURCE}/{'tree' if (ROOT / target).is_dir() else 'blob'}/{BRANCH}/{target}{hash_}{at}"


def render(text: str) -> tuple[str, str, list[dict]]:
    """A guide's title, its page, and its sections for the search."""
    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    tokens = md.parse(text)
    title, sections, used = "", [], {}
    for i, t in enumerate(tokens):
        if t.type == "heading_open":
            words = "".join(c.content for c in tokens[i + 1].children if c.type in ("text", "code_inline"))
            name = slug(words)
            used[name] = used.get(name, -1) + 1
            name += f"-{used[name]}" if used[name] else ""
            t.attrSet("id", name)
            title = title or words
            sections.append({"at": "" if t.tag == "h1" else name, "title": words, "text": ""})
        elif t.type == "inline":
            for c in t.children:
                for a in ("href", "src"):
                    if c.attrGet(a):
                        c.attrSet(a, link(c.attrGet(a)))
            if sections and tokens[i - 1].type != "heading_open":
                sections[-1]["text"] += " " + "".join(c.content for c in t.children if c.type in ("text", "code_inline", "softbreak")).replace("\n", " ")
        elif t.type == "fence" and sections:
            sections[-1]["text"] += " " + t.content.replace("\n", " ")
    page = md.renderer.render(tokens, md.options, {})
    page = page.replace("<table>", '<div class="wide" tabindex="0"><table>').replace("</table>", "</table></div>").replace("<img ", '<img loading="lazy" ')
    return title, page, sections


def fonts(out: Path) -> str:
    """Only the letters that are needed, which makes them a tenth of the size."""
    css = ""
    for name, (family, weight, style) in FONTS.items():
        options = subset.Options(flavor="woff2", layout_features=["*"])
        font = subset.load_font(str(ROOT / f"sotto/ui/fonts/{name}.ttf"), options)
        s = subset.Subsetter(options)
        s.populate(unicodes=[*range(0x20, 0x7F), *range(0xA0, 0x180), *range(0x2010, 0x2027), 0x20AC, 0x2190, 0x2192, 0x2318, 0x2325])
        s.subset(font)
        subset.save_font(font, str(out / f"{name}.woff2"), options)
        css += f'@font-face{{font-family:"{family}";font-weight:{weight};font-style:{style};font-display:swap;src:url("{name}.woff2") format("woff2")}}\n'
    return css


def main(out: Path) -> None:
    if out.exists() and not (out / ".librewispr-site").exists():
        raise SystemExit(f"{out} is there already, and it isn't a website that this made")
    shutil.rmtree(out, ignore_errors=True)
    (out / "docs").mkdir(parents=True)
    (out / ".librewispr-site").touch()
    (out / ".nojekyll").touch()
    css = fonts(out) + (HERE / "style.css").read_text()
    (out / "style.css").write_text(css)
    for f in ("hold.js", "film.js", "docs.js"):
        shutil.copy(HERE / f, out / f)
    shutil.copytree(DOCS / "images", out / "docs/images")
    shutil.copy(HERE / "icon.svg", out / "icon.svg")
    shutil.copy(HERE / "404.html", out / "404.html")
    shutil.copy(HERE / "mascot.webp", out / "mascot.webp")
    shutil.copy(HERE / "credits.html", out / "credits.html")
    (out / "demo").mkdir()
    for f in (HERE / "demo").glob("call-*.web?"):
        shutil.copy(f, out / "demo" / f.name)
    (out / "javascript.html").write_text((HERE / "javascript.html").read_text())
    (out / "index.html").write_text(with_news((HERE / "index.html").read_text()))

    shell, found, titles, pages = (HERE / "guide.html").read_text(), [], {}, {}
    for name in ["README", *(n for names in GROUPS.values() for n in names)]:
        text = (DOCS / f"{name}.md").read_text()
        if not text.startswith("# "):
            text = f"# Release notes\n\n{text}"
        titles[name], pages[name], sections = render(text)
        found += [] if name == "README" else [{"page": name, "of": titles[name], **s, "text": re.sub(r"\s+", " ", s["text"]).strip()} for s in sections]
    for name, page in pages.items():
        menu = "".join(f"<h2>{g}</h2><ul>" + "".join(f'<li><a href="{n}.html"{" aria-current=page" if n == name else ""}>{html.escape(titles[n])}</a></li>' for n in names) + "</ul>" for g, names in GROUPS.items())
        parts = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', page))
        edit = f"{SOURCE}/blob/{BRANCH}/docs/{name}.md"
        whole = shell
        for key, value in {"TITLE": html.escape(titles[name]), "MENU": menu, "PAGE": page, "EDIT": edit, "PARTS": f'<nav class="parts" aria-label="On this page"><h2>On this page</h2><ul>{parts}</ul></nav>' if parts.count("<li>") > 2 else ""}.items():
            whole = whole.replace("{{" + key + "}}", value)
        (out / "docs" / ("index.html" if name == "README" else f"{name}.html")).write_text(with_news(whole))
    (out / "docs/search.js").write_text(f"{LICENSE}/* The text of the documentation, for its search. Copyright (C) 2026 LibreWispr contributors */\nsections = "
                                      + json.dumps(found, ensure_ascii=False, separators=(",", ":")) + "\n// @license-end\n")  # a script, because pages opened from a disk may not read files

    broken = check(out) + unfree(out)
    print("\n".join(broken) or f"{len(pages) + 1} pages, {sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) / 1e6:.1f} MB, every link leads somewhere, every script is free")
    sys.exit(bool(broken))


def unfree(out: Path) -> list[str]:
    """Scripts that don't say that they are free, that come from another server, or that stand in a page."""
    bad = [f"{f.relative_to(out)}: no license" for f in out.rglob("*.js") if not f.read_text().startswith(LICENSE) or not f.read_text().endswith("// @license-end\n")]
    listed = (out / "javascript.html").read_text()
    bad += [f"{f.relative_to(out)}: not in javascript.html" for f in out.rglob("*.js") if f'href="{f.relative_to(out).as_posix()}"' not in listed]
    for f in out.rglob("*.html"):
        for tag, inside in re.findall(r"(<script[^>]*>)(.*?)</script>", f.read_text(), re.S):
            if inside.strip() or not re.search(r'src="(\.\./)?\w+\.js"', tag):
                bad.append(f"{f.relative_to(out)}: {tag}")
        if re.search(r"<[^>]+\son(click|load|error|input|key\w+)=", f.read_text()):
            bad.append(f"{f.relative_to(out)}: a script in an attribute")
    return bad


def check(out: Path) -> list[str]:
    """Links and pictures inside the website that lead nowhere."""
    bad = []
    ids = {f: set(re.findall(r'\bid="([^"]+)"', f.read_text())) for f in out.rglob("*.html")}
    for f in ids:
        for to in re.findall(r'\b(?:href|src|srcset|poster)="([^"]+)"', f.read_text()):
            if re.match(r"[a-z]+:", to):
                continue
            file, _, at = html.unescape(to).partition("#")
            target = (out / file[1:] if file.startswith("/") else f.parent / file).resolve() if file else f
            target = target / "index.html" if target.is_dir() else target
            if not target.exists() or at and target.suffix == ".html" and at not in ids[target]:
                bad.append(f"{f.relative_to(out)}: {to}")
    return bad


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "build"))
