#!/usr/bin/env python3
"""Builds the pages of robertszafron.com.

    python3 tools/build.py

reads data/publications.json and data/talks.json and writes index.html,
research.html, publications.html, talks.html, cv.html and 404.html.
The text of the research and CV pages lives in this file.
"""
import datetime
import html
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://robertszafron.com"
ME = "Robert Szafron"
INSPIRE = "https://inspirehep.net/authors/1048603"
ORCID = "https://orcid.org/0000-0002-9640-6923"
SCHOLAR = "https://scholar.google.com/citations?user=iN4QkVUAAAAJ"
BNL = "https://www.bnl.gov/staff/rszafron"
EMAIL = "rszafron@bnl.gov"

pubs = json.load(open(os.path.join(ROOT, "data", "publications.json"), encoding="utf-8"))
talks = json.load(open(os.path.join(ROOT, "data", "talks.json"), encoding="utf-8"))
PUB = {p["key"]: p for p in pubs}
esc = html.escape


# --------------------------------------------------------------------- frame
NAV = [("research.html", "Research"), ("publications.html", "Publications"),
       ("talks.html", "Talks"), ("cv.html", "CV")]


def page(path, title, description, body, head="", seed=7, hero=None):
    nav = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == path else ""}>{t}</a>' for h, t in NAV)
    canonical = SITE + "/" + ("" if path == "index.html" else path)
    if hero:
        top = f"""<header class="masthead hero">
  <canvas id="event" data-mode="live" aria-hidden="true"></canvas>
  <div class="wrap bar"><a class="name" href="index.html">{ME}</a><nav class="nav" aria-label="Main">{nav}</nav></div>
  {hero}
</header>"""
    else:
        top = f"""<header class="masthead">
  <canvas id="event" data-mode="still" data-seed="{seed}" aria-hidden="true"></canvas>
  <div class="wrap bar"><a class="name" href="index.html">{ME}</a><nav class="nav" aria-label="Main">{nav}</nav></div>
  <div class="wrap pagehead">{head}</div>
</header>"""
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="{ME}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/assets/img/card.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/stix-two-text-normal-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{top}
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <h2>Contact</h2>
        <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <address>Physics Department, Brookhaven National Laboratory<br>Upton, NY 11973, USA</address>
      </div>
      <div>
        <h3>Profiles</h3>
        <ul>
          <li><a href="{INSPIRE}">INSPIRE</a></li>
          <li><a href="{ORCID}">ORCID</a></li>
          <li><a href="{SCHOLAR}">Google Scholar</a></li>
          <li><a href="{BNL}">Brookhaven staff page</a></li>
        </ul>
      </div>
      <div>
        <h3>This site</h3>
        <ul>
          <li><a href="research.html">Research</a></li>
          <li><a href="publications.html">Publications</a></li>
          <li><a href="talks.html">Talks</a></li>
          <li><a href="cv.html">Curriculum vitae</a></li>
        </ul>
      </div>
    </div>
    <p class="legal">© {datetime.date.today().year} {ME}. A personal page; the views here are my own and not those of Brookhaven National Laboratory.</p>
  </div>
</footer>
<script src="assets/js/event.js" defer></script>
<script src="assets/js/site.js" defer></script>
</body>
</html>
"""
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(doc)


# --------------------------------------------------------------- publications
def authors_html(p):
    return ", ".join(f"<b>{a}</b>" if a == ME else esc(a) for a in p["authors"])


def pub_url(p):
    if p.get("arxiv"):
        return f"https://arxiv.org/abs/{p['arxiv']}"
    if p.get("doi"):
        return f"https://doi.org/{p['doi']}"
    return f"https://inspirehep.net/literature/{p['inspire']}"


def pub_item(p, year=True):
    refs = []
    if p.get("journal"):
        j = esc(p["journal"])
        refs.append(f'<a href="https://doi.org/{esc(p["doi"])}">{j}</a>' if p.get("doi") else f"<span>{j}</span>")
    elif p["cat"] == "thesis":
        refs.append("<span>PhD thesis, University of Silesia</span>")
    if p.get("arxiv"):
        refs.append(f'<a href="https://arxiv.org/abs/{p["arxiv"]}">arXiv:{p["arxiv"]}</a>')
    refs.append(f'<a href="https://inspirehep.net/literature/{p["inspire"]}">INSPIRE</a>')
    y = f'<span class="y">{p["year"]}</span>' if year else ""
    return (f'<li class="pub{"" if year else " flat"}" data-kind="{p["cat"]}">{y}<div>'
            f'<h3><a href="{pub_url(p)}">{p["title"]}</a></h3>'
            f'<p class="au">{authors_html(p)}</p>'
            f'<p class="ref">{"".join(refs)}</p></div></li>')


# --------------------------------------------------------------------- talks
def talk_links(t):
    out = []
    if t.get("file"):
        out.append(f'<a href="{t["file"]}">Slides (PDF, {t["pages"]} pages, {t["mb"]:g} MB)</a>')
    if t.get("url") and t.get("link"):
        out.append(f'<a href="{esc(t["url"])}">{t["link"]}</a>')
    return "".join(out)


def talk_item(t):
    kinds = [t["kind"]] + (["slides"] if t.get("file") else [])
    if t.get("thumb"):
        shot = (f'<a class="shot" href="{t["file"]}" tabindex="-1" aria-hidden="true"><span class="slide">'
                f'<img src="{t["thumb"]}" alt="" loading="lazy" width="{t["thumb_w"]}" height="{t["thumb_h"]}"></span></a>')
    else:
        shot = '<span class="shot noslide"></span>'
    label = "Seminar" if t["kind"] == "seminar" else "Conference"
    links = talk_links(t)
    return (f'<li class="talk" data-kind="{" ".join(kinds)}"><span class="y">{t["year"]}</span>{shot}<div>'
            f'<h3>{t["title"]}</h3>'
            f'<p class="ev"><b>{t["event"]}</b>, {t["place"]}<span class="pill">{label}</span></p>'
            + (f'<p class="ref">{links}</p>' if links else "") + "</div></li>")


def deck_item(t):
    return (f'<li><a href="{t["file"]}"><span class="slide"><img src="{t["thumb"]}" alt="" loading="lazy" '
            f'width="{t["thumb_w"]}" height="{t["thumb_h"]}"></span>'
            f'<h3>{t["title"]}</h3><p>{t["event"]}, {t["year"]}</p></a></li>')


# ------------------------------------------------------------------ diagrams
def _pts(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


def wavy(x1, y1, x2, y2, cls="d-ink", amp=4.5, wl=13):
    L = math.hypot(x2 - x1, y2 - y1)
    n = max(2, round(L / wl))
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    pts = []
    for i in range(n * 16 + 1):
        t = i / (n * 16)
        v = amp * math.sin(2 * math.pi * n * t)
        pts.append((x1 + ux * L * t - uy * v, y1 + uy * L * t + ux * v))
    return f'<path class="{cls}" d="{_pts(pts)}"/>'


def curly(x1, y1, x2, y2, cls="d-ink", amp=5.5, pitch=9.5, side=1):
    L = math.hypot(x2 - x1, y2 - y1)
    n = max(2, round(L / pitch))
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    w = 0.62 * L / n
    pts = []
    for i in range(n * 20 + 1):
        t = i / (n * 20)
        th = 2 * math.pi * n * t
        u = L * t - w * math.sin(th)
        v = side * amp * (1 - math.cos(th))
        pts.append((x1 + ux * u - uy * v, y1 + uy * u + ux * v))
    return f'<path class="{cls}" d="{_pts(pts)}"/>'


def fermion(x1, y1, x2, y2, cls="d-ink", arrow=True, at=0.55):
    out = f'<path class="{cls}" d="M{x1},{y1} L{x2},{y2}"/>'
    if arrow:
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        mx, my = x1 + (x2 - x1) * at, y1 + (y2 - y1) * at
        a, b = 6.5, 3.6
        tri = [(mx + ux * a, my + uy * a), (mx - ux * a - uy * b, my - uy * a + ux * b),
               (mx - ux * a + uy * b, my - uy * a - ux * b)]
        out += '<polygon class="d-fill" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in tri) + '"/>'
    return out


def dashed(x1, y1, x2, y2, cls="d-ink"):
    return f'<path class="{cls}" stroke-dasharray="7 5" d="M{x1},{y1} L{x2},{y2}"/>'


def label(x, y, s, cls="d-t", anchor="middle"):
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{s}</text>'


def dot(x, y, r=3.2, cls="d-fill"):
    return f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/>'


def svg(inner, title, w=340, h=220):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}" xmlns="http://www.w3.org/2000/svg">'
            f"{inner}</svg>")


def d_collider():
    s = curly(24, 62, 160, 62) + curly(24, 158, 160, 158, side=-1)
    s += fermion(160, 62, 160, 158) + fermion(160, 158, 226, 110) + fermion(226, 110, 160, 62)
    s += dashed(226, 110, 312, 110)
    s += curly(84, 62, 150, 16, cls="d-coll", side=-1)
    s += dot(160, 62) + dot(160, 158) + dot(226, 110) + dot(84, 62)
    s += label(14, 67, "g") + label(14, 163, "g") + label(322, 115, "H") + label(184, 115, "t")
    s += label(160, 14, "jet", "d-s d-tc", "start")
    return svg(s, "Gluon fusion into a Higgs boson through a top-quark loop, with a gluon radiated from the initial state")


def d_nlp():
    s = fermion(26, 44, 130, 110) + fermion(130, 110, 26, 176)
    s += wavy(130, 110, 220, 110)
    s += fermion(220, 110, 314, 50) + fermion(314, 170, 220, 110)
    s += curly(74, 74.5, 150, 30, cls="d-soft", side=-1)
    s += dot(130, 110) + dot(220, 110) + dot(74, 74.5)
    s += label(16, 42, "q") + label(16, 186, "q̄") + label(175, 96, "γ*")
    s += label(324, 50, "ℓ⁻", anchor="start").replace('x="324"', 'x="318"') + label(318, 176, "ℓ⁺", anchor="start")
    s += label(156, 28, "soft", "d-s d-ts", "start")
    return svg(s, "Quark-antiquark annihilation into a lepton pair with soft radiation from the incoming quark")


def d_flavor():
    s = '<ellipse cx="34" cy="110" rx="11" ry="40" fill="#e9eef7" stroke="#0c1b2e" stroke-width="1.7"/>'
    s += fermion(42, 80, 176, 110) + fermion(176, 110, 42, 140, at=0.78)
    s += '<rect class="d-fill" x="170.5" y="104.5" width="11" height="11"/>'
    s += fermion(176, 110, 306, 50) + fermion(306, 170, 176, 110, at=0.22)
    s += wavy(104, 126, 248, 143, cls="d-soft")
    s += dot(104, 126, 3, "d-fill") + dot(248, 143, 3, "d-fill")
    s += label(100, 82, "b") + label(84, 150, "s̄") + label(316, 50, "μ⁻", anchor="start").replace('x="316"', 'x="311"')
    s += label(311, 176, "μ⁺", anchor="start") + label(34, 168, "B", "d-t") + label(43, 172, "s", "d-s")
    s += label(176, 152, "γ", "d-t d-ts")
    return svg(s, "The decay of a B-s meson into two muons, with a photon exchanged between the spectator quark and a muon")


def _smooth(points, n=14):
    out = []
    P = [points[0]] + points + [points[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(points[-1])
    return out


def d_muon():
    x0, x1, yb, yt = 44, 300, 176, 34
    def X(e): return x0 + (x1 - x0) * e / 105.0
    def Y(v): return yb - (yb - yt) * v
    raw = [(0, 0), (10, .07), (20, .27), (30, .58), (40, .87), (47, 1), (52, .9), (56, .55), (60, .27),
           (66, .13), (75, .07), (88, .035), (98, .015), (105, 0)]
    pts = [(X(e), Y(v)) for e, v in _smooth(raw)]
    s = f'<path d="{_pts(pts)} L{x1},{yb} L{x0},{yb} Z" fill="#e9eef7" stroke="none"/>'
    s += f'<path class="d-ink" d="{_pts(pts)}"/>'
    s += f'<path class="d-ink" d="M{x0},{yt - 12} L{x0},{yb} L{x1 + 18},{yb}"/>'
    s += f'<path class="d-coll" stroke-width="2.4" d="M{x1},{yb} L{x1},{yb - 62}"/>'
    for e, t in ((0, "0"), (52.8, "m<tspan dy='4' font-size='11'>μ</tspan><tspan dy='-4'>​</tspan>/2"), (105, "m<tspan dy='4' font-size='11'>μ</tspan><tspan dy='-4'>​</tspan>")):
        s += f'<path class="d-thin" d="M{X(e):.1f},{yb} L{X(e):.1f},{yb + 5}"/>' + label(round(X(e), 1), yb + 22, t, "d-t")
    s += label(172, 226, "electron energy", "d-s")
    s += label(X(52) + 34, Y(0.9), "decay in orbit", "d-s", "start")
    s += label(x1 - 8, yb - 70, "conversion", "d-s d-tc", "end") + label(x1 - 8, yb - 55, "signal", "d-s d-tc", "end")
    s += f'<path class="d-thin" d="M{X(84):.1f},{Y(0.06):.1f} L{X(80):.1f},{Y(0.3):.1f}"/>' + label(X(80), Y(0.34), "tail", "d-s")
    return svg(s, "Sketch of the electron energy spectrum from the decay of a bound muon, with the conversion signal at the endpoint", h=238)


def d_bound():
    s = label(92, 30, "Dirac theory", "d-s") + label(252, 30, "with QED corrections", "d-s")
    s += '<path class="d-ink" d="M40,66 L144,66 M40,150 L144,150"/>'
    s += '<path class="d-ink" d="M200,66 L304,66 M200,138 L304,138"/><path class="d-soft" d="M200,164 L304,164"/>'
    s += '<path class="d-thin" stroke-dasharray="2 4" d="M144,66 L200,66 M144,150 L200,138 M144,150 L200,164"/>'
    s += label(36, 60, "2P<tspan dy='4' font-size='11'>3/2</tspan><tspan dy='-4'>​</tspan>", "d-t", "start").replace('x="36"', 'x="40"')
    s += label(40, 144, "2S<tspan dy='4' font-size='11'>1/2</tspan><tspan dy='-4'>​</tspan>, 2P<tspan dy='4' font-size='11'>1/2</tspan><tspan dy='-4'>​</tspan>", "d-t", "start")
    s += label(200, 60, "2P<tspan dy='4' font-size='11'>3/2</tspan><tspan dy='-4'>​</tspan>", "d-t", "start")
    s += label(200, 132, "2S<tspan dy='4' font-size='11'>1/2</tspan><tspan dy='-4'>​</tspan>", "d-t", "start")
    s += label(200, 184, "2P<tspan dy='4' font-size='11'>1/2</tspan><tspan dy='-4'>​</tspan>", "d-t", "start")
    s += '<path class="d-soft" stroke-width="1.4" d="M316,140 L316,162 M312,145 L316,139 L320,145 M312,157 L316,163 L320,157"/>'
    s += label(252, 206, "Lamb shift, 1058 MHz", "d-s d-ts")
    return svg(s, "The n = 2 levels of hydrogen: degenerate in Dirac theory, split by the Lamb shift once QED corrections are included")


def d_future():
    s = fermion(26, 44, 120, 110) + fermion(120, 110, 26, 176)
    s += wavy(120, 110, 214, 110)
    s += wavy(214, 110, 308, 50) + dashed(214, 110, 308, 170)
    s += dot(120, 110) + '<circle cx="214" cy="110" r="8" fill="#f0a92b" stroke="#0c1b2e" stroke-width="1.7"/>'
    s += label(16, 42, "e⁻") + label(16, 188, "e⁺") + label(165, 134, "Z*") + label(320, 50, "Z") + label(320, 178, "H")
    s += label(214, 90, "new physics", "d-s d-tc")
    return svg(s, "Electron-positron annihilation into a Z boson and a Higgs boson, with a vertex modified by new physics")


def d_bsm():
    s = fermion(26, 62, 232, 62, arrow=False) + fermion(232, 158, 26, 158, arrow=False)
    s += fermion(232, 62, 262, 110, arrow=False) + fermion(262, 110, 232, 158, arrow=False)
    for x in (78, 128, 178):
        s += wavy(x, 62, x, 158, cls="d-soft")
        s += dot(x, 62, 3) + dot(x, 158, 3)
    s += wavy(262, 110, 322, 110) + dot(262, 110, 4.5)
    s += label(16, 67, "χ") + label(16, 163, "χ")
    s += label(150, 196, "W, Z and γ exchange", "d-s d-ts")
    return svg(s, "Two dark matter particles exchange electroweak gauge bosons many times before they annihilate")


def d_qis():
    s = '<path class="d-ink" d="M170,120 L62,120 M170,120 L278,120"/>'
    s += dot(170, 120, 4)
    s += '<circle cx="62" cy="120" r="15" fill="#fff" stroke="#0c1b2e" stroke-width="1.7"/><circle cx="278" cy="120" r="15" fill="#fff" stroke="#0c1b2e" stroke-width="1.7"/>'
    s += '<path class="d-coll" stroke-width="2.2" d="M62,131 L62,108 M57,114 L62,107 L67,114"/>'
    s += '<path class="d-coll" stroke-width="2.2" d="M278,109 L278,132 M273,126 L278,133 L283,126"/>'
    s += '<path class="d-soft" stroke-dasharray="3 5" d="M62,98 C100,36 240,36 278,98"/>'
    s += label(170, 46, "one quantum state", "d-s d-ts")
    s += label(62, 162, "spin up", "d-s") + label(278, 162, "spin down", "d-s")
    return svg(s, "Two particles produced back to back whose spins are entangled")


# ------------------------------------------------------------- energy scale
# topic -> (name shown, section of the research page)
AREAS = {
    "bound": ("Bound-state QED", "bound-states"),
    "muon": ("Muon physics", "qed"),
    "flavor": ("Flavor physics", "qed"),
    "collider": ("Higgs and collider physics", "colliders"),
    "future": ("Future colliders", "future-colliders"),
    "eft": ("Effective field theory and factorization", "factorization"),
    "gravity": ("EFTs for gravity and other topics", "factorization"),
    "bsm": ("Neutrinos, dark matter and BSM", "bsm"),
}


def area_panels():
    chips, panels = [], []
    for topic, (name, anchor) in AREAS.items():
        mine = [p for p in pubs if topic in p.get("topics", [])]
        chips.append(f'<button class="tab" type="button" data-topic="{topic}" aria-pressed="false">{name}<span>{len(mine)}</span></button>')
        panels.append(f'''<section class="area" data-area="{topic}" hidden>
  <div class="head-row"><h3>{name}</h3><a class="more" href="research.html#{anchor}">About this research</a></div>
  <ul class="pubs">{"".join(pub_item(p) for p in mine)}</ul>
</section>''')
    return (f'<div class="tabs areas" role="group" aria-label="Research areas">{"".join(chips)}</div>'
            f'<div id="area-list" aria-live="polite">{"".join(panels)}</div>')


def scale_svg():
    W, H, x0, x1 = 1160, 420, 30, 1130
    def X(lg): return x0 + (x1 - x0) * lg / 14.0
    ya = 292
    s = ""
    # one bracket for the method
    s += (f'<a class="eft" href="research.html#factorization" data-topic="eft" role="button">'
          f'<rect class="hit" x="{X(1)}" y="2" width="{X(14) - X(1)}" height="44"/>'
          f'<path d="M{X(1)},44 L{X(1)},34 L{X(14)},34 L{X(14)},44"/>'
          f'<text x="{(X(1) + X(14)) / 2}" y="24" text-anchor="middle">effective field theory</text></a>')
    bands = [  # label, anchor, log10(E/eV) from, to, row
        ("Bound-state QED", "bound", 1.0, 5.708, 0),
        ("Muon physics", "muon", 5.708, 8.024, 1),
        ("Flavor physics", "flavor", 8.5, 10.9, 0),
        ("Higgs and collider physics", "collider", 10.0, 13.134, 1),
        ("Future colliders", "future", 10.96, 14.0, 2),
    ]
    for name, topic, a, b, row in bands:
        anchor = AREAS[topic][1]
        y = 62 + row * 60
        s += (f'<a class="band" href="research.html#{anchor}" data-topic="{topic}" role="button"><rect x="{X(a):.1f}" y="{y}" width="{X(b) - X(a):.1f}" height="46" rx="23"/>'
              f'<text x="{(X(a) + X(b)) / 2:.1f}" y="{y + 29}" text-anchor="middle">{name}</text></a>')
    s += f'<path class="axis" d="M{X(0)},{ya} L{X(14)},{ya}"/>'
    units = {0: "1 eV", 3: "1 keV", 6: "1 MeV", 9: "1 GeV", 12: "1 TeV"}
    for d in range(15):
        big = d in units
        s += f'<path class="tick" d="M{X(d):.1f},{ya} L{X(d):.1f},{ya - (12 if big else 6)}"/>'
        if big:
            s += f'<text class="unit" x="{X(d):.1f}" y="{ya - 18}" text-anchor="middle">{units[d]}</text>'
    marks = [  # log10, name, value, row, anchor
        (math.log10(13.6), "hydrogen binding energy", "13.6 eV", 0, "middle"),
        (math.log10(0.511e6), "electron mass", "0.511 MeV", 0, "middle"),
        (math.log10(105.7e6), "muon mass", "106 MeV", 0, "middle"),
        (math.log10(5.37e9), "B<tspan dy='4' font-size='10'>s</tspan><tspan dy='-4'>​</tspan> meson mass", "5.37 GeV", 0, "middle"),
        (math.log10(125e9), "Higgs boson mass", "125 GeV", 1, "middle"),
        (math.log10(13.6e12), "LHC collisions", "13.6 TeV", 0, "middle"),
        (14.0, "FCC-hh collisions", "100 TeV", 1, "end"),
    ]
    for lg, name, val, row, anchor in marks:
        y = ya + 38 + row * 50
        xt = X(lg) + (6 if anchor == "end" else 0)
        s += (f'<g class="mark"><line x1="{X(lg):.1f}" y1="{ya}" x2="{X(lg):.1f}" y2="{y - 14}"/><circle cx="{X(lg):.1f}" cy="{ya}" r="3.5"/>'
              f'<text class="v" x="{xt:.1f}" y="{y}" text-anchor="{anchor}">{val}</text>'
              f'<text x="{xt:.1f}" y="{y + 19}" text-anchor="{anchor}">{name}</text></g>')
    return (f'<svg class="scale" viewBox="0 0 {W} {H}" role="img" xmlns="http://www.w3.org/2000/svg" '
            f'aria-label="Energy scale from one electronvolt to one hundred teraelectronvolts, showing the range of each research direction">{s}</svg>')


# ------------------------------------------------------------------ research
TOPICS = [
 dict(id="colliders", title="Higgs and precision collider physics", fig=[(d_collider, "Higgs production in gluon fusion. A veto on jets like the one radiated here leaves large logarithms in the cross section.")],
      text="""<p>The LHC experiments measure Higgs-boson cross sections with a precision that is approaching a few percent, and the Standard Model prediction has to be at least as precise for the comparison to mean anything. Many analyses reject events that contain an energetic jet. The veto restricts the radiation that can accompany the Higgs boson, and the perturbative series then contains large logarithms of the ratio of the veto scale to the Higgs mass.</p>
<p>With S. Abreu, J. R. Gaunt, P. F. Monni and L. Rottoli I have computed the ingredients needed to sum these logarithms at third order: the two-loop soft and beam functions for the transverse momentum of the leading jet, and the three-loop rapidity anomalous dimension. The result is the jet-vetoed Higgs cross section at N<sup>3</sup>LL accuracy, matched to the fixed-order calculation.</p>
<p>I have also worked on inclusive cross sections at N<sup>3</sup>LO, on Bayesian estimates of the uncertainty from missing higher orders, and on the dependence of Higgs-pair production on the renormalization scheme chosen for the top-quark mass.</p>""",
      keys=["Abreu:2026vuh", "Abreu:2026oxj", "DelPio:2026cld", "Baglio:2022wzu", "Duhr:2021mfd"]),
 dict(id="factorization", title="Factorization beyond leading power", fig=[(d_nlp, "The Drell–Yan process near threshold. Only soft radiation can accompany the lepton pair.")],
      text="""<p>A factorization theorem writes a cross section as a product of functions that each depend on a single energy scale. Each function obeys a renormalization-group equation, and solving these equations sums the large logarithms of the scale ratios to all orders in the coupling. At leading power in the expansion around a kinematic limit this program is well understood.</p>
<p>The first power correction resists the same treatment. Its factorization formula contains convolutions over the momentum fraction of a soft or collinear parton, and these convolutions diverge at their endpoints. I develop soft-collinear effective theory at subleading power to deal with this problem. With M. Beneke, M. Garny and J. Wang I constructed the basis of subleading-power operators and computed their anomalous dimensions. Together with further collaborators we then summed the leading logarithms at next-to-leading power for the Drell–Yan process and for Higgs production near threshold, and derived endpoint factorization for deep-inelastic scattering and for thrust.</p>
<p>The same methods apply outside QCD. In soft-collinear gravity the soft graviton theorem follows from an emergent soft gauge symmetry of the effective Lagrangian.</p>""",
      keys=["Beneke:2026miy", "Beneke:2022obx", "Beneke:2018gvs", "Beneke:2017ztn", "Hurth:2023paz", "Beneke:2021umj"]),
 dict(id="qed", title="QED corrections in flavor and muon physics", fig=[
        (d_flavor, "A photon exchanged between the spectator quark and a muon probes the structure of the B meson."),
        (d_muon, "Electron spectrum from a muon bound in an atom (sketch; the tail is not to scale).")],
      text="""<p>Searches for new physics in rare decays compare a measured rate with the Standard Model prediction. At the precision now reached, the prediction depends on electromagnetic corrections, and these are sensitive to the structure of the hadron or atom in which the decaying particle is bound.</p>
<p>The decay B<sub>s</sub> → μ<sup>+</sup>μ<sup>−</sup> is an example. Without electromagnetism the strong interaction enters only through the decay constant of the B meson. A photon exchanged between the muons and the spectator quark probes the meson at light-like separation, and the correction is enhanced by a power of the ratio of the b-quark mass to the QCD scale. M. Beneke, C. Bobeth and I found this effect in 2017; it changes the decay rate by about one percent. We later summed its leading logarithms within soft-collinear effective theory.</p>
<p>The Mu2e experiment at Fermilab and COMET at J-PARC will search for a muon, bound in an atom, that converts into an electron without emitting neutrinos. The ordinary decay of the bound muon is the main background: the nucleus absorbs the recoil momentum, and the electron spectrum extends all the way to the conversion energy. Near this endpoint the QED corrections are large, and the search requires precise control over them. A. Czarnecki and I computed the radiative corrections to the spectrum, and D. Fontes and I have since formulated an effective field theory that describes the conversion signal and the decay in orbit together.</p>""",
      keys=["Beneke:2017vpq", "Beneke:2019slt", "Fontes:2025xbt", "Fontes:2024yvw", "Szafron:2015kja"]),
 dict(id="bound-states", title="Bound-state QED", fig=[(d_bound, "The Lamb shift separates two levels of hydrogen that the Dirac equation predicts to coincide.")],
      text="""<p>Hydrogen and hydrogen-like ions are the simplest bound systems in nature, and their spectra are measured so precisely that they determine the Rydberg constant, the radius of the proton and the mass of the electron. Theory can match this precision only if QED corrections are known to three loops and to high orders in the binding strength.</p>
<p>I have computed several of the missing pieces: the light-by-light scattering contributions to the Lamb shift and to the magnetic moment of a bound electron, the two-loop binding corrections to the bound-electron g factor, and, with S. Karshenboim and collaborators, the complete α<sup>8</sup>m contributions to the Lamb shift of the 1S state in hydrogen.</p>""",
      keys=["Czarnecki:2017kva", "Karshenboim:2019iuq", "Szafron:2019tho", "Czarnecki:2016lzl"]),
 dict(id="future-colliders", title="Physics at future colliders", fig=[(d_future, "Higgs production at an electron–positron collider, with a vertex modified by an operator of the effective theory.")],
      text="""<p>An electron–positron collider such as FCC-ee would measure the couplings of the Higgs boson to a fraction of a percent. At that level the indirect effects of new heavy particles, described by the Standard Model effective field theory, must be included beyond the leading order. With K. Asteriadis, S. Dawson and P. P. Giardino I computed the next-to-leading-order weak corrections to e<sup>+</sup>e<sup>−</sup> → ZH in this framework.</p>
<p>The same machines need QED predictions of matching quality. M. Schnubel and I calculated the structure functions of the electron and the photon at two loops, which describe the radiation from the colliding beams. I contributed to the FCC Feasibility Study and help to organize the U.S. effort toward a future circular collider. At Brookhaven I also work on searches for new physics at the Electron-Ion Collider, including the use of machine learning to look for anomalous events.</p>""",
      keys=["Asteriadis:2024xuk", "Asteriadis:2024xts", "Schnubel:2025ejl", "Athanasakos:2026cap", "FCC:2025lpp"]),
 dict(id="quantum-information", title="Quantum information at colliders", fig=[(d_qis, "Particles produced in a collision can share a single entangled spin state.")],
      text="""<p>The particles produced in a high-energy collision are quantum-mechanically correlated, and their decay products carry a record of those correlations. A project that I lead, funded by the U.S. Department of Energy from 2026 to 2029, asks which measures of quantum information can be extracted from collider data, how reliably they can be predicted, and whether they sharpen tests of the Higgs and electroweak interactions.</p>""",
      keys=[]),
 dict(id="bsm", title="Neutrinos, dark matter and physics beyond the Standard Model", fig=[
        (d_bsm, "The Sommerfeld effect: repeated exchange of gauge bosons between slow dark matter particles changes their annihilation rate.")],
      text="""<p>If dark matter is the wino, the neutral partner of the W boson in supersymmetric models, its annihilation rate is strongly modified by the exchange of electroweak gauge bosons between the slowly moving particles. This is the Sommerfeld effect. With M. Beneke and K. Urban I computed the potential that governs it at next-to-leading order, and from it the relic abundance of wino dark matter.</p>
<p>Left-right symmetric models extend the electroweak gauge group and predict heavy gauge bosons, doubly charged Higgs bosons and right-handed neutrinos. With J. Gluza and collaborators I studied how precise low-energy data constrain these models at one loop, and how their new particles could be found at the LHC.</p>
<p>My doctoral work at the University of Silesia concerned neutrino oscillations: how non-standard interactions change the states in which neutrinos are produced and detected, and whether experiments could distinguish Dirac from Majorana neutrinos.</p>""",
      keys=["Beneke:2020vff", "Beneke:2019qaa", "Bambhaniya:2013wza", "Chakrabortty:2012pp", "delAguila:2009vv", "Ochman:2007vn"]),
]


def build_research():
    secs = []
    for i, t in enumerate(TOPICS):
        kp = ""
        if t["keys"]:
            lis = "".join(
                f'<li><a href="{pub_url(PUB[k])}">{PUB[k]["title"]}</a><span>{authors_plain(PUB[k])}. '
                f'{esc(PUB[k]["journal"]) if PUB[k].get("journal") else "arXiv:" + PUB[k]["arxiv"]}</span></li>'
                for k in t["keys"])
            kp = f'<div class="keypapers"><h3>Selected papers</h3><ul>{lis}</ul></div>'
        secs.append(f"""<section class="section{' tint' if i % 2 else ''}" id="{t['id']}"><div class="wrap topic">
<div class="figs">{"".join(f'<figure class="fig">{fn()}<figcaption>{cap}</figcaption></figure>' for fn, cap in t['fig'])}</div>
<div><h2>{t['title']}</h2><div class="prose">{t['text']}</div>{kp}</div>
</div></section>""")
    page("research.html", f"Research | {ME}",
         "Research of Robert Szafron: precision collider physics, factorization beyond leading power, QED corrections in flavor and muon physics, bound-state QED, future colliders and physics beyond the Standard Model.",
         "\n".join(secs),
         head="<h1>Research</h1><p>Calculations for experiments from atomic spectroscopy to future colliders, organized by effective field theory.</p>",
         seed=11)


def authors_plain(p):
    return ", ".join(esc(a) for a in p["authors"])


# ---------------------------------------------------------------------- home
def build_home():
    papers = [p for p in pubs if p["cat"] == "paper"][:5]
    recent = [t for t in talks if t.get("thumb")][:3]
    hero = f"""<div class="wrap hero-body">
    <h1>{ME}</h1>
    <p class="lede">Precision calculations in quantum field theory, from atomic spectra to the highest collider energies.</p>
    <p class="where">Physicist in the High Energy Theory Group at Brookhaven National Laboratory</p>
    <div class="hero-links"><a class="btn btn-solid" href="research.html">Research</a><a class="btn btn-line" href="publications.html">Publications</a><a class="btn btn-line" href="talks.html">Talks</a></div>
  </div>
  <ul class="key" aria-label="Legend for the event display">
    <li class="k-hard"><i></i>hard scattering</li><li class="k-coll"><i></i>collinear radiation</li><li class="k-soft"><i></i>soft radiation</li>
  </ul>"""
    body = f"""<section class="section tint"><div class="wrap about">
  <div class="prose">
    <p>I am a theoretical physicist at Brookhaven National Laboratory. I calculate what the Standard Model predicts, with enough precision that a disagreement with experiment would mean something.</p>
    <p>Most of these calculations involve several widely separated energy scales, and the perturbative series then contains large logarithms of their ratios. Effective field theory separates the scales and sums the logarithms. I apply it to Higgs production at the LHC, to rare decays of muons and B mesons, and to the spectra of hydrogen-like atoms. I also work on extending factorization theorems beyond leading power, where the standard methods fail.</p>
    <p>At Brookhaven I help to prepare the physics case for the next generation of colliders, the Future Circular Collider and the Electron-Ion Collider, and I lead a Department of Energy project on quantum information in collider physics.</p>
  </div>
  <div>
    <ul class="facts">
      <li><span class="yr">Since 2021</span><strong>Brookhaven National Laboratory</strong><br>Physicist, High Energy Theory Group</li>
      <li><span class="yr">2019–2020</span><strong>CERN</strong><br>Postdoctoral fellow, Theoretical Physics Department</li>
      <li><span class="yr">2016–2019</span><strong>Technical University of Munich</strong><br>Postdoctoral fellow</li>
      <li><span class="yr">2012–2016</span><strong>University of Alberta</strong><br>Postdoctoral fellow</li>
      <li><span class="yr">2012</span><strong>University of Silesia</strong><br>PhD in physics</li>
    </ul>
    <p class="profiles"><a href="cv.html">Full CV</a><a href="{INSPIRE}">INSPIRE</a><a href="{ORCID}">ORCID</a><a href="{SCHOLAR}">Google Scholar</a></p>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <h2>From atoms to colliders</h2>
  <p class="sub">The problems I work on span thirteen orders of magnitude in energy, from the binding of hydrogen to the collisions of a future collider. Select a band to list the papers in that area.</p>
  <div class="scale-scroll" tabindex="0" role="group" aria-label="Energy scale, scrollable">{scale_svg()}</div>
  <p class="scroll-hint">Scroll sideways to see the whole scale, or choose an area here.</p>
  {area_panels()}
</div></section>

<section class="section tint"><div class="wrap">
  <div class="head-row"><h2>Recent papers</h2><a class="more" href="publications.html">All {len(pubs)} publications</a></div>
  <ul class="pubs">{"".join(pub_item(p) for p in papers)}</ul>
</div></section>

<section class="section"><div class="wrap">
  <div class="head-row"><h2>Recent talks</h2><a class="more" href="talks.html">All {len(talks)} talks, {sum(1 for t in talks if t.get("file"))} with slides</a></div>
  <ul class="deck">{"".join(deck_item(t) for t in recent)}</ul>
</div></section>"""
    page("index.html", f"{ME} | Theoretical physics",
         "Robert Szafron is a theoretical physicist at Brookhaven National Laboratory working on precision collider physics, effective field theory, QCD and QED.",
         body, hero=hero)
    # structured data for search engines
    ld = {"@context": "https://schema.org", "@type": "Person", "name": ME, "url": SITE + "/", "jobTitle": "Physicist",
          "affiliation": {"@type": "Organization", "name": "Brookhaven National Laboratory"},
          "email": "mailto:" + EMAIL, "sameAs": [INSPIRE, ORCID, SCHOLAR, BNL]}
    p = os.path.join(ROOT, "index.html")
    doc = open(p, encoding="utf-8").read().replace(
        "</head>", '<script type="application/ld+json">' + json.dumps(ld) + "</script>\n</head>", 1)
    open(p, "w", encoding="utf-8").write(doc)


# --------------------------------------------------------------- publications
def build_publications():
    counts = {c: sum(1 for p in pubs if p["cat"] == c) for c in ("paper", "report", "proceedings", "thesis")}
    groups, years = [], sorted({p["year"] for p in pubs}, reverse=True)
    for y in years:
        items = "".join(pub_item(p, year=False) for p in pubs if p["year"] == y)
        groups.append(f'<section data-group><h2 class="yearhead">{y}</h2><ul class="pubs">{items}</ul></section>')
    body = f"""<section class="section"><div class="wrap">
  <div class="tools">
    <div class="tabs" role="group" aria-label="Type of publication">
      <button class="tab" type="button" data-show="paper" aria-pressed="true">Papers<span>{counts['paper']}</span></button>
      <button class="tab" type="button" data-show="report" aria-pressed="false">Reports and white papers<span>{counts['report']}</span></button>
      <button class="tab" type="button" data-show="proceedings" aria-pressed="false">Proceedings<span>{counts['proceedings']}</span></button>
      <button class="tab" type="button" data-show="all" aria-pressed="false">Everything<span>{len(pubs)}</span></button>
    </div>
    <input class="search" type="search" placeholder="Search titles, authors, journals" aria-label="Search publications">
  </div>
  <div data-filter-list>{"".join(groups)}</div>
  <p class="empty" hidden>No publication matches. Clear the search or choose another type.</p>
  <p class="sub" style="margin-top:36px">This list was taken from <a href="{INSPIRE}">INSPIRE</a> on {datetime.date.today().strftime('%-d %B %Y')}. INSPIRE has the current record, with citation data.</p>
</div></section>"""
    page("publications.html", f"Publications | {ME}",
         "Publications of Robert Szafron: papers, reports and conference proceedings in theoretical particle physics.",
         body, head="<h1>Publications</h1><p>Papers, collaboration reports and proceedings, newest first.</p>", seed=23)


# --------------------------------------------------------------------- talks
def build_talks():
    n_slides = sum(1 for t in talks if t.get("file"))
    n_conf = sum(1 for t in talks if t["kind"] == "conference")
    body = f"""<section class="section"><div class="wrap">
  <div class="tools">
    <div class="tabs" role="group" aria-label="Type of talk">
      <button class="tab" type="button" data-show="all" aria-pressed="true">All talks<span>{len(talks)}</span></button>
      <button class="tab" type="button" data-show="conference" aria-pressed="false">Conferences<span>{n_conf}</span></button>
      <button class="tab" type="button" data-show="seminar" aria-pressed="false">Seminars<span>{len(talks) - n_conf}</span></button>
      <button class="tab" type="button" data-show="slides" aria-pressed="false">With slides<span>{n_slides}</span></button>
    </div>
    <input class="search" type="search" placeholder="Search titles, meetings, places" aria-label="Search talks">
  </div>
  <ul class="talks" data-filter-list>{"".join(talk_item(t) for t in talks)}</ul>
  <p class="empty" hidden>No talk matches. Clear the search or choose another type.</p>
</div></section>"""
    page("talks.html", f"Talks | {ME}",
         "Conference talks and seminars by Robert Szafron, with slides.",
         body, head=f"<h1>Talks</h1><p>Conference talks and invited seminars since 2009. Slides for {n_slides} of them are kept here.</p>", seed=5)


# ------------------------------------------------------------------------ CV
def rows(items):
    out = []
    for when, what, *note in items:
        n = f'<span class="note">{note[0]}</span>' if note and note[0] else ""
        out.append(f'<li><span class="when">{when}</span><span>{what}{n}</span></li>')
    return '<ul class="rows">' + "".join(out) + "</ul>"


def build_cv():
    S = lambda s: f"<strong>{s}</strong>"
    positions = rows([
        ("2025–present", S("Physicist"), "Physics Department, Brookhaven National Laboratory, USA"),
        ("2023–2024", S("Associate Physicist"), "Physics Department, Brookhaven National Laboratory, USA"),
        ("2021–2022", S("Assistant Physicist"), "Physics Department, Brookhaven National Laboratory, USA"),
        ("2019–2020", S("Postdoctoral Fellow"), "Theoretical Physics Department, CERN, Switzerland"),
        ("2016–2019", S("Postdoctoral Fellow"), "Department of Physics, Technical University of Munich, Germany"),
        ("2012–2016", S("Postdoctoral Fellow"), "Department of Physics, University of Alberta, Canada"),
    ])
    education = rows([
        ("2008–2012", S("PhD with distinction"), "University of Silesia, Poland"),
        ("2005–2008", S("MSc"), "University of Silesia, Poland"),
    ])
    interests = """<ul class="plain">
<li>Precision quantum field theory for collider and intensity-frontier physics</li>
<li>QCD and QED factorization, resummation and higher-order perturbative calculations</li>
<li>Effective field theories and precision phenomenology</li>
<li>Collider, Higgs, electroweak and flavor physics</li>
<li>Muon physics and charged-lepton flavor violation</li>
<li>Bound-state QED and precision atomic physics</li></ul>"""
    grants = ("<h3>External grants</h3>" + rows([
        ("2026–2029", S("Quantum Information Signatures at Colliders"), "Lead PI. U.S. Department of Energy, Quantum Outposts on the Energy and Intensity Frontiers (LAB 26-3565)"),
        ("2011–2013", S("Neutrino oscillations in effective model with non-standard interactions"), "Principal investigator. Polish National Science Centre grant for PhD students"),
    ]) + "<h3>Institutional research funding</h3>" + rows([
        ("2026–2027", S("AI-based new physics searches at the Electron-Ion Collider"), "Lead PI. SBU–BNL Seed Grant for Collaborative Research"),
        ("2026–2028", S("Electroweak and Beyond the Standard Model Studies at the EIC"), "Co-PI. Laboratory Directed Research and Development (LDRD A)"),
        ("2025–2027", S("FCC Center at BNL"), "Co-PI. Project Development"),
        ("2025–2026", S("Uncovering New Laws of Nature at the EIC"), "Co-PI. Laboratory Directed Research and Development (LDRD B 24-075)"),
        ("2023–2026", S("Capturing Leadership at the Future Higgs Factory for BNL"), "Co-PI. Laboratory Directed Research and Development (LDRD A 23-049)"),
    ]) + "<h3>Fellowships and awards</h3>" + rows([
        ("2019", S("PROM Travel Grant")),
        ("2015–2016", S("Intensity Frontier Fellowship"), "Fermilab, USA"),
        ("2009–2012", S("UPGOW PhD Scholarship"), "Financed by the European Union"),
    ]))
    teaching = ("<h3>Invited graduate school lectures</h3>" + rows([
        ("2023", S("Effective field theories for precision computations"), "Lecture series, Higgs Centre School of Theoretical Physics, University of Edinburgh, UK"),
    ]) + "<h3>Student mentorship at Brookhaven</h3>" + rows([
        ("2026", S("Tymothy Mangan"), "Graduate Research Internship Program (GRIP). Machine learning applications for the EIC"),
        ("2025", S("Anna Connelly"), "Science Undergraduate Laboratory Internships (SULI). Physics at future colliders"),
    ]) + "<h3>Theses co-supervised at the Technical University of Munich</h3>" + rows([
        ("2019", S("Viktor Kuschke"), "BSc. Tests of Quantum Electrodynamics with Hydrogen Spectroscopy"),
        ("2018", S("Matthias Zipper"), "MSc. Effects of dimension-six operators of the Standard Model on top quark mass determination at a future lepton collider"),
        ("2017", S("Kai Urban"), "MSc. Bound-state contributions to dark matter freeze-out and annihilation"),
    ]) + "<h3>Courses, Technical University of Munich (teaching assistant)</h3>" + rows([
        ("2018", "General Relativity"), ("2016–2017", "Quantum Field Theory"),
    ]) + "<h3>Courses, University of Silesia (teaching assistant)</h3>" + rows([
        ("2011–2012", "Quantum Mechanics, Algebra"),
        ("2010–2011", "Statistical Methods in Physics, Basics of Computer Science"),
        ("2009–2010", "Introduction to Mathematics, Phenomenology of the Standard Model"),
        ("2008–2009", "Advanced Quantum Mechanics, Neutrino Physics"),
        ("2008–2012", "Instructor, Hands on CERN workshops for high-school students"),
        ("2011–2012", "Interactive teaching materials for the project iCSE (innovative Computing in Science Education)"),
    ]))
    L = lambda url, t: f'<a href="{url}">{t}</a>'
    organizing = ("<h3>Conferences and workshops organized</h3>" + rows([
        ("2026", L("https://indico.bnl.gov/e/loopfest2026", "XXIV LoopFest 2026"), "Brookhaven National Laboratory"),
        ("2025", L("https://indico.cern.ch/event/1462029/", "QCD@LHC 2025"), "Stony Brook (co-chair)"),
        ("2025", L("https://indico.cern.ch/event/1564836/", "U.S. FCC Hackathon"), "Brookhaven National Laboratory"),
        ("2025", L("https://indico.bnl.gov/event/26369/overview", "Brookhaven Forum 2025"), "Co-chair"),
        ("2024", L("https://indico.bnl.gov/event/24891/", "Uncovering New Laws of Nature at the EIC"), "Brookhaven National Laboratory"),
        ("2024", L("https://www.munich-iapbp.de/eft-multi-loop-methods", "EFT and multi-loop methods for advancing precision in collider and gravitational wave physics"), "MIAPbP workshop, Munich"),
        ("2024", L("https://indico.cern.ch/event/1298458/", "FCC Week 2024"), "San Francisco"),
        ("2024", L("https://indico.mit.edu/event/876/", "Second Annual U.S. Future Circular Collider Workshop"), "MIT"),
        ("2023", L("https://indico.cern.ch/event/1244371/", "First Annual U.S. Future Circular Collider Workshop"), "Brookhaven National Laboratory"),
        ("2023", L("https://indico.cern.ch/event/1233329/", "Parton Showers for future e<sup>+</sup>e<sup>−</sup> colliders"), "CERN"),
        ("2023", L("https://indico.bnl.gov/event/20430/", "Brookhaven Forum 2023"), "Co-chair"),
        ("2022", L("https://indico.mitp.uni-mainz.de/event/243/", "Power Expansions on the Lightcone: From Theory to Phenomenology"), "MITP workshop, Mainz"),
        ("2021", L("https://indico.bnl.gov/event/11389/", "Brookhaven Forum 2021"), ""),
    ]) + "<h3>Committees</h3>" + rows([
        ("2026–present", "QCD@LHC, International Advisory Committee"),
        ("2023–2026", "Physics Department Summer Lecture Committee, Brookhaven"),
        ("2023–2025", "Advisory Council of the Associate Laboratory Director for Nuclear and Particle Physics, Brookhaven"),
        ("2022–2026", "EIC Theory Institute, Local Steering Committee"),
        ("2022–2023", "Nuclear and Particle Physics focus group on efficiency, Brookhaven"),
    ]) + "<h3>Peer review</h3>" + """<p><strong>Journals.</strong> Science, Phys. Rev. Lett., Phys. Lett. B, JHEP, Phys. Rev. A, Phys. Rev. D, Eur. Phys. J. C, Eur. Phys. J. Plus, Can. J. Phys., Int. J. Mod. Phys. A, Mod. Phys. Lett. A, Ann. Phys., At. Data Nucl. Data Tables.</p>
<p><strong>Funding agencies.</strong> Swiss National Science Foundation, U.S. Department of Energy.</p>""")
    n_slides = sum(1 for t in talks if t.get("file"))
    output = f"""<p>{sum(1 for p in pubs if p['cat'] == 'paper')} papers, {sum(1 for p in pubs if p['cat'] == 'report')} collaboration reports and white papers, and {sum(1 for p in pubs if p['cat'] == 'proceedings')} conference proceedings: see <a href="publications.html">Publications</a>.</p>
<p>{sum(1 for t in talks if t['kind'] == 'conference')} conference talks and {sum(1 for t in talks if t['kind'] == 'seminar')} invited seminars: see <a href="talks.html">Talks</a>.</p>"""
    sections = [("Positions", positions), ("Education", education), ("Research interests", interests),
                ("Grants and awards", grants), ("Teaching and mentoring", teaching),
                ("Service", organizing), ("Publications and talks", output)]
    body = '<section class="section"><div class="wrap">' + "".join(
        f'<div class="cv-row"><h2>{h}</h2><div>{c}</div></div>' for h, c in sections) + "</div></section>"
    page("cv.html", f"Curriculum vitae | {ME}",
         "Curriculum vitae of Robert Szafron, physicist at Brookhaven National Laboratory.",
         body, head="<h1>Curriculum vitae</h1><p>Physicist, High Energy Theory Group, Brookhaven National Laboratory.</p>", seed=42)


def build_404():
    page("404.html", f"Page not found | {ME}", "Page not found.",
         '<section class="section"><div class="wrap"><div class="prose"><p>This address does not lead anywhere. The <a href="/">home page</a> links to everything on the site.</p></div></div></section>',
         head="<h1>Page not found</h1>", seed=3)
    p = os.path.join(ROOT, "404.html")
    doc = open(p, encoding="utf-8").read()
    for a in ('href="assets/', 'src="assets/', 'href="index.html', 'href="research.html', 'href="publications.html', 'href="talks.html', 'href="cv.html'):
        doc = doc.replace(a, a.replace('="', '="/'))
    open(p, "w", encoding="utf-8").write(doc)


def build_sitemap():
    urls = ["", "research.html", "publications.html", "talks.html", "cv.html"]
    today = datetime.date.today().isoformat()
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "".join(f"  <url><loc>{SITE}/{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(xml)


if __name__ == "__main__":
    build_home(); build_research(); build_publications(); build_talks(); build_cv(); build_404(); build_sitemap()
    print("built", len(pubs), "publications and", len(talks), "talks")
