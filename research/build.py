#!/usr/bin/env python3
"""Build research/index.html from OpenAlex (publications by ORCID) and profile.json.

    python3 research/build.py        re-fetch papers and citation counts, rewrite index.html

Stdlib only. The greatest-hits illustrations are drawn here as SVG (no journal figures are reused).
"""
import datetime as dt
import html
import json
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "profile.json")))
API = "https://api.openalex.org"
UA = {"User-Agent": "research-page-builder (static site)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


author = get(f"{API}/authors/{P['openalex_author']}")
works = get(f"{API}/works?filter=author.orcid:{P['orcid']}&per_page=200&sort=publication_year:desc")["results"]
esc = html.escape

# ---- greatest hits: DOI -> (short title, one-line summary, illustration key) ---------------------
HITS = [
    ("10.1097/aog.0000000000000962", "Spotting abnormally invasive placenta",
     "A single 3D power Doppler measure, the largest area of confluent signal where placenta meets uterus, "
     "diagnosed abnormally invasive placenta and graded its severity.", "acon"),
    ("10.1172/jci.insight.120178", "OxNNet: placental volume in real time",
     "A fully convolutional network trained on 2,393 first-trimester 3D scans segments the placenta "
     "automatically, and predicts small babies as well as the semi-automated ground truth.", "oxnnet"),
    ("10.1016/j.placenta.2018.05.001", "Why uterine artery Doppler goes wrong",
     "A computational model of the utero-placental vessels, used to explore what produces abnormal "
     "uterine artery Doppler waveforms in pregnancy.", "waveform"),
    ("10.1109/tuffc.2021.3052143", "Placenta, fluid and fetus in one pass",
     "A multi-class network segments placenta, amniotic fluid and fetus from early-pregnancy 3D ultrasound, "
     "towards a real-time screening tool.", "multiclass"),
    ("10.1148/radiol.14132363", "Measuring blood flow with 3D power Doppler",
     "Fractional moving blood volume standardises the power Doppler signal using the organ's own anatomy, "
     "later validated against microspheres for kidney perfusion (Radiology 2019).", "fmbv"),
]

ILLUS = {
    "acon": """<svg viewBox="0 0 320 200" role="img" aria-label="Illustration: placenta against the uterine wall with a patch of confluent Doppler signal at the interface">
<path d="M10 170 Q160 60 310 170" fill="none" stroke="#000" stroke-width="10"/>
<path d="M50 168 Q160 92 270 168 Q160 132 50 168Z" fill="#aaa"/>
<ellipse cx="160" cy="122" rx="46" ry="11" fill="#000"/><g fill="#000"><circle cx="116" cy="128" r="5"/><circle cx="206" cy="128" r="5"/><circle cx="135" cy="134" r="4"/><circle cx="186" cy="134" r="4"/></g>
<path d="M170 111 L194 42" stroke="#000" stroke-width="2"/><text x="194" y="36">Area of confluence</text>
<text x="20" y="194">uterine wall</text><text x="200" y="194">placenta</text></svg>""",
    "oxnnet": """<svg viewBox="0 0 320 200" role="img" aria-label="Illustration: a 3D ultrasound volume passes through a neural network to a segmented placenta and a volume">
<g fill="none" stroke="#000" stroke-width="3"><path d="M20 70 h60 v60 h-60z M20 70 l18 -18 h60 l-18 18 M80 70 l18 -18 v60 l-18 18"/></g>
<g fill="#aaa"><circle cx="40" cy="100" r="5"/><circle cx="58" cy="90" r="4"/><circle cx="52" cy="112" r="3"/></g>
<path d="M108 100 h18" stroke="#000" stroke-width="3" marker-end="url(#a)"/>
<g fill="#000"><rect x="134" y="60" width="10" height="80"/><rect x="150" y="70" width="10" height="60"/><rect x="166" y="80" width="10" height="40"/><rect x="182" y="70" width="10" height="60"/><rect x="198" y="60" width="10" height="80"/></g>
<path d="M216 100 h18" stroke="#000" stroke-width="3" marker-end="url(#a)"/>
<path d="M246 120 Q262 62 300 92 Q292 128 246 120Z" fill="#000"/>
<text x="236" y="152">volume, risk</text><text x="138" y="160">OxNNet</text><text x="18" y="160">3D scan</text>
<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z"/></marker></defs></svg>""",
    "waveform": """<svg viewBox="0 0 320 200" role="img" aria-label="Illustration: a normal and an abnormal uterine artery Doppler waveform, the abnormal one with an early diastolic notch">
<line x1="15" y1="170" x2="305" y2="170" stroke="#000" stroke-width="2"/>
<path d="M20 170 L40 60 Q55 95 70 120 Q90 128 120 132 L140 170" fill="none" stroke="#aaa" stroke-width="5"/>
<path d="M160 170 L180 40 Q192 120 200 128 Q206 104 214 118 Q240 150 280 158 L300 170" fill="none" stroke="#000" stroke-width="5"/>
<text x="20" y="194">normal</text><text x="170" y="194">abnormal, with notch</text>
<path d="M206 104 L226 60" stroke="#000" stroke-width="2"/><text x="214" y="54">notch</text></svg>""",
    "multiclass": """<svg viewBox="0 0 320 200" role="img" aria-label="Illustration: a gestational sac segmented into placenta, amniotic fluid and fetus">
<ellipse cx="160" cy="100" rx="130" ry="80" fill="#eee" stroke="#000" stroke-width="4"/>
<path d="M40 80 Q160 -10 280 80 Q160 40 40 80Z" fill="#000"/>
<ellipse cx="170" cy="120" rx="48" ry="30" fill="#555"/><circle cx="215" cy="104" r="20" fill="#555"/>
<text x="130" y="56" style="fill:#fff">placenta</text><text x="52" y="152">amniotic fluid</text><text x="150" y="126" style="fill:#fff">fetus</text></svg>""",
    "fmbv": """<svg viewBox="0 0 320 200" role="img" aria-label="Illustration: cumulative power Doppler signal curve with a knee used to standardise to 100 percent moving blood">
<line x1="40" y1="170" x2="300" y2="170" stroke="#000" stroke-width="2"/><line x1="40" y1="170" x2="40" y2="20" stroke="#000" stroke-width="2"/>
<path d="M40 168 Q120 160 170 120 Q200 60 300 40" fill="none" stroke="#000" stroke-width="5"/>
<line x1="40" y1="56" x2="300" y2="56" stroke="#aaa" stroke-width="3" stroke-dasharray="8 6"/>
<circle cx="208" cy="58" r="8" fill="#000"/><text x="50" y="48">100% moving blood</text>
<text x="120" y="192">power Doppler signal</text><text x="216" y="84">knee</text></svg>""",
}


def initials(name):
    parts = name.replace(".", " ").split()
    if len(parts) < 2:
        return name
    return " ".join(p[0] + "." for p in parts[:-1]) + " " + parts[-1]


def authors(w):
    names, me = [], None
    for i, a in enumerate(w["authorships"]):
        o = (a.get("author") or {})
        mine = P["orcid"] in (o.get("orcid") or "")
        names.append((initials(o.get("display_name") or "?"), mine))
        if mine:
            me = i
    shown = names[:6]
    if me is not None and me >= 6:
        shown = names[:4] + [("…", False), names[me]]
    out = ", ".join(f"<b>{esc(n)}</b>" if m else esc(n) for n, m in shown)
    return out + (", et al." if len(names) > len(shown) else "")


def venue(w):
    return ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""


def entry(w):
    doi = w.get("doi") or ""
    oa = (w.get("open_access") or {}).get("oa_url")
    title = esc(w.get("title") or "Untitled")
    link = f'<a href="{esc(doi or oa or w["id"])}">{title}</a>'
    extra = f' <a class="pdf" href="{esc(oa)}">free copy</a>' if oa and oa != doi else ""
    cites = w["cited_by_count"]
    return (f'<li><span class="y">{w["publication_year"]}</span><div>{link}{extra}<br>'
            f'<span class="au">{authors(w)}</span><br><span class="v">{esc(venue(w))}</span></div>'
            f'<span class="c">{cites if cites else ""}</span></li>')


# ---- charts (inline SVG from OpenAlex counts) ---------------------------------------------------
cby = sorted((c for c in author["counts_by_year"] if c["year"] <= dt.date.today().year), key=lambda c: c["year"])
maxc = max(c["cited_by_count"] for c in cby) or 1
bw = 560 / len(cby)
bars = "".join(
    f'<rect x="{30 + i * bw + 3:.1f}" y="{170 - 140 * c["cited_by_count"] / maxc:.1f}" width="{bw - 6:.1f}" '
    f'height="{140 * c["cited_by_count"] / maxc:.1f}" fill="#000"><title>{c["year"]}: {c["cited_by_count"]} citations</title></rect>'
    + (f'<text x="{30 + i * bw + bw / 2:.1f}" y="190" text-anchor="middle">{str(c["year"])[2:]}</text>' if i % 2 == 0 else "")
    for i, c in enumerate(cby))
chart = (f'<svg viewBox="0 0 600 200" role="img" aria-label="Citations per year, {cby[0]["year"]} to {cby[-1]["year"]}, peaking at {maxc}">'
         f'<line x1="30" y1="170" x2="590" y2="170" stroke="#000" stroke-width="2"/>{bars}'
         f'<text x="34" y="24">{maxc} a year at peak</text></svg>')

by_doi = {(w.get("doi") or "").replace("https://doi.org/", "").lower(): w for w in works}
hits_html = ""
for doi, short, summary, key in HITS:
    w = by_doi.get(doi)
    if not w:
        continue
    hits_html += (f'<article class="hit"><figure>{ILLUS[key]}<figcaption>Illustration</figcaption></figure><div>'
                  f'<h3>{esc(short)}</h3><p>{esc(summary)}</p>'
                  f'<p class="ref"><a href="{esc(w["doi"])}">{esc(w["title"])}</a>. {esc(venue(w))}, {w["publication_year"]}. '
                  f'Cited {w["cited_by_count"]} times.</p></div></article>')

main_types = ("article", "conference-paper", "dissertation", "letter", "preprint", "review", "book-chapter")
papers = [w for w in works if w["type"] in main_types]
abstracts = [w for w in works if w["type"] not in main_types]
s = author["summary_stats"]
links = "".join(f'<a class="btn{" solid" if i == 0 else ""}" href="{esc(u)}">{esc(k)}</a>'
                for i, (k, u) in enumerate((k, u) for k, u in P["links"].items() if u))

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(P["name"])}: research</title>
<meta name="description" content="Publications of {esc(P["name"])}: 3D ultrasound image analysis of the placenta and fetus.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{{--ink:#000;--graphite:#555;--paper:#fff;--substrate:#e8e8e6;font-family:"Atkinson Hyperlegible Next","Atkinson Hyperlegible",system-ui,sans-serif}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--substrate);color:var(--ink);font-size:18px;line-height:1.55}}
a{{color:inherit;text-decoration-thickness:2px;text-underline-offset:3px}} a:focus-visible{{outline:3px solid #000;outline-offset:3px}}
.wrap{{max-width:1000px;margin:0 auto;padding:0 24px}}
.bar{{background:#000;color:#fff}} .bar .wrap{{display:flex;align-items:center;justify-content:space-between;height:56px}}
.bar a{{font-weight:800;text-decoration:none}} .bar a:hover{{text-decoration:underline}}
header.intro{{padding:56px 0 24px}} h1{{font-size:clamp(36px,5vw,54px);line-height:1.05;letter-spacing:-.02em;margin:0 0 6px;font-weight:800}}
.now{{font-weight:800;font-size:20px;margin:0 0 14px}} .lede{{max-width:60ch;margin:0 0 22px}}
.links{{display:flex;gap:12px;flex-wrap:wrap}} .btn{{display:inline-block;padding:11px 18px 10px;border:3px solid #000;border-radius:8px;font-weight:800;text-decoration:none}}
.btn.solid{{background:#000;color:#fff}} .btn:hover{{background:#fff;color:#000}}
.stats{{display:flex;gap:40px;flex-wrap:wrap;margin:34px 0 8px}} .stats div{{min-width:110px}} .stats b{{display:block;font-size:44px;line-height:1;font-weight:800}}
section{{padding:36px 0}} h2{{font-size:30px;font-weight:800;margin:0 0 18px}}
.chart svg{{width:100%;height:auto;max-width:680px}} .chart text,.hit text{{font-family:inherit;font-size:13px;fill:#000}}
.hit{{display:grid;grid-template-columns:320px 1fr;gap:32px;align-items:center;padding:24px 0;border-top:3px solid #000}}
.hit figure{{margin:0;background:#fff;border:3px solid #000;border-radius:12px;padding:12px}} .hit svg{{width:100%;height:auto;display:block}}
.hit figcaption{{font-size:13px;color:var(--graphite);margin-top:4px}} .hit h3{{font-size:24px;margin:0 0 8px;font-weight:800}} .hit p{{margin:0 0 10px}}
.ref{{font-size:15px}} ol.pubs{{list-style:none;padding:0;margin:0;border-top:3px solid #000}}
ol.pubs li{{display:grid;grid-template-columns:56px 1fr 48px;gap:14px;padding:14px 0;border-bottom:1px solid var(--graphite)}}
.y{{font-weight:800}} .c{{text-align:right;font-weight:800}} .au{{font-size:15px}} .au b{{font-weight:800}} .v{{font-size:15px;font-style:italic}}
.pdf{{font-size:14px;font-weight:800;margin-left:6px}} .key{{font-size:15px;color:var(--graphite);margin:0 0 10px}}
details{{margin-top:24px}} summary{{font-weight:800;cursor:pointer}} footer{{padding:32px 0 48px;font-size:15px;color:var(--graphite)}}
@media(max-width:760px){{.hit{{grid-template-columns:1fr}} ol.pubs li{{grid-template-columns:44px 1fr}} .c{{display:none}}}}
</style></head><body>
<div class="bar"><div class="wrap"><a href="/">← Projects</a><a href="https://github.com/gordon-n-stevenson">GitHub</a></div></div>
<main class="wrap">
<header class="intro"><h1>{esc(P["name"])}</h1>{f'<p class="now">{esc(P["now"])}</p>' if P.get("now") else ""}
<p class="lede">{esc(P["summary"])}</p><div class="links">{links}</div>
<div class="stats"><div><b>{len(papers)}</b>papers</div><div><b>{author["cited_by_count"]:,}</b>citations</div><div><b>{s["h_index"]}</b>h-index</div></div></header>
<section><h2>Citations per year</h2><div class="chart">{chart}</div></section>
<section><h2>Greatest hits</h2>{hits_html}</section>
<section><h2>All papers</h2><p class="key">Newest first. The number on the right is citations.</p>
<ol class="pubs">{"".join(entry(w) for w in papers)}</ol>
<details><summary>Conference abstracts ({len(abstracts)})</summary><ol class="pubs">{"".join(entry(w) for w in abstracts)}</ol></details></section>
</main>
<footer class="wrap">Publication data and citation counts from <a href="https://openalex.org/">OpenAlex</a>, updated {dt.date.today():%-d %B %Y}. Illustrations are simplified drawings, not figures from the papers.</footer>
</body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page)
print(f"wrote research/index.html: {len(papers)} papers, {len(abstracts)} abstracts, {author['cited_by_count']} citations")
