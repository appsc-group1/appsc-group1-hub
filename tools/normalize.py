"""Apply the shared site layout to every page.

Run from the repository root after adding or renaming pages:
    python3 tools/normalize.py

It also rebuilds the practice quizzes (practice/) and js/search-index.json for the search page.
It rewrites, on every .html page: the top menu, the footer and the script tag.
On topic pages it also adds breadcrumbs, a "mark as done" button and
previous/next links that follow the order of the subject roadmap.
Safe to run repeatedly.
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SUBJECTS = {
    "history": "History & Culture",
    "polity": "Polity, Governance, Law & Ethics",
    "economy": "Economy & Development",
    "geography": "Geography",
    "science": "Science, Technology & Environment",
    "aptitude": "General Aptitude",
    "essay": "General Essay",
}

NAV_LINKS = [
    ("index.html", "Home"),
    ("syllabus.html", "Syllabus"),
    ("index.html#subjects", "Subjects"),
    ("pyqs/index.html", "PYQs"),
    ("practice/index.html", "Practice"),
    ("tests/index.html", "Top 100 Tests"),
    ("current-affairs/index.html", "Current Affairs"),
    ("search.html", "Search"),
]


def rel(page_dir, target):
    return os.path.relpath(os.path.join(ROOT, target), page_dir).replace(os.sep, "/")


def nav_html(page_dir):
    links = "".join(f'<a href="{rel(page_dir, t)}">{n}</a>' for t, n in NAV_LINKS)
    return (
        '<nav><div class="nav-container">'
        f'<a class="logo" href="{rel(page_dir, "index.html")}">APPSC G1</a>'
        '<button class="nav-toggle" type="button" aria-label="Menu" aria-expanded="false">&#9776;</button>'
        f'<div class="nav-links">{links}</div></div></nav>'
    )


def footer_html(page_dir):
    return (
        '<footer><h3>APPSC Group 1 Hub</h3>'
        '<p>Free, syllabus-first preparation for APPSC Group-I. Always confirm dates and '
        'notices on the official site, '
        '<a href="https://psc.ap.gov.in" target="_blank" rel="noopener">psc.ap.gov.in</a>.</p>'
        f'<p class="footer-links"><a href="{rel(page_dir, "exam.html")}">Exam Info</a> · '
        f'<a href="{rel(page_dir, "syllabus.html")}">Syllabus</a> · '
        f'<a href="{rel(page_dir, "pyqs/index.html")}">PYQs</a> · '
        f'<a href="{rel(page_dir, "practice/index.html")}">Practice</a></p></footer>'
    )


def roadmap(subject):
    """Ordered (href-from-root, title) list from the subject page."""
    path = os.path.join(ROOT, "subjects", subject + ".html")
    if not os.path.exists(path):
        return []
    s = open(path, encoding="utf-8").read()
    out, seen = [], set()
    for href, title in re.findall(r'<a href="\.\./(topics/[^"#]+)">(.*?)</a>', s):
        if href not in seen:
            seen.add(href)
            out.append((href, re.sub(r"<[^>]+>", "", title)))
    return out


def page_title(s):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    if m:
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip()
    m = re.search(r"<title>(.*?)(\||</title>)", s, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def topic_extras(page_dir, relpath, s):
    parts = relpath.split("/")
    if len(parts) != 3 or parts[0] != "topics" or parts[1] not in SUBJECTS:
        return s
    subject = parts[1]
    title = page_title(s)
    s = re.sub(r'<div class="breadcrumbs">.*?</div>', "", s, flags=re.S)
    s = re.sub(r"<!--site:topic-tools-->.*?<!--/site:topic-tools-->", "", s, flags=re.S)
    crumbs = (
        f'<div class="breadcrumbs"><a href="{rel(page_dir, "index.html")}">Home</a> / '
        f'<a href="{rel(page_dir, "subjects/" + subject + ".html")}">{html.escape(SUBJECTS[subject])}</a> / '
        f"{html.escape(html.unescape(title))}</div>"
    )
    s = re.sub(r"<main([^>]*)>", lambda m: f"<main{m.group(1)}>" + crumbs, s, count=1)
    order = roadmap(subject)
    hrefs = [h for h, _ in order]
    prev_link = next_link = ""
    if relpath in hrefs:
        i = hrefs.index(relpath)
        if i > 0:
            h, t = order[i - 1]
            prev_link = f'<a class="pager-prev" href="{rel(page_dir, h)}">← {t}</a>'
        if i + 1 < len(order):
            h, t = order[i + 1]
            next_link = f'<a class="pager-next" href="{rel(page_dir, h)}">{t} →</a>'
    tools = (
        "<!--site:topic-tools-->"
        f'<div class="topic-tools"><button class="done-toggle" type="button" data-topic="{relpath}">Mark as done</button>'
        f'<a href="{rel(page_dir, "subjects/" + subject + ".html")}">Back to {html.escape(SUBJECTS[subject])} roadmap</a></div>'
        f'<div class="pager">{prev_link}{next_link}</div>'
        "<!--/site:topic-tools-->"
    )
    return s.replace("</main>", tools + "</main>", 1)


SITE_URL = "https://appsc-group1.github.io/appsc-group1-hub/"


def _text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def seo(relpath, s):
    """Meta description, canonical URL and Open Graph tags for search engines and link previews."""
    url = SITE_URL + ("" if relpath == "index.html" else relpath)
    s = s.replace("&amp;amp;", "&amp;")
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    title = _text(m.group(1)) if m else "APPSC Group 1 Hub"
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    if m:
        desc = html.unescape(m.group(1))
    else:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        lead = re.search(r'<div class="syllabus-line">(.*?)</div>', s, re.S) or re.search(r"<main>.*?<p[^>]*>(.*?)</p>", s, re.S)
        desc = (_text(h1.group(1)) + ". " if h1 else "") + (_text(lead.group(1)) if lead else "")
        desc = "APPSC Group-I: " + desc if "APPSC" not in desc else desc
        if len(desc) > 158:
            desc = desc[:155].rsplit(" ", 1)[0] + "..."
        s = s.replace("<title>", f'<meta name="description" content="{html.escape(desc, quote=True)}"><title>', 1)
    s = re.sub(r'<link rel="canonical"[^>]*>|<meta property="og:[^"]+" content="[^"]*">', "", s)
    og = (f'<link rel="canonical" href="{url}">'
          f'<meta property="og:type" content="website"><meta property="og:site_name" content="APPSC Group 1 Hub">'
          f'<meta property="og:title" content="{html.escape(title, quote=True)}">'
          f'<meta property="og:description" content="{html.escape(desc, quote=True)}">'
          f'<meta property="og:url" content="{url}">'
          f'<meta property="og:image" content="{SITE_URL}img/amaravati-dhyana-buddha.jpg">')
    return s.replace("</head>", og + "</head>", 1)


def build_sitemap():
    pages = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if not d.startswith(".") and d != "tools"]
        for f in fn:
            if f.endswith(".html") and not f.startswith("google"):
                rel = os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, "/")
                pages.append(rel)
    pages.sort(key=lambda r: (r != "index.html", r.count("/"), r))
    today = __import__("datetime").date.today().isoformat()
    urls = "".join(
        f"<url><loc>{SITE_URL}{'' if r == 'index.html' else r}</loc><lastmod>{today}</lastmod>"
        f"<priority>{'1.0' if r == 'index.html' else '0.8' if r.count('/') < 2 else '0.6'}</priority></url>\n"
        for r in pages)
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n")
    return len(pages)


def process(path):
    page_dir = os.path.dirname(path)
    relpath = os.path.relpath(path, ROOT).replace(os.sep, "/")
    s = open(path, encoding="utf-8").read()
    orig = s
    if re.search(r"<nav>.*?</nav>", s, re.S):
        s = re.sub(r"<nav>.*?</nav>", lambda m: nav_html(page_dir), s, count=1, flags=re.S)
    else:
        s = re.sub(r"<body([^>]*)>", lambda m: f"<body{m.group(1)}>" + nav_html(page_dir), s, count=1)
    if re.search(r"<footer>.*?</footer>", s, re.S):
        s = re.sub(r"<footer>.*?</footer>", lambda m: footer_html(page_dir), s, count=1, flags=re.S)
    else:
        s = s.replace("</body>", footer_html(page_dir) + "</body>", 1)
    s = re.sub(r'<script src="[^"]*js/script\.js"[^>]*></script>', "", s)
    s = s.replace("</body>", f'<script src="{rel(page_dir, "js/script.js")}" defer></script></body>', 1)
    s = topic_extras(page_dir, relpath, s)
    s = seo(relpath, s)
    if s != orig:
        open(path, "w", encoding="utf-8").write(s)
        return True
    return False


def build_search_index():
    import json
    entries = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if not d.startswith(".") and d != "tools"]
        for f in sorted(fn):
            if not f.endswith(".html") or f == "search.html" or f.startswith("google"):
                continue
            path = os.path.join(dp, f)
            relpath = os.path.relpath(path, ROOT).replace(os.sep, "/")
            s = open(path, encoding="utf-8").read()
            main = re.search(r"<main[^>]*>(.*)</main>", s, re.S)
            body = main.group(1) if main else s
            body = re.sub(r"<!--site:topic-tools-->.*?<!--/site:topic-tools-->", "", body, flags=re.S)
            body = re.sub(r'<div class="breadcrumbs">.*?</div>', "", body, flags=re.S)
            text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))).strip()
            parts = relpath.split("/")
            where = SUBJECTS.get(parts[1], "") if parts[0] == "topics" and len(parts) == 3 else ""
            title = html.unescape(page_title(s))
            words = []
            seen = set()
            for w in re.findall(r"[\w'-]+", text.lower()):
                if len(w) > 2 and w not in seen:
                    seen.add(w)
                    words.append(w)
            entries.append({"u": relpath, "t": title, "s": where or text[:120], "k": " ".join(words)})
    with open(os.path.join(ROOT, "js", "search-index.json"), "w", encoding="utf-8") as fh:
        json.dump(entries, fh, ensure_ascii=False, separators=(",", ":"))
    return len(entries)


def build_practice():
    """Collect the practice MCQs from topic pages into one quiz per subject."""
    os.makedirs(os.path.join(ROOT, "practice"), exist_ok=True)
    cards = []
    for subject, name in SUBJECTS.items():
        blocks = []
        for href, title in roadmap(subject):
            path = os.path.join(ROOT, href)
            if not os.path.exists(path):
                continue
            qs = re.findall(r'<div class="quiz-q".*?</p></div>', open(path, encoding="utf-8").read(), re.S)
            if qs:
                blocks.append(f'<h2><a href="../{href}">{title}</a></h2>' + "".join(qs))
        out = os.path.join(ROOT, "practice", subject + ".html")
        if not blocks:
            if os.path.exists(out):
                os.remove(out)
            continue
        n = sum(b.count('class="quiz-q"') for b in blocks)
        cards.append(f'<a class="card" href="{subject}.html"><h3>{html.escape(name)}</h3><p>{n} questions with explanations.</p></a>')
        body = (f'<div class="breadcrumbs"><a href="../index.html">Home</a> / <a href="index.html">Practice</a> / {html.escape(name)}</div>'
                f'<h1>{html.escape(name)}: practice quiz</h1>'
                '<div class="syllabus-line">These questions were written for practice from the topic notes. They are <strong>not</strong> official APPSC PYQs. '
                'Pick an option to see the answer and explanation. Your score is shown at the bottom.</div>'
                + "".join(blocks) + '<div class="quiz-score"></div>')
        open(out, "w", encoding="utf-8").write(
            '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(name)} Practice Quiz | APPSC Group 1 Hub</title><link rel="stylesheet" href="../css/style.css"></head>'
            f'<body><nav></nav><main>{body}</main><footer></footer></body></html>')
    pending = [n for k, n in SUBJECTS.items() if not os.path.exists(os.path.join(ROOT, "practice", k + ".html"))]
    body = ('<div class="breadcrumbs"><a href="../index.html">Home</a> / Practice</div><h1>Practice quizzes</h1>'
            '<div class="syllabus-line">Instant-feedback MCQs built from the topic notes, labelled as practice. For real exam questions, use the '
            '<a href="../pyqs/index.html">official papers</a>. For full-length timed tests with negative marking, try the <a href="../tests/index.html">Top 100 MCQ tests</a>.</div><div class="cards">' + "".join(cards) + "</div>"
            + (f'<p class="muted">Coming as their notes are completed: {", ".join(html.escape(p) for p in pending)}.</p>' if pending else ""))
    open(os.path.join(ROOT, "practice", "index.html"), "w", encoding="utf-8").write(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Practice Quizzes | APPSC Group 1 Hub</title><link rel="stylesheet" href="../css/style.css"></head>'
        f'<body><nav></nav><main>{body}</main><footer></footer></body></html>')


def main():
    build_practice()
    changed = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if not d.startswith(".") and d != "tools"]
        for f in fn:
            if f.endswith(".html") and not f.startswith("google"):
                changed += process(os.path.join(dp, f))
    print(f"updated {changed} pages; search index has {build_search_index()} pages; sitemap has {build_sitemap()} pages")


if __name__ == "__main__":
    main()
