"""Build the Top 100 mock tests (tests/*.html) from tools/mock/<subject>.txt.

Question format (blank line between questions):
  ## Topic                 sets the topic label for the questions that follow
  ? Question stem
  . Statement 1            optional numbered statements
  ~ Which of the above...  optional line after the statements
  a) option  b) option  c) option  d) option   (one per line)
  = c                      correct option
  > Explanation (3-4 lines)
  a: why a is wrong        one line for each of the three wrong options
Run: python3 tools/mock_build.py, then python3 tools/normalize.py
"""
import hashlib, html, json, os, random, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBJECTS = [
    ("history", "History & Culture", "Ancient, medieval and modern India, Andhra history and culture, art and heritage"),
    ("polity", "Polity, Governance & Ethics", "Constitution, Parliament, judiciary, federalism, local government, rights bodies, governance"),
    ("economy", "Economy & Development", "Growth, planning, banking, budget, taxes, agriculture, industry, AP economy, schemes"),
    ("geography", "Geography", "Physical, Indian and AP geography, climate, rivers, soils, resources, environment"),
    ("science", "Science & Technology", "Space, defence, biotech, health, ICT, energy, environment and disaster management"),
    ("aptitude", "Mental Ability", "Number series, coding, ratios, percentages, time and work, data sufficiency, reasoning"),
]


def parse(path):
    qs, cur, topic = [], None, ""
    def close():
        if cur:
            qs.append(cur)
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.rstrip("\n")
        s = line.strip()
        if not s:
            close(); cur = None; continue
        if s.startswith("## "):
            close(); cur = None; topic = s[3:].strip(); continue
        if s.startswith("? "):
            close(); cur = {"topic": topic, "q": s[2:].strip(), "items": [], "tail": "", "o": [None] * 4, "k": None, "e": "", "w": [""] * 4, "line": n}
            continue
        if cur is None:
            raise SystemExit(f"{path}:{n}: text outside a question: {s[:60]}")
        m = re.match(r"([abcd])\)\s*(.+)", s)
        if m:
            cur["o"]["abcd".index(m.group(1))] = m.group(2).strip(); continue
        m = re.match(r"([abcd]):\s*(.+)", s)
        if m:
            cur["w"]["abcd".index(m.group(1))] = m.group(2).strip(); continue
        if s.startswith(". "): cur["items"].append(s[2:].strip()); continue
        if s.startswith("~ "): cur["tail"] = s[2:].strip(); continue
        if s.startswith("= "): cur["k"] = "abcd".index(s[2:].strip()); continue
        if s.startswith("> "): cur["e"] = (cur["e"] + " " + s[2:].strip()).strip(); continue
        if cur["e"]:
            cur["e"] += " " + s; continue
        raise SystemExit(f"{path}:{n}: cannot read line: {s[:60]}")
    close()
    for q in qs:
        where = f"{path}:{q['line']}"
        assert all(q["o"]), f"{where}: needs 4 options"
        assert q["k"] is not None, f"{where}: no answer"
        assert q["e"], f"{where}: no explanation"
        for j in range(4):
            if j != q["k"]:
                assert q["w"][j], f"{where}: no reason why option {'abcd'[j]} is wrong"
        assert len(set(q["o"])) == 4, f"{where}: duplicate options"
        del q["line"]
        # Shuffle options so the right answer is spread across A-D (fixed seed per question),
        # except where an option refers to other options ("Both a and c", "None of these").
        if not any(re.match(r"(both|none|all of|neither)\b", o, re.I) for o in q["o"]):
            rnd = random.Random(hashlib.md5(q["q"].encode()).hexdigest())
            order = list(range(4)); rnd.shuffle(order)
            q["o"] = [q["o"][j] for j in order]
            q["w"] = [q["w"][j] for j in order]
            q["k"] = order.index(q["k"])
    return qs


def page(title, body, extra=""):
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)} | APPSC Group 1 Hub</title><link rel="stylesheet" href="../css/style.css"></head>'
            f'<body><nav></nav><main>{body}</main><footer></footer>{extra}</body></html>')


def main():
    os.makedirs(os.path.join(ROOT, "tests"), exist_ok=True)
    cards = []
    for sid, name, scope in SUBJECTS:
        src = os.path.join(ROOT, "tools", "mock", sid + ".txt")
        if not os.path.exists(src):
            continue
        qs = parse(src)
        data = json.dumps({"id": sid + "-v2", "questions": qs}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        body = (f'<div class="breadcrumbs"><a href="../index.html">Home</a> / <a href="index.html">Top 100 Tests</a> / {html.escape(name)}</div>'
                f'<h1>{html.escape(name)}: Top {len(qs)} MCQ test</h1>'
                f'<div class="syllabus-line">{html.escape(scope)}. APPSC Group-I Prelims level. These are <strong>practice questions written for this site</strong>, '
                'not official APPSC PYQs. For real exam questions, see the <a href="../pyqs/index.html">official papers</a>.</div>'
                '<div id="mock" class="mock"><noscript>This test needs JavaScript.</noscript></div>')
        extra = f'<script>window.MOCK={data};</script><script src="../js/mock.js" defer></script>'
        open(os.path.join(ROOT, "tests", sid + ".html"), "w", encoding="utf-8").write(page(f"{name} Top 100 MCQ Test", body, extra))
        cards.append(f'<a class="card" href="{sid}.html"><h3>{html.escape(name)}</h3><p>{len(qs)} questions · {len(qs)} minutes · {html.escape(scope)}.</p></a>')
        print(sid, len(qs))
    body = ('<div class="breadcrumbs"><a href="../index.html">Home</a> / Top 100 Tests</div><h1>Top 100 MCQ tests</h1>'
            '<div class="syllabus-line">One full-length test for each Prelims subject: 100 questions at APPSC Group-I level, a timer, '
            '<strong>+1 / &minus;1/3 marking</strong>, and after you submit, a 3-4 line explanation plus why each of the other three options is wrong. '
            'These are practice questions written for this site, not official PYQs.</div>'
            '<div class="cards">' + "".join(cards) + '</div>'
            '<p class="muted">Tip: take one test under exam conditions, then spend twice as long on the review as on the test.</p>')
    open(os.path.join(ROOT, "tests", "index.html"), "w", encoding="utf-8").write(page("Top 100 MCQ Tests", body))


if __name__ == "__main__":
    main()
