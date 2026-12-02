"""Builds the WedgeVault site into ./docs (the folder GitHub Pages serves).

Run:  py -3 build.py      (or double-click "Preview site.bat")
See HOW-TO-UPDATE.txt for what each file and folder is for.
"""
import html
import pathlib
import re
import shutil
from urllib.parse import quote

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"
# Set to "wedgevault.com" once Porkbun points at GitHub. While it is "", the site
# lives at https://wedgevault.github.io/ instead.
DOMAIN = ""
COMMENT_META = re.compile(r"<!--\s*([\w ]+?):\s*(.*?)\s*-->\s*")


def fields(block):
    """'key: value' lines -> list of (key, value). Lines starting with # are notes."""
    out = []
    for line in block.splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            key, value = line.split(":", 1)
            out.append((key.strip().lower(), value.strip()))
    return out


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)


def text_to_html(body):
    """Plain writing -> HTML. Blank line = new paragraph, '# ' = heading, '- ' = bullet."""
    out = []
    for block in re.split(r"\n\s*\n", body.strip()):
        lines = [l.strip() for l in block.strip().splitlines()]
        if not lines or not lines[0]:
            continue
        if lines[0].startswith("# "):
            out.append("<h3>%s</h3>" % inline(lines[0][2:]))
            lines = lines[1:]
            if not lines:
                continue
        if all(l.startswith("- ") for l in lines):
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % inline(l[2:]) for l in lines))
        else:
            out.append("<p>%s</p>" % inline(" ".join(lines)))
    return "\n".join(out)


def load_txt(path):
    head, _, body = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").partition("\n\n")
    return dict(fields(head)), text_to_html(body)


def load_html(path):
    text = path.read_text(encoding="utf-8-sig")
    meta = {k.strip().lower(): v for k, v in COMMENT_META.findall(text)}
    return meta, COMMENT_META.sub("", text)


def panel(title, inner):
    return '<div class="panel"><h2 class="bar">%s</h2><div class="pad post">%s</div></div>' % (
        html.escape(title, quote=False), inner)


def project_table():
    blocks = re.split(r"\n\s*\n", (ROOT / "projects.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n"))
    rows = ""
    for block in blocks:
        p = dict(fields(block))
        if "name" not in p:
            continue
        name = html.escape(p["name"], quote=False)
        title = '<a class="topic" href="%s">%s</a>' % (p["link"], name) if p.get("link") else "<b>%s</b>" % name
        status = p.get("status", "Soon")
        pill = "pill" if status.lower() == "released" else "pill soon"
        rows += (
            '<tr><td class="ico"><span class="folder"></span></td>'
            '<td>%s<br><span class="small">%s</span></td>'
            '<td class="c"><span class="%s">%s</span></td>'
            '<td class="c small">%s</td><td class="c small">%s</td></tr>'
            % (title, inline(p.get("about", "")), pill, html.escape(status),
               html.escape(p.get("version", "-")), html.escape(p.get("runs on", "-")))
        )
    return ('<table class="board"><tr><th colspan="2">Project</th><th class="c">Status</th>'
            '<th class="c">Version</th><th class="c">Runs on</th></tr>%s</table>' % rows)


IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
GALLERY_TAG = re.compile(r"(?:<p>)?\{\{gallery:\s*([\w -]+?)\s*\}\}(?:</p>)?")


def gallery(match):
    """{{gallery: name}} -> a bar of thumbnails from the folder gallery/name. Empty folder = nothing shown."""
    name = match.group(1)
    folder = ROOT / "gallery" / name
    if not folder.is_dir():
        return ""
    links = ""
    for f in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if f.suffix.lower() not in IMAGE_TYPES:
            continue
        caption = re.sub(r"^[\d\s._-]+", "", f.stem).replace("-", " ").replace("_", " ").strip().capitalize()
        caption = html.escape(caption or f.stem)
        url = "/gallery/%s/%s" % (quote(name), quote(f.name))
        links += '<a href="%s" title="%s"><img src="%s" alt="%s" loading="lazy"></a>' % (url, caption, url, caption)
    if not links:
        return ""
    return ('<div class="panel"><h2 class="bar">Screenshots</h2><div class="thumbs">%s</div>'
            '<p class="small c thumbhint">Click a picture to see it full size.</p></div>' % links)


def post_table(posts):
    rows = "".join(
        '<tr><td class="ico"><span class="folder"></span></td>'
        '<td><a class="topic" href="%s">%s</a><br><span class="small">%s</span></td>'
        '<td class="c small">%s</td></tr>'
        % (p["url"], html.escape(p["title"], quote=False), inline(p.get("summary", "")), p["date"])
        for p in posts
    )
    return '<table class="board"><tr><th colspan="2">Topic</th><th class="c">Posted</th></tr>%s</table>' % rows


def main():
    settings = fields((ROOT / "settings.txt").read_text(encoding="utf-8-sig"))
    one = dict(settings)
    ticker = " &nbsp;+++&nbsp; ".join(inline(v) for k, v in settings if k == "ticker") + " &nbsp;+++&nbsp; "
    badges = ""
    for i, (k, v) in enumerate([s for s in settings if s[0] == "badge"]):
        top, _, bottom = v.partition("|")
        badges += '<span class="b88 b%d">%s<br><b>%s</b></span>' % (
            i % 6 + 1, html.escape(top.strip()), html.escape(bottom.strip()))
    layout = (ROOT / "layout.html").read_text(encoding="utf-8")
    for key, value in {
        "tagline": inline(one.get("tagline", "")),
        "working_on": inline(one.get("working on", "")),
        "latest_name": inline(one.get("latest name", "")),
        "latest_about": inline(one.get("latest about", "")),
        "latest_link": one.get("latest link", "/projects/"),
        "ticker": ticker,
        "badges": badges,
    }.items():
        layout = layout.replace("{{%s}}" % key, value)

    def render(meta, content, path):
        page = layout
        for key in ("home", "projects", "soapbox", "about", "links"):
            page = page.replace("{{on_%s}}" % key, "on" if key == meta.get("menu", "") else "")
        page = page.replace("{{title}}", html.escape(meta.get("title", "WedgeVault"), quote=False))
        page = page.replace("{{description}}", html.escape(
            meta.get("summary", "WedgeVault: free software you actually own.")))
        return page.replace("{{path}}", path).replace("{{content}}", content)

    def write(path, page):
        target = OUT / path / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page, encoding="utf-8", newline="\n")

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    if DOMAIN:
        (OUT / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8", newline="\n")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if (ROOT / "gallery").is_dir():
        for f in (ROOT / "gallery").rglob("*"):
            if f.is_file() and f.suffix.lower() in IMAGE_TYPES:
                target = OUT / "gallery" / f.relative_to(ROOT / "gallery")
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, target)

    # Soapbox posts: posts/YYYY-MM-DD-some-name.txt, newest first
    posts = []
    for f in sorted((ROOT / "posts").glob("*.txt"), reverse=True):
        meta, body = load_txt(f)
        date, slug = f.stem[:10], f.stem[11:]
        meta.setdefault("title", slug.replace("-", " ").capitalize())
        meta.update(menu="soapbox", date=date, url="/soapbox/%s/" % slug)
        posts.append(meta)
        article = panel(meta["title"], '<p class="byline">Posted %s by <b>WedgeVault</b></p>%s'
                        '<p class="back"><a href="/soapbox/">&laquo; Back to the Soapbox</a></p>' % (date, body))
        write("soapbox/" + slug, render(meta, article, "soapbox/%s/" % slug))

    # Pages: pages/*.txt (plain writing) and pages/*.html (hand-built layouts)
    count = 0
    for f in sorted((ROOT / "pages").iterdir()):
        if f.suffix == ".txt":
            meta, body = load_txt(f)
            content = panel(meta.get("heading", meta.get("title", "")), body)
        elif f.suffix == ".html":
            meta, content = load_html(f)
        else:
            continue
        content = content.replace("{{post_table}}", post_table(posts)).replace("{{project_table}}", project_table())
        content = GALLERY_TAG.sub(gallery, content)
        path = meta.get("address", "").strip("/")
        write(path, render(meta, content, path + "/" if path else ""))
        count += 1

    print("Built %d pages and %d Soapbox posts." % (count, len(posts)))


if __name__ == "__main__":
    main()
