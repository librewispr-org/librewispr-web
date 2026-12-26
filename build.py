"""Builds librewispr.org: the front page, and every guide of the application as a page of its own. Plain files, nothing loaded from elsewhere, no analytics.

APP=../librewispr-app uv run --no-project --with markdown-it-py --with fonttools --with brotli python build.py [OUTPUT]      then open OUTPUT/index.html
"""
import html
import json
import os
import re
import shutil
import sys
from fnmatch import fnmatch
from pathlib import Path

from fontTools import subset
from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("APP", HERE / "app")).resolve()  # the application's source: the guides, their pictures and the fonts are kept there
DOCS = ROOT / "docs"
SOURCE = "https://github.com/librewispr-org/librewispr-app"
BRANCH = "main"  # of the application. Also in .github/workflows/pages.yml
# Shown at the top of every page while the website is ahead of the download. Empty it with the release.
NEWS = ""  # one line above every page, when there is something that readers have to know
# GNU LibreJS, a browser add-on, only runs scripts that say like this that they are free.
LICENSE = "// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-3.0-or-later\n"
# The guides in the order of the menu. A name may stand for several files ("self-hosting-*"), and one that the application doesn't have is left out.
GROUPS = {
    "Start": ["index", "install", "coming-from-wispr-flow", "use-cases"],
    "Dictate": ["models", "learning", "editing"],
    "Record": ["recordings", "memory"],
    "Agents": ["agents", "connect"],
    "Self-host": ["self-host", "sync", "self-hosting", "self-hosting-*", "voice-server", "voice-server-*", "serve"],
    "Good to know": ["privacy", "comparison", "release-notes", "sync-protocol", "code-signing"],
}
# Two pages belong to the website. If the application gets a guide of the same name, that one counts.
OURS = {"index": "start.html", "self-host": "self-host.html"}
# Shorter names for the menu. A guide that isn't here has its title there.
SHORT = {"install": "Install", "use-cases": "Ideas", "models": "Models", "learning": "Names and words", "recordings": "Meetings and lectures", "memory": "Ask what you've said", "agents": "Terminals and agents",
         "connect": "Connect an agent", "self-host": "Overview", "sync": "Synchronization", "self-hosting": "Sync server", "serve": "Share your models", "comparison": "Compared with Wispr Flow",
         "sync-protocol": "How sync works", "code-signing": "Code signing"}
# The menu at the top of every page: where it leads, and the guides for which it is marked. "" is the front page.
HEADER = {"Features": ("index.html#features", []), "Agents": ("docs/agents.html", GROUPS["Agents"]), "Models": ("docs/models.html", ["models"]),
          "Self-host": ("docs/self-host.html", GROUPS["Self-host"]), "Docs": ("docs/index.html", ["*"])}
APP_FONTS = ROOT / "sotto/ui/fonts"  # Garamond is the application's: for its name, and for what is spoken
FONTS = {"InstrumentSans": (HERE / "fonts", "Instrument Sans", "400 700", "normal"), "JetBrainsMono": (HERE / "fonts", "JetBrains Mono", "400 700", "normal"),
         "EBGaramond-Italic": (APP_FONTS, "Garamond", "400", "italic"), "EBGaramond-Medium": (APP_FONTS, "Garamond", "500", "normal")}


def slug(text: str) -> str:
    """The same names for headings that GitHub gives them, so that links work in both places."""
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def menu() -> dict[str, list[str]]:
    """The groups, with the guides that there are."""
    there, used, groups = sorted(f.stem for f in DOCS.glob("*.md")), set(), {}
    for group, names in GROUPS.items():
        groups[group] = []
        for name in names:
            for found in [name] if name in OURS else [n for n in there if fnmatch(n, name)]:
                if found not in used:
                    groups[group].append(found)
                    used.add(found)
    return {g: names for g, names in groups.items() if names}


MENU = menu()
GUIDES = {n for names in MENU.values() for n in names}


def head(page: str, to: str, here: str = "") -> str:
    """The same header on every page. to: the way from there to the front page. here: the guide, if it is one."""
    marked = next((name for name, (_, guides) in HEADER.items() if here and any(fnmatch(here, g) for g in guides)), "")
    links = "".join(f'<a href="{to}{at}"' + (f' aria-current="{"page" if at == f"docs/{here}.html" else "true"}"' if name == marked else "") + f">{name}</a>" for name, (at, _) in HEADER.items())
    page = page.replace("{{HEADER}}", (HERE / "header.html").read_text().strip().replace("{{LINKS}}", links).replace("{{TO}}", to))
    return re.sub(r'(<header class="nav)', f'<p class="news">{NEWS}</p>\n\\1', page, count=1) if NEWS else page


def link(to: str) -> str:
    """A link in docs/ as it has to be on the website."""
    to = to.removeprefix(f"{SOURCE}/blob/main/docs/")  # the release notes are also read on GitHub
    if re.match(r"[a-z]+:|#", to):
        return to
    file, hash_, at = to.partition("#")
    if file.startswith("images/"):
        return to
    if file.endswith(".md") and "/" not in file and file[:-3] in GUIDES:
        return f"{file[:-3]}.html{hash_}{at}"
    if file == "README.md":
        return "index.html"
    target = (DOCS / file).resolve().relative_to(ROOT)
    return f"{SOURCE}/{'tree' if (ROOT / target).is_dir() else 'blob'}/{BRANCH}/{target}{hash_}{at}"


def render(text: str, above: str = "") -> tuple[str, str, list[dict]]:
    """A guide's title, its page, and its sections for the search. above: a title for a text that has none of its own, whose headings all move down by one."""
    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    tokens = md.parse(text)
    title, sections, used = "", [], {}
    if above:
        for t in tokens:
            if t.type in ("heading_open", "heading_close"):
                t.tag = f"h{int(t.tag[1]) + 1}"
        tokens = md.parse(f"# {above}") + tokens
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
                sections[-1]["text"] += " " + re.sub(r"^\[!\w+\]", "", "".join(c.content for c in t.children if c.type in ("text", "code_inline", "softbreak")).replace("\n", " "))
        elif t.type == "fence" and sections:
            sections[-1]["text"] += " " + t.content.replace("\n", " ")
    page = md.renderer.render(tokens, md.options, {})
    page = page.replace("<table>", '<div class="wide" tabindex="0"><table>').replace("</table>", "</table></div>").replace("<img ", '<img loading="lazy" ')
    page = re.sub(r"<pre>(<code class=\"language-(?:sh|ini|yaml|toml|python)\">)(.*?)</code></pre>", lambda m: "<pre>" + m[1] + re.sub(r"(?m)((?:^|\s{2,}| (?=# ))#(?!!).*)$", r'<span class="why">\1</span>', m[2]) + "</code></pre>", page, flags=re.S)
    page = re.sub(r"<blockquote>\s*<p>\[!(\w+)\]\s*(.*?)</blockquote>", lambda m: f'<aside class="note{" mind" if m[1] in ("WARNING", "CAUTION", "IMPORTANT") else ""}"><p>{m[2].strip()}</aside>', page, flags=re.S)  # as GitHub writes them
    return title, cards(led(page)), sections


def led(page: str) -> str:
    """The first sentence under the title stands by itself, in grey. If it is very short, the first two."""
    m = re.match(r"(<h1[^>]*>.*?</h1>\s*)<p>(.*?)</p>", page, re.S)
    if not m:
        return page
    cut = len(m[2])
    for end in re.finditer(r"[.!?](?:</\w+>)*\s+(?=[A-Z<`])", m[2]):
        first = m[2][:end.end()]
        if len(re.sub(r"<[^>]+>", "", first)) >= 40 and len(re.findall(r"<\w", first)) == first.count("</"):
            cut = end.end()
            break
    rest = m[2][cut:].strip()
    return f'{m[1]}<p class="lead">{m[2][:cut].strip()}</p>' + (f"\n<p>{rest}</p>" if rest else "") + page[m.end():]


def cards(page: str) -> str:
    """A list in which every point begins with a bold link becomes cards: "- **[Docker](docker.md)** One command"."""
    def turn(m: re.Match) -> str:
        points = re.findall(r'<li>\s*(?:<p>)?<strong><a href="([^"]+)">((?:(?!</a>).)*)</a></strong>[:.]?((?:(?!</?li>|<a |<ul|<p>).)*?)(?:</p>)?\s*</li>', m[0], re.S)
        if len(points) < 2 or len(points) != m[0].count("<li>"):
            return m[0]
        return '<ul class="cards">' + "".join(f'<li><a href="{to}"><b>{name}</b> {about.strip()}</a></li>' for to, name, about in points) + "</ul>"
    return re.sub(r"<ul>(?:(?!</?ul>).)*</ul>", turn, page, flags=re.S)


def ours(page: str, pages: dict[str, str]) -> str:
    """A page of the website may lead to a guide, or a part of one, that this version of the application doesn't have. The first that exists counts, and a card without any is left out."""
    def lead(m: re.Match) -> str:
        for to in m[1].split():
            file, _, at = to.partition("#")
            if (name := file.removesuffix(".html")) in GUIDES:
                return f'href="{to if at and f' id="{at}"' in pages.get(name, "") else file}"'
        return 'href=""'
    return re.sub(r'<li><a href="">.*?</li>\n?', "", re.sub(r'href="([\w\-#. ]+\.html[\w\-#. ]*)"', lead, page))


def fonts(out: Path) -> str:
    """Only the letters that are needed, which makes them a tenth of the size."""
    css = ""
    for name, (folder, family, weight, style) in FONTS.items():
        options = subset.Options(flavor="woff2", layout_features=["*"])
        font = subset.load_font(str(folder / f"{name}.ttf"), options)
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
    for f in ("hold.js", "home.js", "film.js", "menu.js", "docs.js", "home.css", "gnu.webp", "icon.svg", "mascot.webp"):
        shutil.copy(HERE / f, out / f)
    shutil.copytree(DOCS / "images", out / "docs/images")
    (out / "demo").mkdir()
    for f in (HERE / "demo").glob("call-*.web?"):
        shutil.copy(f, out / "demo" / f.name)
    for f in ("index.html", "credits.html", "javascript.html"):
        (out / f).write_text(head((HERE / f).read_text(), ""))
    (out / "404.html").write_text(head((HERE / "404.html").read_text(), "/"))  # it is shown at any address

    shell, found, titles, pages, order = (HERE / "guide.html").read_text(), [], {}, {}, [(g, n) for g, names in MENU.items() for n in names]
    for _, name in order:
        if (DOCS / f"{name}.md").exists():
            text = (DOCS / f"{name}.md").read_text()
            titles[name], pages[name], sections = render(text, "Release notes" if name == "release-notes" else "")
            found += [{"page": name, "of": titles[name], **s, "text": re.sub(r"\s+", " ", s["text"]).strip()} for s in sections]
    for name, file in OURS.items():
        if name not in pages:
            pages[name] = cards(led(ours((HERE / file).read_text(), pages)))
            titles[name] = re.search(r"<h1[^>]*>(.*?)</h1>", pages[name])[1]
            for at, title, text in re.findall(r'<h[12] id="([^"]+)">(.*?)</h[12]>(.*?)(?=<h[12] |\Z)', pages[name], re.S):
                found.append({"page": name, "of": titles[name], "at": "" if title == titles[name] else at, "title": title, "text": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()})
    short = {n: html.escape(SHORT.get(n, titles[n]) if n != "index" else "Quick start") for n in pages}
    for i, (group, name) in enumerate(order):
        page = pages[name]
        listed = "".join(f"<h2>{g}</h2><ul>" + "".join(f'<li><a href="{n}.html"{" aria-current=page" if n == name else ""}>{short[n]}</a></li>' for n in names) + "</ul>" for g, names in MENU.items())
        parts = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', page))
        beside = [("back", "Previous", order[:i][-1:]), ("on", "Next", order[i + 1:][:1])]
        turn = "".join(f'<a class="{way}" href="{n}.html"><span>{word}</span> {short[n] if n != "self-host" else "Self-host"}</a>' for way, word, there in beside for _, n in there)
        whole = head(shell, "../", name)
        for key, value in {"TITLE": html.escape(titles[name]), "MENU": listed, "PAGE": page,
                           "CRUMBS": f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Docs</a> <span aria-hidden="true">/</span> ' + (f'<a href="self-host.html">{group}</a>' if group == "Self-host" and name != "self-host" else group) + "</nav>",
                           "TURN": f'<nav class="turn" aria-label="Previous and next page">{turn}</nav>',
                           "EDIT": f"{SOURCE}/blob/{BRANCH}/docs/{name}.md" if (DOCS / f"{name}.md").exists() else f"https://github.com/librewispr-org/librewispr-web/blob/main/{OURS[name]}",
                           "PARTS": f'<nav class="parts" aria-label="On this page"><h2>On this page</h2><ul>{parts}</ul></nav>' if parts.count("<li>") > 2 else ""}.items():
            whole = whole.replace("{{" + key + "}}", value)
        (out / "docs" / f"{name}.html").write_text(whole)
    (out / "docs/search.js").write_text(f"{LICENSE}/* The text of the documentation, for its search. Copyright (C) 2026 LibreWispr contributors */\nsections = "
                                      + json.dumps(found, ensure_ascii=False, separators=(",", ":")) + "\n// @license-end\n")  # a script, because pages opened from a disk may not read files

    broken = check(out) + unfree(out)
    print("\n".join(broken) or f"{len(list(out.rglob('*.html')))} pages, {sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) / 1e6:.1f} MB, every link leads somewhere, every script is free")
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
