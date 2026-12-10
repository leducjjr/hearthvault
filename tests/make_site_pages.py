"""Build the website's readable copies of the app's Help and Mission pages and of the changelog.

GitHub pages open the GitHub app (and its sign-in screen) on phones, so the website keeps its own copies:
docs/help.html, docs/mission.html and docs/changes.html. They are made from web/index.html, web/app.js and
CHANGELOG.md; never edit them by hand. It also writes docs/sitemap.xml (from SITE_PAGES) and docs/robots.txt. Run after changing Help, Mission or the changelog:

    python tests/make_site_pages.py            (writes the pages)
    python tests/make_site_pages.py --check    (exit code 1 if they are out of date; the smoke test runs this)
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://hearthvault.org"
# Every public page of the website, for sitemap.xml. Add a new page here (the smoke test checks that every
# docs/*.html file is listed).
SITE_PAGES = ("index.html", "help.html", "mission.html", "changes.html")
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT))


def version():
    m = re.search(r'^VERSION = "([^"]+)"', (ROOT / "hearthvault.py").read_text("utf-8"), re.M)
    return m.group(1) if m else ""


def section(page, view):
    """The inside of <section id="view" hidden> ... </section> in the app's page."""
    start = page.index(f'<section id="{view}" hidden>')
    start = page.index(">", start) + 1
    return page[start:page.index("</section>", start)].strip("\n")


def site_links(body, here):
    """The app's in-page links (#/help/start, #/settings/...) made to work on the website."""
    def fix(m):
        target, text = m.group(1), m.group(2)
        if target.startswith("help/"):
            page = "" if here == "help" else "help.html"
            return f'<a href="{page}#help-{target[5:]}">{text}</a>'
        if target == "help":
            return f'<a href="help.html">{text}</a>'
        if target == "mission":
            return f'<a href="mission.html">{text}</a>'
        return f"<b>{text}</b>" if not text.startswith("<b>") else text      # Settings screens etc.: in the app only
    return re.sub(r'<a href="#/([^"]*)">(.*?)</a>', fix, body, flags=re.S)


def frame(title, description, here, body, script="", note=None):
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if key == here else ""}>{label}</a>'
        for key, href, label in (("home", "index.html", "Home"), ("help", "help.html", "Help"),
                                 ("mission", "mission.html", "Mission"), ("changes", "changes.html", "What's new"),
                                 ("install", "index.html#install", "Install")))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} - Hearthvault</title>
<meta name="description" content="{html.escape(description)}">
<link rel="icon" href="images/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="site.css">
</head>
<body>
<!-- Made by tests/make_site_pages.py from the app's own pages. Don't edit by hand. -->
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="index.html"><img src="images/logo.svg" alt="">Hearthvault</a>
    <nav aria-label="Pages">{nav}</nav>
  </div>
</header>
<main id="main" class="doc">
  <div class="wrap">
    <p class="docnote">{note or f"This is the same text as the {html.escape(title)} page inside Hearthvault "
                          f"{version()}. Links to <b>Settings</b> screens work only in the app."}</p>
{body}
  </div>
</main>
<footer>
  <div class="wrap">
    <p>Free under the <a href="https://github.com/leducjjr/hearthvault/blob/main/LICENSE">MIT license</a>.</p>
    <p>Not affiliated with Ollama or any AI company.</p>
  </div>
</footer>
{script}</body>
</html>
"""


def help_script():
    code = (ROOT / "web" / "app.js").read_text("utf-8")
    block = re.search(r"// <site-help-search>.*?\n(.*?)// </site-help-search>", code, re.S).group(1)
    helpers = re.search(r"(const \$ = .*?\n\nfunction el\(.*?\n}\n)", code, re.S).group(1)
    return f"""<script>
{helpers}
{block}
(function () {{
  var box = $('#helpSearch');
  box.addEventListener('input', drawHelpResults);
  var q = new URLSearchParams(location.search).get('q');
  if (q) {{ box.value = q; drawHelpResults(); }}
}})();
</script>
"""


def markdown(text):
    """Just enough Markdown for the changelog: headings, lists (two levels), bold, code and links."""
    def inline(t):
        t = html.escape(t, quote=False)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
        t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
        return t
    out, items, para = [], [], []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()
    for line in text.splitlines():
        if not line.strip():
            flush()
        elif m := re.match(r"(#{1,4}) (.*)", line):
            flush()
            level = min(len(m.group(1)) + 1, 4)
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
        elif m := re.match(r"\s*[-*] (.*)", line):
            if para:
                flush()
            items.append(m.group(1))
        elif items and line.startswith("  "):
            items[-1] += " " + line.strip()
        else:
            para.append(line.strip())
    flush()
    return "\n".join(out)


def pages():
    app_page = (ROOT / "web" / "index.html").read_text("utf-8")
    help_body = site_links(section(app_page, "helpView"), "help").replace("(sidebar)", "(in the app's sidebar)")
    help_body = f'<div id="helpView">\n{help_body}\n</div>'
    mission_body = site_links(section(app_page, "missionView"), "mission").replace("(sidebar)", "(in the app's sidebar)")
    changes = (ROOT / "CHANGELOG.md").read_text("utf-8")
    changes = re.sub(r"^# .*\n", "", changes, count=1)
    return {
        "help.html": frame("Help", "How to use Hearthvault, the private home AI: chats, memories, web search, the home "
                           "hub, exports and more.", "help", help_body, help_script()),
        "mission.html": frame("Mission", "What Hearthvault is for, and how it compares with a paid AI subscription.",
                              "mission", mission_body),
        "changes.html": frame("What's new", "Every Hearthvault release and what changed.", "changes",
                              "<h1>What's new</h1>\n" + markdown(changes),
                              note=f"Every change, newest first. The installed version is shown in the app beside "
                                   f"its name; this list goes up to {version()} and what's coming next."),
    }


def sitemap():
    """docs/sitemap.xml: every public page, the home page as the bare domain. No lastmod dates, so --check doesn't
    go stale every day."""
    urls = "".join(f"  <url><loc>{SITE}/{'' if page == 'index.html' else page}</loc></url>\n" for page in SITE_PAGES)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")


def robots():
    """docs/robots.txt: everything but the developer notes (docs/*.md) and the fonts folder."""
    notes = "".join(f"Disallow: /{p.name}\n" for p in sorted(DOCS.glob("*.md")))
    return f"User-agent: *\n{notes}Disallow: /fonts/\n\nSitemap: {SITE}/sitemap.xml\n"


def main():
    check = "--check" in sys.argv
    stale = []
    for name, text in {**pages(), "sitemap.xml": sitemap(), "robots.txt": robots()}.items():
        path = DOCS / name
        if check:
            if not path.exists() or path.read_text("utf-8") != text:
                stale.append(name)
        else:
            path.write_text(text, "utf-8", newline="\n")
            print("wrote", path.relative_to(ROOT))
    if stale:
        print("Out of date (run python tests/make_site_pages.py):", ", ".join(stale))
        sys.exit(1)


if __name__ == "__main__":
    main()
