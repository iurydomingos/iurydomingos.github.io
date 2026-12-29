#!/usr/bin/env python3
"""Lista de preprints: new | revise | build.  Só usa a biblioteca padrão do Python."""
import argparse, hashlib, html, itertools, json, re, shutil, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPERS = ROOT / "papers"
S = json.loads((ROOT / "site.json").read_text("utf-8"))
A = S["archive"]
SHOW = S.get("show_archive", True)   # false em site.json esconde a aba e as paginas do arquivo
PG = json.loads((ROOT / "pages.json").read_text("utf-8"))
esc = lambda x: html.escape(str(x), quote=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
load = lambda p: json.loads(p.read_text("utf-8"))
save = lambda p, m: p.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", "utf-8")
MARK = {True: "✓ yes", False: "✗ no", None: "– not stated"}

def new(a):
    pdf = Path(a.pdf)
    assert pdf.read_bytes()[:4] == b"%PDF", "o arquivo não é um PDF"
    t = now(); ym = t[2:4] + t[5:7]
    n = max([int(p.name[5:]) for p in PAPERS.glob(ym + ".*")], default=0) + 1
    d = PAPERS / f"{ym}.{n:04d}"; d.mkdir(parents=True)
    shutil.copy(pdf, d / "v1.pdf")
    save(d / "meta.json", {
        "title": a.title, "authors": a.authors, "temporary_authorship": a.temporary,
        "abstract": "", "comments": "", "subjects": a.subject, "type": a.type,
        "machine_verified": None, "human_verified": None, "stars": 0,
        "links": {}, "withdrawn": "",
        "versions": [{"date": t, "sha256": sha(pdf), "pages": a.pages}]})
    print(f"{A}:{d.name} criado. Complete {d/'meta.json'}")

def revise(a):
    d = PAPERS / a.id; m = load(d / "meta.json"); v = len(m["versions"]) + 1
    shutil.copy(a.pdf, d / f"v{v}.pdf")
    m["versions"].append({"date": now(), "sha256": sha(Path(a.pdf)), "pages": a.pages})
    save(d / "meta.json", m); print(f"{A}:{a.id}v{v} criado")

def read_all(base):
    out, err, last = [], [], {}
    for d in sorted(p for p in base.iterdir() if p.is_dir()) if base.exists() else []:
        if not re.fullmatch(r"\d{4}\.\d{4}", d.name): err.append(f"{d.name}: identificador inválido"); continue
        m = load(d / "meta.json"); m["id"] = d.name; ym, n = d.name.split(".")
        if int(n) != last.get(ym, 0) + 1: err.append(f"{d.name}: falta um número antes deste. Nunca apague um artigo; use 'withdrawn'")
        last[ym] = int(n)
        for k in ("title", "authors", "abstract", "subjects", "versions"):
            if not m.get(k): err.append(f"{d.name}: campo '{k}' vazio")
        if m.get("type") not in TYPES: err.append(f"{d.name}: 'type' deve ser um de: {', '.join(TYPES)}")
        for i, v in enumerate(m["versions"], 1):
            p = d / f"v{i}.pdf"
            if not p.exists(): err.append(f"{d.name}: falta v{i}.pdf")
            elif sha(p) != v["sha256"]: err.append(f"{d.name}: v{i}.pdf foi alterado depois de postado. Crie uma nova versão com 'revise'")
        if m["versions"] and m["versions"][0]["date"][2:7].replace("-", "") != ym: err.append(f"{d.name}: a data da v1 não corresponde ao identificador")
        m["dir"] = d; out.append(m)
    if err: sys.exit("ERROS:\n- " + "\n- ".join(err))
    return sorted(out, key=lambda m: m["id"], reverse=True)

def page(title, cur, body, up="", math=False, js="", here=None):
    here = "" if cur == "index.html" else (here or cur)
    tabs = [("index.html", "Home"), ("publications.html", "Publications")] + ([(f"{A}.html", A)] if SHOW else []) + [(f"{k}.html", v.get("tab", v["title"])) for k, v in PG.items() if not v.get("research")] + [("search.html", "Search")]
    # angulo na familia associada: 90 (catenoide) na primeira aba, 0 (helicoide) na ultima
    pos = [u for u, _ in tabs].index(cur) if cur in dict(tabs) else 1
    angle = round(90 * (1 - pos / (len(tabs) - 1)), 2)
    nav = "".join(f'<a href="{up}{u}"{" aria-current=page" if u == cur else ""}>{esc(l)}</a>' for u, l in tabs)
    res = [("collaborators.html", "Collaborators")] + [(f"{k}.html", v["title"]) for k, v in PG.items() if v.get("research")]
    cv = S["contact"].get("CV", "").rpartition("|")[2]
    nav += f'<a class="cv" href="{up}{esc(cv)}">CV (PDF)</a>' if cv.startswith("files/") else ""
    sub = "".join(f'<a href="{up}{u}"{" aria-current=page" if u == cur else ""}>{esc(l)}</a>' for u, l in res)
    sub = f'<details class="res"{" open" if cur in dict(res) else ""}><summary>Research</summary><div>{sub}</div></details>'
    k = up + "static/katex/"
    mj = (f'<link rel="stylesheet" href="{k}katex.min.css"><script defer src="{k}katex.min.js"></script>'
          f'<script defer src="{k}contrib/auto-render.min.js" onload="renderMathInElement(document.body,'
          "{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}]})\"></script>") if math else ""
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<link rel="canonical" href="{S["url"]}/{here}">
<link rel="stylesheet" href="{up}static/style.css">{mj}</head>
<body><header class="band"><canvas id="surface" data-angle="{angle}" aria-hidden="true"></canvas><script src="{up}static/surface.js"></script><div class="wrap">
<div class="id"><a class="name" href="{up}index.html">{esc(S["name"])}</a><p class="aff">{esc(S["affiliation"]).replace(chr(10), "<br>")}</p></div></div></header>
<div class="menu"><div class="wrap"><nav>{nav}</nav>{sub}</div></div>
<div class="wrap"><main>{body}</main><footer>© {datetime.now().year} {esc(S["name"])}. All rights reserved.</footer></div>{js}</body></html>'''

def pub(p):
    L = []
    if p.get("doi"): L.append(f'<a href="https://doi.org/{esc(p["doi"])}">doi</a>')
    if p.get("arxiv"): L.append(f'<a href="https://arxiv.org/abs/{p["arxiv"]}">arXiv:{p["arxiv"]}</a>')
    if p.get("status"): L.append(esc(p["status"]))
    j = f'<i>{esc(p["journal"])}</i>. ' if p.get("journal") else ""
    return f'<li><b>{esc(p["title"])}</b><br>{esc(p["authors"])}<br>{j}{" · ".join(L)}</li>'

star = lambda m: " " + "★" * m["stars"] if m.get("stars") else ""
def authors(m, up=""):
    return esc(m["authors"]) + (f'<a href="{up}{A}.html#authorship" title="Temporary authorship">*</a>' if m.get("temporary_authorship") else "")

def entry(m):
    v = len(m["versions"]); u = f'abs/{m["id"]}/index.html'
    pdf = "" if m.get("withdrawn") else f', <a href="pdf/{m["id"]}v{v}.pdf">pdf</a>'
    return f'''<article class="e" data-month="{m["id"][:4]}" data-subjects="{esc("|".join(m["subjects"]))}" data-type="{esc(m["type"])}" data-human="{ {True:"yes",False:"no",None:"unstated"}[m.get("human_verified")] }" data-stars="{m.get("stars",0)}">
<p><a href="{u}">{A}:{m["id"]}</a> [<a href="{u}">abs</a>{pdf}]{" <b>Withdrawn</b>" if m.get("withdrawn") else ""}</p>
<p class="t">{esc(m["title"])}{star(m)}</p><p>{authors(m)}</p>
{f'<p><span class="k">Comments:</span> {esc(m["comments"])}</p>' if m.get("comments") else ""}
<p><span class="k">Type:</span> {esc(m["type"])} &nbsp; <span class="k">Subjects:</span> {esc("; ".join(m["subjects"]))}</p>
<p><span class="k">Machine-verified:</span> {MARK[m.get("machine_verified")]} &nbsp; <span class="k">Human-verified:</span> {MARK[m.get("human_verified")]}</p></article>'''

TYPES = {
    "Preprint": "a research paper, before or during peer review.",
    "Note": "a short text with a remark, an example, a computation or a partial result.",
    "Lecture notes": "material from courses, mini-courses and seminars.",
    "Expository": "an introduction to or survey of known results.",
    "Other": "slides, translations, problem lists and similar material."}

RULES = f'''<p class="lead">{A} is my personal archive of mathematical writing. It collects preprints, research notes, lecture notes, expository texts and other material that I want to keep public and easy to cite. Each one has a permanent identifier and a page of its own.</p>
<h2 class="day" id="identifiers">Identifiers</h2>
<p>Each text has a permanent identifier of the form <b>{A}:YYMM.NNNN</b>. YYMM is the year and month in which the text was first posted, and NNNN is its order among the texts first posted in that month. For example, {A}:2612.0001 is the first text posted in December 2026, and {A}:2701.0003 is the third one posted in January 2027. The count starts again at 0001 every month.</p>
<p>A later version keeps the identifier and adds a suffix: {A}:2612.0001v2 is the second version of that text. Its abstract page is always {S["url"].split("//")[1]}/abs/YYMM.NNNN/.</p>
<h2 class="day" id="types">Types</h2>
<dl class="types">{"".join(f"<dt>{esc(k)}</dt><dd>{esc(v[0].upper() + v[1:])}</dd>" for k, v in TYPES.items())}</dl>
<details id="rules"><summary>Rules of {A}</summary>
<p><b>Permanence.</b> Identifiers are never reused, and papers are never deleted. A paper with a fatal error is marked as withdrawn and its page stays online. Months follow UTC.</p>
<p><b>Versions.</b> A posted PDF is never replaced. Changes appear as v2, v3 and so on. The abstract page gives the date and the SHA-256 hash of every version.</p>
<p id="verification"><b>Verification.</b> <i>Machine-verified</i>: AI systems have checked the proof. This is not formal verification. <i>Human-verified</i>: a person has checked the whole proof. ✓ means done, ✗ means not done, and – means not stated. Please check any result yourself before relying on it or citing it.</p>
<p id="authorship"><b>Asterisk after the authors.</b> The author list is provisional and serves for citation until the final version. Collaboration on checking, understanding, rewriting or formalizing these papers is welcome. A formalization must be faithful to the paper.</p>
<p><b>Stars.</b> From ★ to ★★★, they show how much I like a paper. They say nothing about its importance or correctness.</p>
<p><b>Comments.</b> If you find an error or a badly written passage, please write to me and point to the exact place.</p></details>'''

def book(short):
    """Destaque do livro (book.json). Na pagina inicial aparece so o primeiro paragrafo."""
    k = load(ROOT / "book.json")
    pic = f'<img class="cover" src="{esc(k["image"])}" width="560" height="805" alt="Cover of the book {esc(k["title"])}">' if k.get("image") else ""
    return (f'<section class="book">{pic}<div><h3>{esc(k["title"])}</h3><p class="by">{esc(k["authors"])}<br><i>{esc(k["series"])}</i></p>'
        + "".join(f"<p>{esc(q)}</p>" for q in (k["text"][:1] if short else k["text"]))
        + "<p>" + " &nbsp; ".join(f'<a href="{esc(u)}">{esc(t)}</a>' for t, u in k["links"]) + "</p></div></section>")

def listing(items, k, where, idx):
    b = ""
    for i in items:
        n = f'<a href="{esc(i[2])}">{esc(i[0])}</a>' if len(i) > 2 else f"<b>{esc(i[0])}</b>"
        b += f"<li>{n}<br>{esc(i[1])}</li>"; idx.append((i[0], i[1] + " · " + where, f"{k}.html"))
    return f'<ul class="pubs">{b}</ul>' if b else ""

def people(ps, k, idx):
    """Cartoes de alunos. Sem o arquivo da foto, aparece um espaco com as iniciais."""
    b = ""
    for p in ps:
        w = [n for n in p["name"].split() if n[0].isupper()]
        pic = f'<img src="{esc(p["photo"])}" alt="{esc(p["name"])}">' if p.get("photo") and (ROOT / p["photo"]).exists() else f'<span class="ph" aria-hidden="true">{esc(w[0][0] + w[1][0])}</span>'
        b += f'<li>{pic}<div><b>{esc(p["name"])}</b><br><i>{esc(p["project"])}</i><small>{esc(p["detail"])}</small></div></li>'
        idx.append((p["name"], p["project"] + " · " + p["detail"], f"{k}.html"))
    return f'<ul class="people">{b}</ul>' if b else ""

def build(a):
    out = Path(a.out).resolve()
    ms = read_all(Path(a.papers)) if SHOW else []
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True); shutil.copytree(ROOT / "static", out / "static"); (out / "pdf").mkdir()
    if (ROOT / "files").exists(): shutil.copytree(ROOT / "files", out / "files")
    pubs = load(ROOT / "publications.json")
    def link(v):
        t, _, u = v.rpartition("|")
        return f'<a href="{esc(u)}">{esc(t or u)}</a>' if re.match("https?://|files/", u) else esc(v)
    c = "".join(f"<dt>{esc(k)}</dt><dd>{link(v)}</dd>" for k, v in S["contact"].items() if v)
    pre, art = [p for p in pubs if not p.get("journal")], [p for p in pubs if p.get("journal")]
    latest = "".join(f'<li><a href="abs/{m["id"]}/index.html">{esc(m["title"])}</a><br>{A}:{m["id"]}</li>' for m in ms[:5])
    (out / "index.html").write_text(page(S["name"], "index.html",
        f'<div class="intro"><div class="bio">{"".join(f"<p>{esc(b)}</p>" for b in S["bio"])}<!--papers--></div><aside><img src="static/img/iury.jpg" width="330" height="330" alt="Portrait of {esc(S["name"])}"><dl class="contact">{c}</dl></aside></div><!--cut--><h2>New book</h2>' + book(True) + '<h2>Recent papers</h2><ul class="pubs">'
        + "".join(map(pub, (pre + art)[:6])) + '</ul><p><a href="publications.html">All publications</a></p>'
        + (f'<h2>{A}</h2><ul class="pubs">{latest}</ul><p><a href="{A}.html">All entries</a></p>' if ms else ""), math=bool(ms)), "utf-8")
    h = (out / "index.html").read_text("utf-8"); a, b = h.split("<!--cut-->"); i = b.index("</main>")
    (out / "index.html").write_text(a.replace("<!--papers-->", b[:i]) + b[i:], "utf-8")
    (out / "publications.html").write_text(page("Publications — " + S["name"], "publications.html",
        "<h1>Publications</h1><h2>Book</h2>" + book(False) + "<h2>Preprints</h2><ol class='pubs'>" + "".join(map(pub, pre)) + "</ol><h2>Published papers</h2><ol class='pubs'>" + "".join(map(pub, art)) + "</ol>"), "utf-8")
    idx = [(p["title"], p["authors"] + ". " + (p.get("journal") or p.get("status") or str(p["year"])), "publications.html") for p in pubs]
    k = load(ROOT / "book.json"); idx.insert(0, (k["title"], k["authors"] + ". " + k["series"] + " (book)", "publications.html"))
    idx += [(m["title"], f'{A}:{m["id"]} {m["authors"]} {m["abstract"]}', f'abs/{m["id"]}/index.html') for m in ms]
    for k, v in PG.items():
        b = f'<h1>{esc(v["title"])}</h1>' + (f'<p>{esc(v["intro"])}</p>' if v.get("intro") else "")
        for h, items, *more in v["sections"]:
            x = more[0] if more else {}
            if not items and not x: continue
            b += f"<h2>{esc(h)}</h2>" if h else ""
            if x.get("text"):
                pic = f'<img src="{esc(x["image"])}" alt="{esc(x.get("alt", ""))}">' if x.get("image") else ""
                b += f'<div class="feature">{pic}<div>' + "".join(f"<p>{esc(q)}</p>" for q in x["text"]) + "</div></div>"
                idx.append((h, " ".join(x["text"]), f"{k}.html"))
            b += listing(items, k, v["title"], idx)
            for s in x.get("sub", []):
                b += f'<h3>{esc(s["title"])}</h3>' + people(s.get("people", []), k, idx) + listing(s.get("items", []), k, f'{h} {s["title"]}', idx)
        (out / f"{k}.html").write_text(page(f'{v["title"]} — {S["name"]}', f"{k}.html", b), "utf-8")
    co = {}
    for p in pubs:
        for n in p["authors"].split(", "):
            if n != S["name"]: co[n] = co.get(n, 0) + 1
    li = "".join(f"<li>{esc(n)} ({c})</li>" for n, c in sorted(co.items(), key=lambda x: (x[0].split()[-1], x[0])))
    (out / "collaborators.html").write_text(page("Collaborators — " + S["name"], "collaborators.html",
        f'<h1>Collaborators</h1><p>In alphabetical order by surname, with the number of joint papers in parentheses.</p><ul class="cols">{li}</ul>'), "utf-8")
    data = json.dumps(idx, ensure_ascii=False).replace("<", "\\u003c")
    (out / "search.html").write_text(page("Search — " + S["name"], "search.html",
        '<h1>Search</h1><div class="bar"><label class="q">Papers, authors, talks and events<input id="s" type="search"></label></div><p id="n" role="status"></p><ul class="pubs" id="r"></ul>',
        js=f'<script type="application/json" id="idx">{data}</script><script src="static/search.js"></script>'), "utf-8")
    opt = lambda xs: "".join(f'<option value="{esc(v)}">{esc(l)}</option>' for v, l in xs)
    months = [(k, datetime.strptime(k, "%y%m").strftime("%b %Y")) for k in sorted({m["id"][:4] for m in ms}, reverse=True)]
    subs = [(s, s) for s in sorted({s for m in ms for s in m["subjects"]})]
    if ms:
        lst = f'''<div class="bar"><label class="q">Search<input id="q" type="search"></label>
<label>Month<select id="month">{opt([("", "All")] + months)}</select></label><label>Subject<select id="subject">{opt([("", "All")] + subs)}</select></label>
<label>Type<select id="type">{opt([("", "All")] + [(k, k) for k in TYPES])}</select></label>
<label>Human-verified<select id="human">{opt([("", "All"), ("yes", "Yes"), ("no", "No")])}</select></label>
<label>Stars<select id="stars">{opt([("", "All"), ("1", "1 or more"), ("2", "2 or more"), ("3", "3")])}</select></label></div><p id="count" role="status"></p>'''
        day = lambda m: m["versions"][0]["date"][:10]
        for d, g in itertools.groupby(ms, day):
            lst += f'<section class="group"><h2 class="day">{datetime.strptime(d, "%Y-%m-%d").strftime("%a, %d %b %Y")}</h2>{"".join(map(entry, g))}</section>'
    else: lst = "<p>No texts have been posted yet.</p>"
    if SHOW: (out / f"{A}.html").write_text(page(f"{A} — {S['name']}", f"{A}.html", f'<div class="xiv"><h1>{A}</h1>{RULES}{lst}</div>', math=True,
        js='<script src="static/xiv.js"></script>' if ms else ""), "utf-8")
    for m in ms:
        i, vs = m["id"], m["versions"]; n = len(vs)
        for k in range(1, n + 1): shutil.copy(m["dir"] / f"v{k}.pdf", out / "pdf" / f"{i}v{k}.pdf")
        rows = [("Type", esc(m["type"])), ("Comments", esc(m.get("comments", ""))), ("Subjects", esc("; ".join(m["subjects"]))), ("Machine-verified", MARK[m.get("machine_verified")]), ("Human-verified", MARK[m.get("human_verified")]), ("Stars", star(m)),
            ("Links", " · ".join(f'<a href="{esc(u)}">{esc(t)}</a>' for t, u in m.get("links", {}).items())),
            ("Cite as", f'{A}:{i} (or {A}:{i}v{n} for this version)<br>{S["url"]}/abs/{i}/')]
        hist = "".join(f'<tr><td><a href="../../pdf/{i}v{k}.pdf">v{k}</a></td><td>{v["date"]} UTC{", %s pages" % v["pages"] if v.get("pages") else ""}<br><span class="k">SHA-256 {v["sha256"]}</span></td></tr>' for k, v in enumerate(vs, 1))
        w = f'<div class="note"><b>Withdrawn.</b> {esc(m["withdrawn"])}</div>' if m.get("withdrawn") else ""
        tmp = f'<p class="k">*The author list is provisional and serves for citation until the final version.</p>' if m.get("temporary_authorship") else ""
        d = out / "abs" / i; d.mkdir(parents=True)
        (d / "index.html").write_text(page(f'[{A}:{i}] {m["title"]}', f"{A}.html",
            f'<div class="xiv"><p><b>{A}:{i}</b></p>{w}<h1>{esc(m["title"])}</h1><p>{authors(m, "../../")}</p>{tmp}<p><a href="../../pdf/{i}v{n}.pdf">PDF</a></p>'
            f'<p class="abs"><b>Abstract.</b> {esc(m["abstract"])}</p><table>{"".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows if b)}</table><h2>Submission history</h2><table>{hist}</table></div>', "../../", True, here=f"abs/{i}/"), "utf-8")
    (out / ".nojekyll").touch(); print(f"OK: {len(pubs)} publicações, {f"{len(ms)} no {A}" if SHOW else f"{A} desabilitado"}, em {out}")

P = argparse.ArgumentParser(description=__doc__); C = P.add_subparsers(required=True)
c = C.add_parser("new", help="posta um artigo"); c.set_defaults(f=new); c.add_argument("pdf"); c.add_argument("--title", required=True)
c.add_argument("--authors", default=S["name"]); c.add_argument("--subject", action="append", required=True); c.add_argument("--pages", type=int)
c.add_argument("--temporary", action="store_true", help="autoria provisória (*)"); c.add_argument("--type", choices=list(TYPES), default="Preprint", help="tipo de texto")
c = C.add_parser("revise", help="posta nova versão"); c.set_defaults(f=revise); c.add_argument("id"); c.add_argument("pdf"); c.add_argument("--pages", type=int)
c = C.add_parser("build", help="gera o site"); c.set_defaults(f=build); c.add_argument("--out", default=str(ROOT / "_site")); c.add_argument("--papers", default=str(PAPERS))
if __name__ == "__main__": a = P.parse_args(); a.f(a)
