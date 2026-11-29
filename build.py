#!/usr/bin/env python3
"""Builds the static Lyric Solutions site. Run: python3 build.py  then  python3 -m http.server 8123"""
import os, re, random, time
VER = int(time.time())

ROOT = os.path.dirname(os.path.abspath(__file__))
CAL = "https://calendly.com/lyricsolutions/introductions_and_salesforce_plans"
FOOT_ORDER = ["implementation", "analysis", "platform", "marketing", "training", "managed"]
REVIEWS_URL = "https://appexchange.salesforce.com/consulting"  # TODO(Tony): replace with the Lyric Solutions AgentExchange listing URL
PHONE = "1-312-971-2225"
BLUE, INK = "#0d3f88", "#0b0f1a"

NAV = [("what-we-do.html", "What We Do"), ("who-we-help.html", "Who We Help"),
       ("approach.html", "How We Work"), ("about.html", "About")]

# ---- real music notation ------------------------------------------------------
# Each note is drawn in a 110x140 box (viewBox -25 0 110 140) with the notehead centred on (30,70).
def note_inner(kind, d="up", c=INK, c2=BLUE):
    hx, hy = 30, 70
    up = d == "up"
    sx = hx + 11.2 if up else hx - 14.4          # stem x (centre)
    s = 1 if up else -1                           # +1: flags hang down from a top stem

    def head(x, y, filled=True):
        if filled:
            return f'<ellipse cx="{x}" cy="{y}" rx="14.5" ry="10" transform="rotate(-22 {x} {y})" fill="{c}"/>'
        return (f'<ellipse cx="{x}" cy="{y}" rx="12.5" ry="8" transform="rotate(-22 {x} {y})" '
                f'fill="none" stroke="{c}" stroke-width="5"/>')

    def stem(x, y, length=59):
        top = y - 3 - length if up else y + 3
        return f'<rect x="{x-1.8:.1f}" y="{top}" width="3.6" height="{length}" fill="{c}"/>'

    def tip(x, y):                                # far end of the stem
        return (x, y - 62) if up else (x, y + 62)

    def flag(x, y0):
        return (f'<path d="M{x-1.8:.1f} {y0} c2 {s*14} 22 {s*18} 20 {s*44} '
                f'c-3 {-s*12} -9 {-s*16} -20 {-s*22}z" fill="{c2}"/>')

    if kind == "whole":
        return head(hx, hy, False)
    if kind == "half":
        return head(hx, hy, False) + stem(sx, hy)
    if kind == "quarter":
        return head(hx, hy) + stem(sx, hy)
    if kind == "eighth":
        _, y0 = tip(sx, hy)
        return head(hx, hy) + stem(sx, hy) + flag(sx, y0)
    if kind == "sixteenth":
        _, y0 = tip(sx, hy)
        return head(hx, hy) + stem(sx, hy) + flag(sx, y0) + flag(sx, y0 + s * 13)
    if kind == "pair":                            # two beamed eighths
        hy2 = hy - 8 if up else hy + 6
        sx2 = sx + 38
        _, y1 = tip(sx, hy)
        _, y2 = tip(sx2, hy2)
        th = 8
        a, b = (y1, y2) if up else (y1, y2)
        beam = (f'<polygon points="{sx-1.8:.1f},{y1} {sx2+1.8:.1f},{y2} {sx2+1.8:.1f},{y2+(th if up else -th)} '
                f'{sx-1.8:.1f},{y1+(th if up else -th)}" fill="{c2}"/>')
        return head(hx, hy) + head(hx + 38, hy2) + stem(sx, hy) + stem(sx2, hy2) + beam
    raise ValueError(kind)

def note_svg(kind, d="up", c=INK, c2=BLUE, style=""):
    return (f'<svg viewBox="-25 0 110 140" aria-hidden="true" style="{style}">'
            f'{note_inner(kind, d, c, c2)}</svg>')

def art_notes(items, w=200, h=140, s=0.6, c2=BLUE):
    """Five staff lines with notes sitting on them. items: (kind, line 0-4, x fraction)."""
    ys = [h * (0.18 + 0.16 * i) for i in range(5)]
    ls = "".join(f'<line x1="0" x2="{w}" y1="{y:.0f}" y2="{y:.0f}" stroke="currentColor" stroke-width="1.4" opacity=".5"/>' for y in ys)
    hn, wn = 140 * s, 110 * s
    out = ""
    for kind, li, xf in items:
        d = "down" if li <= 2 else "up"
        inner = note_inner(kind, d, "currentColor", c2)
        out += (f'<svg x="{w*xf - wn/2:.0f}" y="{ys[li] - hn/2:.0f}" width="{wn:.0f}" height="{hn:.0f}" '
                f'viewBox="-25 0 110 140" overflow="visible">{inner}</svg>')
    return f'<svg viewBox="0 0 {w} {h}" aria-hidden="true">{ls}{out}</svg>'

EDGE = {  # (kind, stem, side, top %, size, rotation, px outside the card edge)
    1: [("eighth", "up", "L", 6, 110, -14, -22), ("quarter", "down", "L", 42, 80, 10, 54), ("pair", "up", "L", 70, 120, -8, -8),
        ("pair", "down", "R", 52, 150, 10, -22), ("quarter", "up", "R", 4, 80, 18, 64), ("half", "up", "R", 80, 95, -12, 30)],
    2: [("sixteenth", "down", "R", 10, 120, 12, -22), ("half", "up", "L", 60, 100, -10, -22), ("pair", "up", "L", 4, 140, 8, 50),
        ("quarter", "up", "R", 54, 90, -6, 58), ("whole", "up", "L", 36, 70, 0, 96), ("eighth", "down", "R", 82, 110, 14, 14)],
    3: [("whole", "up", "L", 16, 90, 0, -22), ("eighth", "down", "R", 60, 130, -12, -22), ("quarter", "up", "L", 64, 90, 14, 60),
        ("pair", "up", "R", 6, 130, 8, 70), ("sixteenth", "down", "L", 36, 100, -9, 8), ("half", "up", "R", 84, 90, 12, 26)],
}

def edge(i):
    """Notes that travel with a card and sit around it (some tucked under its edge, some out in the margin)."""
    html = ""
    for kind, d, side, t, size, rot, out in EDGE[i]:
        pos = f"right:calc(100% + {out}px)" if side == "L" else f"left:calc(100% + {out}px)"
        html += (f'<div class="edge" style="top:{t}%;{pos};width:{size*110/140:.0f}px;height:{size}px;transform:rotate({rot}deg)">'
                 f'{note_svg(kind, d, "currentColor", "currentColor", "width:100%;height:100%")}</div>')
    return html

def bgnotes(color, seed=1, n=3):
    """Static, monochrome notes used as quiet background texture inside the stack cards."""
    return scatter(color, seed, n, 80, 220, (-8, 92), (-10, 86), (.07, .14), "bgnotes")

def scatter(color, seed, n, smin, smax, xr, yr, opr, cls):
    """Randomly (but repeatably) scatter monochrome notes."""
    rnd = random.Random(seed)
    kinds = ["whole", "half", "quarter", "eighth", "sixteenth", "pair"]
    html = ""
    for _ in range(n):
        kind, d = rnd.choice(kinds), rnd.choice(["up", "down"])
        size = rnd.randint(smin, smax)
        l, t = rnd.uniform(*xr), rnd.uniform(*yr)
        rot, op = rnd.uniform(-28, 28), rnd.uniform(*opr)
        html += (f'<div style="position:absolute;left:{l:.1f}%;top:{t:.1f}%;width:{size*110/140:.0f}px;height:{size}px;'
                 f'transform:rotate({rot:.0f}deg);opacity:{op:.3f}">{note_svg(kind, d, "currentColor", "currentColor", "width:100%;height:100%")}</div>')
    return f'<div class="{cls}" style="color:{color}" aria-hidden="true">{html}</div>'

def shape(kind, c1=INK, c2=BLUE):                # simple shapes kept for the Approach stepper
    s = {
        "ring": f'<circle cx="40" cy="40" r="24" fill="none" stroke="{c1}" stroke-width="10"/>',
        "note": f'<rect x="46" y="10" width="7" height="48" fill="{c1}"/><circle cx="38" cy="58" r="14" fill="{c1}"/>',
        "stripes": "".join(f'<rect x="{8+i*16}" y="12" width="9" height="56" fill="{c2 if i%2 else c1}"/>' for i in range(4)),
        "half": f'<path d="M12 56a28 28 0 0 1 56 0z" fill="{c2}"/>',
    }[kind]
    return f'<svg viewBox="0 0 80 80" aria-hidden="true">{s}</svg>'

def inner(svg):
    return svg.split(">", 1)[1].rsplit("</svg>", 1)[0]

# Service metadata; staff position is only used in the homepage score.
# (id, title, one-liner, staff line used on the homepage score)
SERVICES = [
    ("implementation", "Salesforce Implementation", "Roadmapped around your growth plan", 2),
    ("platform", "Platform App Development", "Custom apps on the Salesforce platform", 0),
    ("training", "Training for Teams and Admins", "For teams and admins", 3),
    ("managed", "Managed Services", "Ongoing admin and improvement", 1),
    ("marketing", "Marketing Automation", "Marketing Cloud Account Engagement", 4),
    ("analysis", "Business Analysis & Tech Evaluation", "Process analysis and tech evaluation", 2),
]


# Album-cover colours: break the brand palette on purpose and follow each service across the site.
COLOR = {"implementation": "#F25C3B", "platform": "#7B5CF0", "training": "#1FB58F",
         "managed": "#F2B632", "marketing": "#E8478B", "analysis": "#2F8BEA"}
COVER_TITLE = {"implementation": "Salesforce Implementation", "platform": "Salesforce App Development", "training": "Salesforce Training",
               "managed": "Managed Services", "marketing": "Marketing Automation", "analysis": "Business & Technology Consulting"}

def shade(hex_, f):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    if f <= 1:
        r, g, b = (int(v * f) for v in (r, g, b))
    else:
        t = f - 1
        r, g, b = (int(v + (255 - v) * t) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"

CREAM, INK_ = "#f3ede0", "#0b0f1a"

def T(x, y, text, size, cls, fill=CREAM, anchor="start", extra=""):
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" fill="{fill}" style="font-size:{size}px" {extra}>{text}</text>'

def fit(base, avail, text, k):
    return round(min(base, avail / (k * max(len(text), 1))), 1)

def cutout(n, shape):
    """A die-cut opening: black interior with a lit edge, like the slot on a real sleeve."""
    return shape.replace("FILL", "#060608")

def sleeve(n, base, grade, tex, cuts, typ):
    return (f'<span class="sleeve s{n}">{base}<i class="grade" style="{grade}"></i><i class="tex {tex}"></i>'
            f'<svg class="cshape" viewBox="0 0 200 200" aria-hidden="true">{cuts}{typ}</svg>'
            f'<i class="cgrain"></i><i class="cgloss"></i></span>')

ART = "LYRIC SOLUTIONS"

def cover_sleeve(n, sid):
    """Tony's cover art (cropped from his mock-up): titles and the Lyric Solutions credit are part of the image."""
    return (f'<span class="sleeve s{n}"><img class="cimg tony" src="assets/covers/tony-{n+1}.jpg" alt="{COVER_TITLE[sid]}" loading="lazy">'
            '<i class="cgloss"></i></span>')

def cover_sleeve_old(n, sid):
    """Six different albums. The 'LYRIC SOLUTIONS' credit is always small; the service title is the hero."""
    title = COVER_TITLE[sid].upper()
    words = title.split()
    l1, l2 = (words[0], " ".join(words[1:])) if len(words) > 1 else (words[0], "")
    credit = lambda x, y, fill, anchor="start", cls="osw": T(x, y, ART, 7.5, cls, fill, anchor, 'letter-spacing=".24em"')
    if n == 0:   # scratched school-desk wood, pencil slot and thumb hole
        base = '<img class="cimg raw" src="assets/covers/wood.jpg" alt="" loading="lazy">'
        grade = "background:#e8832a;mix-blend-mode:color;opacity:.9"
        slot = ('<rect x="46" y="9" width="116" height="15" rx="7.5" fill="FILL" stroke="rgba(255,255,255,.3)" stroke-width=".8"/>'
                '<circle cx="198" cy="16" r="13" fill="FILL" stroke="rgba(255,255,255,.3)" stroke-width=".8"/>')
        sz = fit(34, 164, max(l1, l2, key=len), .5)
        typ = credit(14, 44, CREAM) + T(188, 162, l1, sz, "osw b", CREAM, "end") + T(188, 162 + sz + 3, l2, sz, "osw b", CREAM, "end")
        return sleeve(n, base, grade, "tex-paper", cutout(n, slot), typ)
    if n == 1:   # two-tone blocks
        v = "#7B5CF0"
        base = (f'<svg class="cbase" viewBox="0 0 200 200" preserveAspectRatio="none"><rect width="200" height="200" fill="{v}"/>'
                f'<rect width="200" height="136" fill="#ece6d6"/></svg>')
        sz = fit(46, 168, max(l1, l2, key=len), .5)
        typ = (credit(16, 24, INK_) + T(16, 80, l1, sz, "osw b", INK_) + T(16, 80 + sz + 4, l2, sz, "osw b", INK_))
        return sleeve(n, base, "background:transparent", "tex-linen", "", typ)
    if n == 2:   # green: studio microphone photograph
        base = '<img class="cimg raw" src="assets/covers/mic.jpg" alt="" loading="lazy">'
        grade = "background:#1FB58F;mix-blend-mode:color;opacity:.95"
        sz = fit(34, 172, max(l1, l2, key=len), .6)
        typ = credit(14, 22, "#d9f5e8") + T(14, 160, l1, sz, "ser", "#d9f5e8") + T(14, 160 + sz + 3, l2, sz, "ser", "#d9f5e8")
        return sleeve(n, base, grade, "tex-paper", "", typ)
    if n == 3:   # moody turntable photograph, thumb notch cut into the top edge
        base = '<img class="cimg raw" src="assets/covers/vinyl.jpg" alt="" loading="lazy">'
        grade = "background:linear-gradient(160deg,#f2b632,#7a3d0b);mix-blend-mode:color;opacity:.95"
        notch = ('<path d="M76 -1a24 24 0 0 0 48 0z" fill="FILL" stroke="rgba(255,255,255,.3)" stroke-width=".8"/>'
                 '<path d="M82 0a18 18 0 0 0 36 0" fill="none" stroke="rgba(255,255,255,.18)" stroke-width=".6"/>'
                 '<path d="M88 0a12 12 0 0 0 24 0" fill="none" stroke="rgba(255,255,255,.12)" stroke-width=".6"/>')
        sz = fit(34, 172, l2, .72)
        typ = credit(14, 22, "#fbe9bf", cls="wide") + T(14, 156, l1, sz, "wide", "#fbe9bf") + T(14, 156 + sz + 3, l2, sz, "wide", "#fbe9bf")
        return sleeve(n, base, grade, "tex-paper", cutout(n, notch), typ)
    if n == 4:   # concert crowd, printed halftone, side opening
        base = '<img class="cimg raw" src="assets/covers/crowd.jpg" alt="" loading="lazy">'
        grade = "background:#e8478b;mix-blend-mode:color;opacity:.95"
        side = '<rect x="188" y="46" width="22" height="86" rx="8" fill="FILL" stroke="rgba(255,255,255,.3)" stroke-width=".8"/>'
        sz = fit(44, 164, l1, .5)
        typ = (T(100, 62, l1, sz, "osw b", "#fff1f6", "middle") + T(100, 62 + sz + 2, l2, fit(44, 164, l2, .5), "osw b", "#fff1f6", "middle") +
               credit(14, 190, "#fff1f6"))
        return sleeve(n, base, grade, "tex-halftone", cutout(n, side), typ)
    # n == 5: muted monochrome console photograph, big title running across the bottom
    base = '<img class="cimg raw muted" src="assets/covers/console.jpg" alt="" loading="lazy">'
    grade = "background:#244f8f;mix-blend-mode:color;opacity:.92"
    tape = '<g transform="rotate(-38 22 14)"><rect x="-14" y="2" width="70" height="24" fill="#e9dfc2" opacity=".82"/><rect x="-14" y="2" width="70" height="24" fill="none" stroke="rgba(0,0,0,.12)"/></g>'
    ls = ["BUSINESS &", "TECHNOLOGY", "CONSULTING"]
    sz = fit(34, 178, "TECHNOLOGY", .5)
    typ = (credit(186, 18, CREAM, "end") + "".join(T(10, 122 + k * (sz + 2), x, sz, "osw b", CREAM) for k, x in enumerate(ls)) + tape)
    shade_ = ('<defs><linearGradient id="shd5" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06142c" stop-opacity="0"/>'
              '<stop offset="1" stop-color="#06142c" stop-opacity=".85"/></linearGradient></defs><rect y="70" width="200" height="130" fill="url(#shd5)"/>')
    return sleeve(n, base, grade, "tex-paper", shade_, typ)

def svc_anim(sid, color):
    """Small, simple looping animation per service (colour comes from --c)."""
    o = f'<svg class="an" style="--c:{color}" viewBox="0 0 320 220" aria-hidden="true">'
    if sid == "implementation":
        p = "M30 170C80 170 80 60 140 60S200 160 250 160S290 80 295 50"
        nodes = "".join(f'<circle class="an-n n{k}" cx="{x}" cy="{y}" r="9"/>' for k, (x, y) in enumerate([(30, 170), (140, 60), (250, 160), (295, 50)]))
        return (o + f'<path d="{p}" class="an-ghost"/><path id="p-{sid}" class="an-draw" pathLength="1" d="{p}"/>{nodes}'
                f'<circle r="7" class="an-dot"><animateMotion dur="6s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;.75;1"><mpath href="#p-{sid}"/></animateMotion></circle></svg>')
    if sid == "platform":
        sq = "".join(f'<rect class="an-sq" style="animation-delay:{(i%3 + i//3)*.35:.2f}s" x="{80+(i%3)*62}" y="{28+(i//3)*58}" width="52" height="48" rx="10"/>' for i in range(9))
        return o + sq + "</svg>"
    if sid == "training":
        people = "".join(f'<g class="an-p" style="animation-delay:{k*.5}s"><circle cx="{x}" cy="86" r="16"/><path d="M{x-26} 150a26 26 0 0 1 52 0z"/></g>' for k, x in enumerate((80, 160, 240)))
        return o + '<circle class="an-ring" cx="160" cy="118" r="30"/><circle class="an-ring r2" cx="160" cy="118" r="30"/>' + people + "</svg>"
    if sid == "managed":
        return (o + '<circle class="an-spin" cx="160" cy="110" r="68"/><circle class="an-spin rev" cx="160" cy="110" r="44"/>'
                '<path class="an-check" pathLength="1" d="M136 112l17 17 33-37"/></svg>')
    if sid == "marketing":
        dots = "".join(f'<circle class="an-fly" style="--dx:{dx}px;--dy:{dy}px;animation-delay:{k*.3}s" cx="160" cy="110" r="6"/>'
                       for k, (dx, dy) in enumerate([(120, 0), (84, 84), (0, 96), (-84, 84), (-120, 0), (-84, -84), (0, -96), (84, -84)]))
        return o + '<circle class="an-ring" cx="160" cy="110" r="26"/><circle class="an-ring r2" cx="160" cy="110" r="26"/>' + dots + '<circle class="an-core" cx="160" cy="110" r="22"/></svg>'
    bars = "".join(f'<rect class="an-bar" style="animation-delay:{k*.2}s" x="{48+k*40}" y="{180-h}" width="26" height="{h}" rx="4"/>' for k, h in enumerate([50, 90, 70, 120, 100, 140]))
    return o + bars + '<line x1="30" x2="290" y1="181" y2="181" class="an-ghost"/><rect class="an-scan" x="30" y="30" width="3" height="152"/></svg>'

def page(filename, title, desc, body, active="", promo=True):
    nav = "".join(f'<a href="{h}" class="{"on" if h == active else ""}">{l}</a>' for h, l in NAV)
    nav += f'<a class="talk" href="{CAL}" target="_blank" rel="noopener">Let’s Talk</a>'
    foot_nav = "".join(f'<a href="{h}">{l}</a>' for h, l in NAV)
    foot_svc = "".join(f'<a href="service-{sid}.html">{COVER_TITLE[sid]}</a>' for sid in FOOT_ORDER)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Lyric Solutions</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800;900&family=Oswald:wght@500;600;700&family=DM+Serif+Display&family=Caveat:wght@600;700&display=swap" rel="stylesheet">
<script>try{{if(sessionStorage.getItem("lsSeen"))document.documentElement.classList.add("no-loader")}}catch(e){{}}</script>
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="stylesheet" href="assets/styles.css?v={VER}">
<script defer src="assets/main.js?v={VER}"></script>
</head>
<body>
<div id="loader" aria-hidden="true"><div class="vinyl"><svg class="v-disc" viewBox="0 0 200 200"><circle cx="100" cy="100" r="99" fill="#0b0b10"/><circle cx="100" cy="100" r="34" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="38" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="42" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="46" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="50" fill="none" stroke="rgba(255,255,255,0.13)" stroke-width=".7"/><circle cx="100" cy="100" r="54" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="58" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="62" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="66" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="70" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="74" fill="none" stroke="rgba(255,255,255,0.13)" stroke-width=".7"/><circle cx="100" cy="100" r="78" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="82" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="86" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="90" fill="none" stroke="rgba(255,255,255,0.13)" stroke-width=".7"/><circle cx="100" cy="100" r="94" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width=".7"/><circle cx="100" cy="100" r="30" fill="#0d3f88"/><circle cx="100" cy="100" r="26" fill="none" stroke="rgba(255,255,255,.35)" stroke-width=".7"/><text x="100" y="97" text-anchor="middle" font-family="Figtree,sans-serif" font-weight="900" font-size="7.5" fill="#fff">LYRIC</text><text x="100" y="106" text-anchor="middle" font-family="Figtree,sans-serif" font-weight="900" font-size="7.5" fill="#fff">SOLUTIONS</text><circle cx="100" cy="100" r="2.6" fill="#0b0b10"/></svg><i class="v-sheen"></i></div><p class="pct"><span id="pct">0</span>%</p></div><noscript><style>#loader{{display:none}}</style></noscript>
<header class="site-header">
  <a class="logo" href="index.html" aria-label="Lyric Solutions home"><img src="assets/logo.png" alt="Lyric Solutions — CRM Tuned for Performance"></a>
  <nav class="main-nav" id="nav">{nav}</nav>
  <button class="burger" aria-label="Menu" aria-controls="nav" aria-expanded="false"><span></span><span></span></button>
</header>
<div class="piano" aria-hidden="true"></div>
{PROMO if promo else ""}
<main>
{body}
</main>
<footer class="foot" data-dk>
  <div class="foot-top">
    <span class="foot-bar" aria-hidden="true"></span>
    <h2 class="foot-big">Let’s talk.</h2>
    <p class="foot-sub">Tell us what you’re trying to solve.</p>
    <p class="foot-body">We’ll talk through your goals, share our perspective, and figure out the right next step together.</p>
    <div class="foot-pills"><a class="pill solid" href="{CAL}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01" stroke-width="2.6"/></svg>Schedule a time</a><span class="foot-call">Prefer to call? <a href="tel:+13129712225">{PHONE}</a></span></div>
  </div>
  <div class="foot-bot">
    <div class="foot-cols">
      <div><h4>Explore</h4>{foot_nav}</div>
      <div><h4>Services</h4>{foot_svc}</div>
      <div><h4>Follow</h4><a href="https://www.linkedin.com/company/lyricsolutions/" target="_blank" rel="noopener">LinkedIn</a></div>
    </div>
    <div class="foot-small"><span>© 2026 Lyric Data Solutions LLC</span><span>CRM Tuned for Performance</span></div>
    <div class="piano-strip" aria-hidden="true"></div>
  </div>
</footer>
</body>
</html>"""
    with open(os.path.join(ROOT, filename), "w") as f:
        f.write(html)

PROMO = (f'<aside class="promo" id="promo" aria-label="Schedule an intro call"><button class="x" type="button" aria-label="Dismiss">×</button>'
         f'<div class="pc">{cover_sleeve(0, "implementation")}</div>'
         f'<div class="pt"><p class="pe">Free intro call</p><h2>Let’s tune your Salesforce</h2>'
         f'<a class="pcta" href="{CAL}" target="_blank" rel="noopener">Schedule time</a></div></aside>')

def inline_cta(h="Looking for a Salesforce team that speaks your language?"):
    return f'<section class="cta-inline" data-dk><h2>{h}</h2><a class="btn" href="{CAL}" target="_blank" rel="noopener">Schedule time to talk</a></section>'

clients = ["Ethos Labs", "Eon Clinics", "Purdy Products", "W8LESS", "ACO", "University of Southern California",
           "Twenty & Oak", "Cogknition", "GES", "goodcounsel", "Mediamint"]
# Industries are shown on hover. Left blank where not yet verified (Ethos Labs, W8LESS).
INDUSTRY = {"W8LESS": "Business strategy consulting", "Eon Clinics": "Dental implants", "Purdy Products": "Foodservice cleaning supplies", "ACO": "Commercial real estate",
            "University of Southern California": "Higher education", "Twenty & Oak": "Hardwood & vinyl flooring",
            "Cogknition": "Analytics & market research", "GES": "Trade show & exhibition management",
            "goodcounsel": "Legal services", "Mediamint": "Revenue operations"}

def slug(n):
    return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")

def clients_block():
    # Drop a logo at assets/clients/<slug>.png (or .svg) and it replaces the text automatically.
    tiles = "".join(
        f'<div class="logo-tile"><img src="assets/clients/{slug(c)}.png" alt="{c}" loading="lazy" '
        f'onerror="var e=[\'.svg\',\'.jpg\'],t=+this.dataset.t||0;if(t<e.length){{this.dataset.t=t+1;this.src=this.src.replace(/\\.(png|svg|jpg)$/,e[t])}}else this.remove()"><span class="fb">{c}</span>'
        f'<span class="hv"><b>{c}</b>{"<i>" + INDUSTRY[c] + "</i>" if c in INDUSTRY else ""}</span></div>'
        for c in clients)
    return f"""<section class="clients">
  <h2 class="reveal">Trust built through collaboration</h2>
  <p class="sub reveal">Healthcare, life sciences and growth-minded companies rely on Lyric to put Salesforce to work.</p>
  <div class="logo-grid">{tiles}</div>
</section>"""

def video(name):
    return (f'<video class="vid" muted loop playsinline autoplay preload="metadata">'
            f'<source src="assets/media/{name}.mp4" type="video/mp4"></video>')

# ---------------------------------------------------------------- HOME ------
import math
fan_items = ""
TILT = [-4, 3, -2, 4, -3, 2]
for n, (i, t, one, li) in enumerate(SERVICES):
    fan_items += (f'<a class="cover" href="service-{i}.html" style="--x:{n-2.5:.2f};--r:{TILT[n]}deg" aria-label="{t}">'
                  f'<span class="tilt">{cover_sleeve(n, i)}</span><span class="clbl">{COVER_TITLE[i]}</span></a>')
cards = fan_items

badge = ('<div class="badge" aria-hidden="true"><svg viewBox="0 0 100 100"><defs><path id="c" d="M50 50m-38 0a38 38 0 1 1 76 0a38 38 0 1 1-76 0"/></defs>'
         '<text><textPath href="#c" textLength="236" lengthAdjust="spacing">CERTIFIED SALESFORCE PARTNER · </textPath></text></svg><img src="assets/salesforce-partner.png" alt="" width="60" height="64"></div>')

# Animated "strategy to launch" roadmap for the first stack card
anim = """<svg class="roadmap" viewBox="0 0 400 300" aria-hidden="true">
  <g stroke="currentColor" stroke-width="1" opacity=".18"><line x1="0" x2="400" y1="60" y2="60"/><line x1="0" x2="400" y1="110" y2="110"/><line x1="0" x2="400" y1="160" y2="160"/><line x1="0" x2="400" y1="210" y2="210"/><line x1="0" x2="400" y1="260" y2="260"/></g>
  <path d="M60 230C90 130 120 100 150 120S220 230 250 190S320 80 340 70" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="3 7" opacity=".35"/>
  <path id="rp" class="draw" pathLength="1" d="M60 230C90 130 120 100 150 120S220 230 250 190S320 80 340 70" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
  <g class="nd n0"><circle cx="60" cy="230" r="11" fill="#fff"/><text x="60" y="262" text-anchor="middle">STRATEGY</text></g>
  <g class="nd n1"><circle cx="150" cy="120" r="11" fill="#fff"/><text x="150" y="98" text-anchor="middle">DESIGN</text></g>
  <g class="nd n2"><circle cx="250" cy="190" r="11" fill="#fff"/><text x="250" y="222" text-anchor="middle">BUILD</text></g>
  <g class="nd n3"><circle cx="340" cy="70" r="11" fill="#6e9be0"/><text x="340" y="48" text-anchor="middle">LAUNCH</text></g>
  <circle r="7" fill="#6e9be0"><animateMotion dur="8s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;.75;1"><mpath href="#rp"/></animateMotion></circle>
</svg>"""

# Generic animated dashboard (no vendor branding) for the managed-services card
bars = "".join(f'<rect class="bar" x="{150+i*24}" y="{230-h}" width="14" height="{h}" rx="3" style="animation-delay:{i*.15:.2f}s"/>'
               for i, h in enumerate([40, 70, 55, 95, 80, 120, 105, 140]))
dash = f"""<svg class="dash" viewBox="0 0 400 300" aria-hidden="true">
  <rect x="14" y="14" width="372" height="272" rx="14" fill="currentColor" opacity=".10"/>
  <circle cx="34" cy="32" r="4" fill="currentColor" opacity=".5"/><circle cx="48" cy="32" r="4" fill="currentColor" opacity=".5"/><circle cx="62" cy="32" r="4" fill="currentColor" opacity=".5"/>
  <g fill="currentColor" opacity=".25"><rect x="30" y="56" width="70" height="8" rx="4"/><rect x="30" y="76" width="54" height="8" rx="4"/><rect x="30" y="96" width="62" height="8" rx="4"/><rect x="30" y="116" width="48" height="8" rx="4"/></g>
  <g fill="currentColor" opacity=".16"><rect x="118" y="50" width="76" height="46" rx="8"/><rect x="204" y="50" width="76" height="46" rx="8"/><rect x="290" y="50" width="76" height="46" rx="8"/></g>
  <g fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round"><polyline class="spark" pathLength="1" points="126,86 144,78 160,82 178,66"/><polyline class="spark" pathLength="1" points="212,84 228,70 246,76 264,62"/><polyline class="spark" pathLength="1" points="298,80 316,72 332,76 352,58"/></g>
  <g fill="#fff">{bars}</g>
  <line x1="140" x2="360" y1="231" y2="231" stroke="currentColor" opacity=".4"/>
  <circle cx="82" cy="205" r="30" fill="none" stroke="currentColor" opacity=".25" stroke-width="10"/>
  <circle class="ring" cx="82" cy="205" r="30" fill="none" stroke="#6e9be0" stroke-width="10" stroke-linecap="round" pathLength="1" transform="rotate(-90 82 205)"/>
</svg>"""

# Heartbeat that resolves into a note: healthcare rhythm meets music
_ecg_path = "M0 150L80 150L100 150L116 118L132 176L150 56L170 214L188 150L250 150L268 134L286 150L330 150"
_pop = note_inner("pair", "up", "currentColor", BLUE)
ecg = f"""<svg class="ecg" viewBox="0 0 400 300" aria-hidden="true">
  <g stroke="currentColor" stroke-width="1" opacity=".2">{"".join(f'<line x1="0" x2="400" y1="{60+i*45}" y2="{60+i*45}"/>' for i in range(5))}</g>
  <path d="{_ecg_path}" fill="none" stroke="currentColor" stroke-width="2" opacity=".22"/>
  <path id="ep" class="draw" pathLength="1" d="{_ecg_path}" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  <circle r="6" fill="#0d3f88"><animateMotion dur="5s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;.7;1"><mpath href="#ep"/></animateMotion></circle>
  <svg class="pop" x="316" y="55" width="77" height="98" viewBox="-25 0 110 140" overflow="visible">{_pop}</svg>
</svg>"""

# Quiet monochrome music texture for the hero background (record grooves + equaliser bars + grunge)
_rings = "".join(f'<circle cx="200" cy="200" r="{r}" fill="none" stroke="currentColor" stroke-width="{1.1 if r % 20 == 0 else .55}"/>' for r in range(62, 199, 4))
HERO_REC = (f'<svg class="rec" viewBox="0 0 400 400"><circle cx="200" cy="200" r="199" fill="none" stroke="currentColor" stroke-width="2"/>{_rings}'
            '<circle cx="200" cy="200" r="52" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="200" cy="200" r="44" fill="none" stroke="currentColor" stroke-width=".8"/>'
            '<circle cx="200" cy="200" r="5" fill="currentColor"/><path d="M70 120A150 150 0 0 1 150 56" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" opacity=".6"/></svg>')
_bars = "".join(
    f'<rect x="{i*12}" y="{150 - h:.0f}" width="6" height="{h:.0f}" rx="3"/>'
    for i, h in enumerate(18 + 112 * abs(math.sin(i * .41) * math.cos(i * .13 + 1) * .7 + math.sin(i * .9) * .3) for i in range(56)))
HERO_EQ = f'<svg class="eq" viewBox="0 0 672 150" preserveAspectRatio="xMaxYMax slice" fill="currentColor">{_bars}</svg>'

# ---- homepage, per Tony's Nov 28 direction: Hero, What We Do, How We Work, Who We Help, Client Experience ----
WWD = [("implementation", "Built around your growth plan"),
       ("analysis", "Clarify needs to choose best-fit solutions"),
       ("platform", "Custom solutions for unique business needs"),
       ("marketing", "Salesforce marketing automation for stronger engagement"),
       ("training", "Practical training for teams and admins"),
       ("managed", "Keep Salesforce aligned with your evolving needs")]
# Convention: noteheads below the middle line take stems up, above it stems down. Rows (0 = top line):
WWD_HEAD = {"up": [3, 4, 3], "down": [1, 0, 1]}
wwd = ""
for n, (sid, desc) in enumerate(WWD):
    d = "up" if n % 2 == 0 else "down"
    li = WWD_HEAD[d][n // 2]
    wwd += (f'<li class="mv {d}" style="--n:{n};--hl:{li}"><a class="mv-t" href="service-{sid}.html"><span class="mv-k">0{n+1}</span>'
            f'<b>{COVER_TITLE[sid]}</b><span class="mv-d">{desc}</span></a>'
            f'<i class="mv-line" aria-hidden="true"></i><i class="mv-dot" aria-hidden="true"></i>'
            f'<span class="mv-note" aria-hidden="true">{note_svg("eighth", d, "#0d3f88", "#0d3f88")}</span></li>')
staff_lines = "".join(f'<i style="--l:{k}"></i>' for k in range(5))

HW = [("navy", "Straight answers.", "Clear recommendations. Honest guidance.", "We tell you what we recommend and why—including when there’s a simpler or better way."),
      ("green", "Practical solutions.", "Shaped around your business.", "We ask the right questions, work through what’s missing, and involve you in the decisions that matter."),
      ("brick", "Built to work.", "Ownership through the finish line.", "We handle the details, test the solution, and help your team put it to work.")]
hw = "".join(f'<article class="hw-c {c} reveal"><i class="hw-bar" aria-hidden="true"></i><h3>{t}</h3><p class="hw-s">{sub}</p><p class="hw-b">{b}</p></article>' for c, t, sub, b in HW)

VIDS = [("real-estate", "Real Estate &amp; Land", "assets/media/who/real-estate.jpg", "Two property professionals reviewing a land map in a field"),
        ("financial-services", "Financial Services", "assets/media/who/financial-services.svg", "An advisor reviewing a plan with two clients"),
        ("manufacturing", "Manufacturing", "assets/media/who/manufacturing.svg", "An operations lead and an employee reviewing production information")]
vstage = "".join(
    f'<video class="wv" data-i="{i}" muted loop playsinline preload="{"auto" if i == 0 else "none"}" poster="{p}" aria-label="{al}" tabindex="-1">'
    f'<source data-src="assets/media/who/{k}.mp4" type="video/mp4"></video>' for i, (k, l, p, al) in enumerate(VIDS))
vtabs = "".join(f'<button type="button" role="tab" id="wt{i}" aria-selected="{"true" if i == 0 else "false"}" data-i="{i}" tabindex="{0 if i == 0 else -1}">{l}</button>' for i, (k, l, p, al) in enumerate(VIDS))

TEST = [("Real Estate &amp; Land", "Business understanding", "They considered our business process and recommended a user experience we hadn’t thought of that really made sense", "Molli Hagge", "Peoples Company"),
        ("Financial Services", "Human + technology", "…guided us through a particularly challenging problem that required as much understanding of our human needs as our technology needs", "Jamie Osborn", "Co-Founder • Financial Services"),
        ("Manufacturing", "Proactive approach", "They always ask questions to make sure they fully understand our needs and propose new solutions/functions we did not know were possible.", "Marissa Olliges", "Account Manager • Manufacturing")]
tcards = "".join(
    f'<figure class="ce-c reveal"><figcaption class="ce-i">{ind}<i aria-hidden="true"></i></figcaption><p class="ce-t">{th}</p>'
    f'<blockquote><span class="ce-q" aria-hidden="true">“</span><p>{q}</p></blockquote><div class="ce-a"><b>{nm}</b><span>{ro}</span></div>'
    f'<p class="ce-s">Verified Salesforce AgentExchange review</p></figure>' for ind, th, q, nm, ro in TEST)

home = f"""
<div class="hero-wrap">
<section class="hero sky" id="top">
  <div class="sky-art" aria-hidden="true"><i class="cl a"></i><i class="cl b"></i><i class="sun"></i></div>
  <span class="sticker">CRM Tuned for Performance</span>
  <h1>Lyric Solutions</h1>
  <p class="lede">Salesforce solutions built around how your business really works.<br>Practical thinking, straight answers, and the experience to get the work done right.</p>
  <ul class="triad"><li>Straight answers.</li><li>Practical solutions.</li><li>Built to work.</li></ul>
  <a class="pointer" href="#what-we-do"><span>See What We Do</span><svg viewBox="0 0 90 120" aria-hidden="true"><defs><filter id="rough" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="3.2"/></filter></defs><g filter="url(#rough)" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M12 8C30 2 62 14 66 44C69 66 58 84 60 100" stroke-width="3.6"/><path d="M15 11C34 7 60 18 64 46C67 68 60 82 62 98" stroke-width="1.6" opacity=".55"/><path d="M42 84C50 90 56 98 61 108C67 98 74 90 82 82" stroke-width="3.6"/><path d="M44 87C51 92 57 100 62 106" stroke-width="1.5" opacity=".55"/></g></svg></a>
  <div class="sfp"><img src="assets/salesforce-partner.png" alt="" width="60" height="64"><span>Salesforce<br>Partner</span></div>
</section>
</div>

<section class="wwd" id="what-we-do">
  <p class="eyebrow reveal">What we do</p>
  <h2 class="reveal">One score, six movements</h2>
  <p class="wwd-sub reveal">Six capabilities that work together around your business.</p>
  <div class="wwd-score"><div class="wwd-staff" aria-hidden="true">{staff_lines}<b class="bar l"></b><b class="bar r"></b></div>
  <ol class="mvs" aria-label="Six services, one measure of six eighth notes">{wwd}</ol></div>
</section>

<section class="hww" id="how-we-work">
  <p class="eyebrow reveal">How we work</p>
  <h2 class="reveal">Straight answers. Practical solutions. Built to work.</h2>
  <p class="hww-sub reveal">Clear guidance, shared decisions, and ownership of the details.</p>
  <div class="hw-cards">{hw}</div>
  <a class="btn-out" href="approach.html">More about how we work <span aria-hidden="true">→</span></a>
</section>

<section class="whw" id="who-we-help">
  <div class="whw-box">
    <div class="whw-l"><p class="eyebrow">Who we help</p>
      <h2>Experience across industries. Solutions built for your business.</h2>
      <p>Different industries bring different processes, relationships and requirements. We bring broad Salesforce experience, then take the time to understand how your business actually works.</p>
      <a class="btn-out" href="who-we-help.html">Who we help</a></div>
    <div class="whw-r">
      <div class="wv-stage">{vstage}<button type="button" class="wv-pp" aria-label="Pause videos" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><g class="ic-pause"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></g><path class="ic-play" d="M8 5l11 7-11 7z"/></svg></button></div>
      <div class="wv-tabs" role="tablist" aria-label="Industries">{vtabs}</div>
    </div>
  </div>
</section>

<section class="ce" id="client-experience">
  <p class="eyebrow reveal">Client experience</p>
  <h2 class="reveal">The work, in our clients’ words.</h2>
  <p class="hww-sub reveal">Straight from the people we’ve worked with.</p>
  <div class="ce-grid">{tcards}</div>
  <a class="btn-out" href="{REVIEWS_URL}" target="_blank" rel="noopener">Read our verified AgentExchange reviews <span aria-hidden="true">↗</span></a>
</section>
"""
page("index.html", "Salesforce Consulting", "Independent Salesforce agency serving organizations across industries. CRM Tuned for Performance.", home)

# ------------------------------------------------------------- WHAT WE DO ---
DESC = {
 "implementation": ("Salesforce CRM", "We roadmap and execute the Salesforce component of your growth plan: collaborative blueprinting, build, demonstrations and go-live, shaped around how your business actually operates."),
 "platform": ("Salesforce CRM", "Custom applications and process automation built on the Salesforce platform, for the workflows a standard CRM was never designed to carry."),
 "training": ("Salesforce CRM", "Hands-on training so users adopt the system and admins can confidently run it day to day."),
 "managed": ("Salesforce CRM", "Ongoing administration, support and improvements so Salesforce keeps pace as your business evolves."),
 "marketing": ("Marketing Cloud Account Engagement", "Marketing Cloud Account Engagement to align marketing and sales on one view of the customer."),
 "analysis": ("Advisory", "Independent analysis of your processes and an honest evaluation of the technology options before you commit."),
}
def album(n, sid, cls=""):
    return (f'<a class="album {cls}" href="service-{sid}.html" style="--r:{TILT[n]}deg" aria-label="{COVER_TITLE[sid]}">'
            f'<span class="tilt">{cover_sleeve(n, sid)}</span></a>')

rows = "".join(f"""<article class="svc" id="{i}"><div class="svc-l"><h3><a href="service-{i}.html">{t}</a></h3><span class="cat">{DESC[i][0]}</span></div>
<div class="svc-m"><p class="reveal">{DESC[i][1]}</p><a class="more" href="service-{i}.html">Learn more</a></div><div class="svc-r">{album(n, i)}</div></article>"""
               for n, (i, t, _, li) in enumerate(SERVICES))
wwd = f"""
<section class="page-hero"><h1>What we do</h1><p>Change management and process automation, with Salesforce at the core.</p></section>
{rows}
{inline_cta("Not sure which service fits? Start with a conversation.")}
"""

# ---- one full page per service ------------------------------------------------------------
PAGES = {
 "implementation": dict(
    tag="Roadmapped around your growth plan.",
    intro="We roadmap and execute the Salesforce component of your growth plan: collaborative blueprinting, build, demonstrations and go-live, shaped around how your business actually operates.",
    inc=["Business analysis and a Salesforce roadmap tied to your growth plan", "Collaborative blueprinting of requirements, data model and automation",
         "Build and configuration of Salesforce around your process", "Working demonstrations with your team before anything goes live", "Go-live support and a handoff your people can run"],
    fit=["You are ready to get out of spreadsheets and into one system", "Your current CRM no longer matches how your teams work", "You want Salesforce planned as part of a bigger growth plan"]),
 "platform": dict(
    tag="Custom apps on the Salesforce platform.",
    intro="Custom applications and process automation built on the Salesforce platform, for the workflows a standard CRM was never designed to carry.",
    inc=["Custom apps and objects designed around a specific workflow", "Process automation that removes manual hand-offs", "A clean data model your reports can rely on",
         "Interfaces shaped for the people who use them every day", "Documentation so your admins can maintain what we build"],
    fit=["A key process still lives in email and spreadsheets", "Standard Salesforce objects do not fit how you work", "You want automation without a pile of one-off workarounds"]),
 "training": dict(
    tag="For teams and admins.",
    intro="Hands-on training so users adopt the system and admins can confidently run it day to day.",
    inc=["Role-based training for the teams who use Salesforce", "Admin training so you can run and adjust the platform yourselves",
         "Training built on your own configuration and data", "Quick-reference material your team can come back to"],
    fit=["Adoption is lagging after a launch", "A new admin needs to get up to speed", "You want your team to feel in control of Salesforce"]),
 "managed": dict(
    tag="Ongoing admin and improvement.",
    intro="Ongoing administration, support and improvements so Salesforce keeps pace as your business evolves.",
    inc=["Day-to-day administration and user support", "A steady queue of improvements, prioritised with you",
         "Housekeeping that keeps data and automation healthy", "A regular check-in so Salesforce keeps matching how you work"],
    fit=["You do not have a full-time Salesforce admin", "Requests are piling up with nobody to own them", "You want Salesforce to keep improving after launch"]),
 "marketing": dict(
    tag="Marketing Cloud Account Engagement.",
    intro="Marketing Cloud Account Engagement to align marketing and sales on one view of the customer.",
    inc=["Account Engagement set up around your sales process", "Campaign and lead-handling automation that sales can trust",
         "Shared reporting between marketing and sales", "Guidance on using the platform day to day"],
    fit=["Marketing and sales work from different lists", "Leads are followed up inconsistently", "You want to see what marketing contributes to revenue"]),
 "analysis": dict(
    tag="Process analysis and tech evaluation.",
    intro="Independent analysis of your processes and an honest evaluation of the technology options before you commit.",
    inc=["Mapping of how work really flows through your organisation", "Clear findings on where time and information are lost",
         "An independent comparison of technology options", "A recommendation you can take to your leadership"],
    fit=["You are weighing Salesforce against other options", "You know something is broken but not exactly what", "You want a second opinion before a large investment"]),
}
STEPS = [("Listen", "We learn how your people actually work."), ("Blueprint", "We design the approach with your team and review it together."),
         ("Compose", "We build and automate, then show you working results early."), ("Perform", "We launch, train and keep improving.")]

for n, (i, t, one, li) in enumerate(SERVICES):
    pg = PAGES[i]
    li_inc = "".join(f"<li>{x}</li>" for x in pg["inc"])
    li_fit = "".join(f"<li>{x}</li>" for x in pg["fit"])
    steps = "".join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in STEPS)
    others = [(m, j) for m, (j, *_r) in enumerate(SERVICES) if j != i]
    related = "".join(f'<a class="cover" href="service-{j}.html" style="--x:{k-2:.2f};--r:{TILT[m]}deg" aria-label="{COVER_TITLE[j]}">'
                      f'<span class="tilt">{cover_sleeve(m, j)}</span><span class="clbl">{COVER_TITLE[j]}</span></a>' for k, (m, j) in enumerate(others))
    body = f"""
<section class="svc-hero">
  <div class="crumbrow">{album(n, i, "xs")}<p class="crumb"><a href="what-we-do.html">What We Do</a> / {COVER_TITLE[i]}</p></div>
  <h1>{t}</h1><p class="tagline">{pg["tag"]}</p>
  <div class="btns" style="justify-content:flex-start"><a class="btn dark" href="{CAL}" target="_blank" rel="noopener">Schedule time to talk</a><a class="btn line" href="what-we-do.html">All services</a></div>
</section>
<section class="svc-sec"><h2>Overview</h2><div><p class="lead">{pg["intro"]}</p></div></section>
<section class="svc-sec alt"><h2>What’s included</h2><ul class="ticks">{li_inc}</ul></section>
<section class="svc-sec"><h2>How it works</h2><ol class="steps">{steps}</ol></section>
<section class="svc-sec alt"><h2>A good fit when</h2><div><ul class="ticks">{li_fit}</ul>
  <p class="todo">Details to confirm with Tony: deliverables, typical timeline, plans and pricing, and a client example for this service.</p></div></section>
<div class="rel-wrap"><p class="rel-cap">More from Lyric</p><div class="fan">{related}</div></div>
{inline_cta("Let’s talk about " + COVER_TITLE[i].lower() + ".")}
"""
    page(f"service-{i}.html", t, one + ". " + pg["intro"][:110], body, "what-we-do.html")



# ------------------------------------------------------------ WHO WE HELP ---
IND = [
    ("healthcare", "Healthcare", "photo:hc-doctors-laptop",
     "Clinics and healthcare organizations run on relationships, referrals and process. We tune Salesforce to the way care teams, front offices and growth teams actually work.",
     ["Eon Clinics"], ["implementation", "managed", "training"]),
    ("life-sciences", "Life sciences", "photo:ls-scientist-microscope",
     "Life sciences companies need CRM that respects complex sales cycles, stakeholders and data. We build Salesforce around the way your products reach the people who need them.",
     [], ["analysis", "implementation", "marketing"]),
    ("higher-education", "Higher education", "cover:2",
     "Admissions, advancement and student-facing teams each tend to keep their own lists. We tune Salesforce so those teams share one view of the people and partners they serve.",
     ["University of Southern California"], ["training", "marketing", "platform"]),
    ("commercial-real-estate", "Commercial real estate", "cover:5",
     "Deals depend on relationships, timing and a lot of follow-up. We shape Salesforce around how your teams track contacts, properties and opportunities.",
     ["ACO"], ["implementation", "platform", "analysis"]),
    ("professional-services", "Professional services", "cover:0",
     "Firms live on relationships and repeatable delivery. We shape Salesforce around how you win work, deliver it and keep clients informed.",
     ["W8LESS", "goodcounsel", "Mediamint", "Cogknition"], ["analysis", "implementation", "managed"]),
    ("manufacturing-distribution", "Manufacturing & distribution", "cover:1",
     "Catalogs, accounts, orders and long customer relationships all need to line up. We shape Salesforce around how your sales and service teams work with customers.",
     ["Purdy Products", "Twenty & Oak"], ["platform", "implementation", "managed"]),
    ("events-exhibitions", "Events & exhibitions", "cover:4",
     "Exhibitors, partners and organizers move through long planning cycles with many hand-offs. We tune Salesforce so every conversation and commitment lives in one place.",
     ["GES"], ["marketing", "platform", "implementation"]),
]
SVC_BY = {i: (t, one) for i, t, one, *_r in SERVICES}

def ind_thumb(spec):
    kind, ref = spec.split(":")
    if kind == "photo":
        return f'<img src="assets/media/{ref}.jpg" alt="" loading="lazy">'
    n = int(ref)
    return f'<div class="th-sq">{cover_sleeve(n, SERVICES[n][0])}</div>'

pl_rows = ""
for n, (sid, name, th, blurb, cl, svcs) in enumerate(IND):
    chips = "".join(f'<span class="chip">{c}</span>' for c in cl)
    sv = "".join(f'<li><a href="service-{x}.html"><b>{COVER_TITLE[x]}</b><span>{SVC_BY[x][1]}</span></a></li>' for x in svcs)
    meta = f'Track {n+1:02d}' + (f' · {len(cl)} client{"s" if len(cl) != 1 else ""}' if cl else '')
    pl_rows += f"""<article class="pl-item" id="{sid}">
<h2><button type="button" class="pl-row" aria-expanded="false" aria-controls="p-{sid}"><span class="pl-th">{ind_thumb(th)}</span><span class="pl-name">{name}</span><sup>{meta}</sup><span class="pl-arr" aria-hidden="true">→</span></button></h2>
<div class="pl-panel" id="p-{sid}" role="region" aria-label="{name}"><div class="pl-inner"><div class="pl-cols">
<div class="pl-c1"><p>{blurb}</p><a class="btn pl-btn" href="{CAL}" target="_blank" rel="noopener">Talk about {name.lower()}</a></div>
<div class="pl-c2"><span class="pl-lab">Services to explore</span><ul class="pl-svc">{sv}</ul></div>
<div class="pl-c3">{"<span class='pl-lab'>Worked with</span><div class='chips'>" + chips + "</div>" if cl else "<span class='pl-lab'>Your team</span><p class='pl-note'>Tell us how you work and we will tune Salesforce around it.</p>"}</div>
</div></div></div></article>
"""

steps4 = "".join(f'<li><span class="k">0{n+1}</span><b>{a}</b><p>{b2}</p></li>' for n, (a, b2) in enumerate(STEPS))
covers_row = "".join(f'<a class="album sm" href="service-{i}.html" style="--r:{TILT[n]}deg" aria-label="{COVER_TITLE[i]}"><span class="tilt">{cover_sleeve(n, i)}</span></a>' for n, (i, *_r) in enumerate(SERVICES))

who = f"""
<section class="pl" data-dk>
<div class="pl-head"><h1>Who we help</h1>
<div class="pl-intro"><span class="pl-count">{len(IND):02d} industries</span><p>Partner with the Salesforce team that speaks your language. Choose an industry to see how we help.</p></div></div>
<div class="pl-list">{pl_rows}<a class="pl-item pl-more" href="{CAL}" target="_blank" rel="noopener"><span class="pl-row"><span class="pl-th pl-q">?</span><span class="pl-name">Your industry</span><sup>Not listed? Let’s talk</sup><span class="pl-arr" aria-hidden="true">→</span></span></a></div>
</section>
<section class="wh-how"><h2 class="reveal">The same approach, in any industry.</h2><ol class="wh-steps">{steps4}</ol><a class="more" href="approach.html">See our approach</a></section>
<section class="wh-svc"><h2 class="reveal">Services we bring to every team.</h2><div class="wh-covers">{covers_row}</div><a class="more" href="what-we-do.html">See everything we do</a></section>
{clients_block()}
{inline_cta()}
"""
page("who-we-help.html", "Who We Help", "Salesforce consulting for healthcare, life sciences, higher education, real estate, professional services, manufacturing and events organizations.", who, "who-we-help.html")

# ---- What We Do: same playlist selector as Who We Help, with its own twist -----------------------------
wd_rows = ""
for n, (sid, t, one, li) in enumerate(SERVICES):
    pg = PAGES[sid]
    inc = "".join(f"<li>{x}</li>" for x in pg["inc"][:4])
    fitl = "".join(f"<li>{x}</li>" for x in pg["fit"])
    wd_rows += f"""<article class="pl-item" id="{sid}">
<h2><button type="button" class="pl-row" aria-expanded="false" aria-controls="p-{sid}"><span class="pl-no">0{n+1}</span><span class="pl-th"><span class="th-sq">{cover_sleeve(n, sid)}</span></span><span class="pl-name">{COVER_TITLE[sid]}</span><sup>{one}</sup><span class="pl-arr" aria-hidden="true">→</span></button></h2>
<div class="pl-panel" id="p-{sid}" role="region" aria-label="{t}"><div class="pl-inner"><div class="pl-cols wd-cols">
<div class="wd-cv"><a class="album" href="service-{sid}.html" style="--r:{TILT[n]}deg" aria-label="{COVER_TITLE[sid]}"><span class="tilt">{cover_sleeve(n, sid)}</span></a></div>
<div class="pl-c1"><span class="pl-lab">{pg["tag"]}</span><p>{pg["intro"]}</p><div class="pl-btns"><a class="btn pl-btn" href="service-{sid}.html">Learn more</a><a class="btn pl-btn ghost" href="{CAL}" target="_blank" rel="noopener">Schedule time</a></div></div>
<div class="pl-c2"><span class="pl-lab">What’s included</span><ul class="ticks">{inc}</ul></div>
<div class="pl-c3"><span class="pl-lab">A good fit when</span><ul class="ticks">{fitl}</ul></div>
</div></div></div></article>
"""
ind_chips = "".join(f'<a class="chip" href="who-we-help.html#{x[0]}">{x[1]}</a>' for x in IND)
steps_w = "".join(f'<li><span class="k">0{n+1}</span><b>{a2}</b><p>{b2}</p></li>' for n, (a2, b2) in enumerate(STEPS))
wdn = f"""
<section class="pl pl-wd" data-dk>
<div class="pl-head"><h1>What we do</h1>
<div class="pl-intro"><span class="pl-count">{len(SERVICES):02d} services · Side A</span><p>Change management and process automation, with Salesforce at the core. Choose a service to see what is included and when it fits.</p></div></div>
<div class="pl-list">{wd_rows}<a class="pl-item pl-more" href="{CAL}" target="_blank" rel="noopener"><span class="pl-row"><span class="pl-no">+</span><span class="pl-th pl-q">?</span><span class="pl-name">Not sure yet</span><sup>Start with a conversation</sup><span class="pl-arr" aria-hidden="true">→</span></span></a></div>
</section>
<section class="wh-how"><h2 class="reveal">How every project plays out.</h2><ol class="wh-steps">{steps_w}</ol><a class="more" href="approach.html">See our approach</a></section>
<section class="wh-svc wd-ind"><h2 class="reveal">Built for the teams we help.</h2><div class="chips big">{ind_chips}</div><a class="more" href="who-we-help.html">See who we help</a></section>
{inline_cta("Not sure which service fits? Start with a conversation.")}
"""
page("what-we-do.html", "What We Do", "Salesforce implementation, platform app development, training, managed services, marketing automation and business analysis.", wdn, "what-we-do.html")

# ---------------------------------------------------------------- APPROACH --
steps = [
    ("Listen", "Discovery & business analysis", "We start by learning how your people actually work: your processes, your spreadsheets, the places things fall through.", "ring"),
    ("Blueprint", "Collaborative design", "Together we draft the arrangement: requirements, data model and automation, reviewed with your team in demos before anything is built.", "note"),
    ("Compose", "Build, automate, train", "We configure and extend Salesforce around your process, then train teams and admins so everyone plays from the same sheet.", "stripes"),
    ("Perform", "Launch & ongoing improvement", "Go-live is the first performance, not the last. Managed services keep Salesforce tuned as your business changes.", "half"),
]
GFX = {
 "Listen": '<svg viewBox="0 0 240 180" aria-hidden="true">\n<defs><linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a5370"/><stop offset=".45" stop-color="#202740"/><stop offset="1" stop-color="#0d1222"/></linearGradient>\n<linearGradient id="fm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f3650"/><stop offset="1" stop-color="#151b2d"/></linearGradient>\n<linearGradient id="dk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a3350"/><stop offset="1" stop-color="#171e33"/></linearGradient></defs>\n<g stroke="#556082" stroke-width="1" stroke-linejoin="round">\n<path d="M76 118V86a14 14 0 0 1 14-14h20a14 14 0 0 1 14 14v32z" fill="url(#fm)"/>\n<path d="M88 118V96a4 4 0 0 1 4-4h16a4 4 0 0 1 4 4v22z" fill="#1b2338"/>\n<path d="M68 98h8M124 98h8" stroke-width="3" stroke-linecap="round"/><path d="M70 98v20M130 98v20" stroke-width="2"/></g>\n<g stroke="#556082" stroke-width="1" stroke-linejoin="round"><rect x="14" y="120" width="204" height="38" rx="2" fill="#10172a"/>\n<path d="M116 124v30M14 138h204" stroke="#232b40"/><rect x="6" y="111" width="220" height="10" rx="3" fill="url(#dk)"/></g>\n<path d="M6 112h220" stroke="#8d97ae" stroke-width="1" opacity=".5"/>\n<path d="M10 158h220" stroke="#2c3652" stroke-width="1"/>\n<rect x="22" y="106" width="38" height="3" rx=".8" fill="#c9d0e0" stroke="#0b0f1a" stroke-width=".6" opacity="0.95"/><rect x="24" y="103" width="38" height="3" rx=".8" fill="#c9d0e0" stroke="#0b0f1a" stroke-width=".6" opacity="0.87"/><rect x="22" y="100" width="38" height="3" rx=".8" fill="#c9d0e0" stroke="#0b0f1a" stroke-width=".6" opacity="0.79"/><rect x="24" y="97" width="38" height="3" rx=".8" fill="#c9d0e0" stroke="#0b0f1a" stroke-width=".6" opacity="0.71"/>\n<g stroke="#0b0f1a" stroke-width=".8"><rect x="146" y="88" width="42" height="22" rx="2" fill="#262e46"/><circle cx="167" cy="99" r="2.4" fill="#3a4466" stroke="none"/><rect x="141" y="109" width="52" height="3" rx="1.2" fill="#5d6785"/></g>\n<g stroke="#0b0f1a" stroke-width=".9" stroke-linejoin="round"><path d="M212 105h18v6h-18z" fill="#7e88a4"/><path d="M226 110h5v18h-5z" fill="#5d6785"/><path d="M215 121h16v5h-16z" fill="#5d6785"/>\n<rect x="221" y="126" width="3" height="7" fill="#aab3c8"/><rect x="215" y="133" width="15" height="4" rx="2" fill="#7e88a4"/></g>\n<g stroke-linecap="round" fill="none"><path d="M218 104L172 22M226 104L180 22" stroke="#0b0f1a" stroke-width="4"/><path d="M218 104L172 22M226 104L180 22" stroke="#7e88a4" stroke-width="2"/>\n<polyline points="216.5,94.2 215.6,87.2 207.9,84.1 209.2,75.9 201.5,72.8 202.9,64.6 195.1,61.4 196.5,53.2 188.8,50.1 190.1,41.9 182.4,38.8 181.5,31.8" stroke="#aab3c8" stroke-width="1" stroke-linejoin="round"/>\n<path d="M176 19H136M176 26H136" stroke="#0b0f1a" stroke-width="4"/><path d="M176 19H136M176 26H136" stroke="#7e88a4" stroke-width="2"/></g>\n<g fill="#5d6785" stroke="#0b0f1a" stroke-width="1"><circle cx="222" cy="104" r="4.5"/><circle cx="176" cy="22.5" r="4"/><circle cx="136" cy="22.5" r="3.6"/></g>\n<path d="M136 25V25" stroke="#7e88a4" stroke-width="2.4" stroke-linecap="round"/>\n<defs><linearGradient id="mw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1f0ea"/><stop offset=".6" stop-color="#c4c7d1"/><stop offset="1" stop-color="#8b93a7"/></linearGradient></defs><g transform="translate(133.5 43.2) scale(.42) translate(-80 -82)"><g transform="rotate(-20 80 82)"><rect x="22" y="64" width="96" height="36" rx="4" fill="url(#mw)" stroke="#4a5370" stroke-width="1.6"/><rect x="28" y="67" width="50" height="30" rx="2" fill="#d5d9e4" stroke="#f4f5f8" stroke-width="2"/><g stroke="#7d869c" stroke-width=".9" opacity=".75"><path d="M30 67.5V96.5"/><path d="M33 67.5V96.5"/><path d="M36 67.5V96.5"/><path d="M39 67.5V96.5"/><path d="M42 67.5V96.5"/><path d="M45 67.5V96.5"/><path d="M48 67.5V96.5"/><path d="M51 67.5V96.5"/><path d="M54 67.5V96.5"/><path d="M57 67.5V96.5"/><path d="M60 67.5V96.5"/><path d="M63 67.5V96.5"/><path d="M66 67.5V96.5"/><path d="M69 67.5V96.5"/><path d="M72 67.5V96.5"/><path d="M75 67.5V96.5"/><path d="M28.5 70H77.5"/><path d="M28.5 73H77.5"/><path d="M28.5 76H77.5"/><path d="M28.5 79H77.5"/><path d="M28.5 82H77.5"/><path d="M28.5 85H77.5"/><path d="M28.5 88H77.5"/><path d="M28.5 91H77.5"/><path d="M28.5 94H77.5"/></g><rect x="22" y="64" width="6" height="36" rx="3" fill="#eceef3" stroke="#4a5370" stroke-width="1.2"/><rect x="77" y="64" width="4" height="36" fill="#a9b1c4" stroke="#4a5370" stroke-width="1"/><path d="M84 68H112" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".55"/><rect x="113" y="66" width="7" height="32" rx="2" fill="#8d97ae" stroke="#4a5370" stroke-width="1"/><rect x="88" y="60" width="20" height="44" rx="4" fill="#0d1222" stroke="#3a4466" stroke-width="1.4"/><path d="M92 72h12M92 92h12" stroke="#2a3350" stroke-width="1.2"/><rect x="94" y="48" width="8" height="13" rx="2" fill="#0d1222" stroke="#3a4466" stroke-width="1.2"/></g></g><path d="M136 25V30" stroke="#7e88a4" stroke-width="3" stroke-linecap="round"/><g fill="none" stroke="#6e9be0" stroke-linecap="round" stroke-width="2"><path class="pulse" d="M103.6 57.5A7 7 0 0 1 102.0 52.8"/><path class="pulse b" d="M99.8 60.7A12 12 0 0 1 97.0 52.6" opacity=".7"/><path class="pulse c" d="M96.0 63.9A17 17 0 0 1 92.0 52.4" opacity=".45"/></g></svg>',
 "Blueprint": '<svg viewBox="0 0 240 180" aria-hidden="true">\n<g fill="none" stroke="#6e9be0" stroke-width="1.4"><path class="dash" d="M86 78C110 78 112 108 132 108"/><path class="dash" d="M86 110C100 128 118 128 132 124" opacity=".0"/><path class="dash" d="M172 96C172 84 186 80 196 80"/><path class="dash" d="M56 106V128C56 140 70 140 96 140H132"/></g>\n<g><rect x="16" y="42" width="76" height="54" rx="6" fill="#141c30" stroke="#fff" stroke-width="1.3"/><rect x="16" y="42" width="76" height="13" rx="6" fill="#fff"/><rect x="16" y="49" width="76" height="6" fill="#fff"/><rect x="24" y="46.5" width="30" height="3" rx="1.5" fill="#0b0f1a" opacity=".7"/><g fill="#6e9be0"><rect x="24" y="64" width="38" height="3.5" rx="1.7"/><rect x="24" y="73" width="52" height="3.5" rx="1.7" opacity=".6"/><rect x="24" y="82" width="30" height="3.5" rx="1.7" opacity=".6"/></g></g>\n<g><rect x="132" y="86" width="76" height="54" rx="6" fill="#141c30" stroke="#6e9be0" stroke-width="1.3"/><rect x="132" y="86" width="76" height="13" rx="6" fill="#6e9be0"/><rect x="132" y="93" width="76" height="6" fill="#6e9be0"/><rect x="140" y="90.5" width="30" height="3" rx="1.5" fill="#0b0f1a" opacity=".7"/><g fill="#fff"><rect x="140" y="108" width="44" height="3.5" rx="1.7" opacity=".8"/><rect x="140" y="117" width="54" height="3.5" rx="1.7" opacity=".5"/><rect x="140" y="126" width="32" height="3.5" rx="1.7" opacity=".5"/></g></g>\n<g><rect x="168" y="28" width="56" height="42" rx="6" fill="#141c30" stroke="#6e9be0" stroke-width="1.3" opacity=".9"/><g fill="#6e9be0" opacity=".8"><rect x="176" y="38" width="30" height="3.5" rx="1.7"/><rect x="176" y="47" width="38" height="3.5" rx="1.7" opacity=".6"/><rect x="176" y="56" width="22" height="3.5" rx="1.7" opacity=".6"/></g></g>\n<g fill="#fff"><circle cx="92" cy="78" r="3"/><circle cx="132" cy="108" r="3"/><circle cx="172" cy="96" r="3"/><circle cx="196" cy="80" r="0"/></g>\n</svg>',
 "Compose": '<svg viewBox="0 0 240 180" aria-hidden="true">\n<defs><linearGradient id="pn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2338"/><stop offset="1" stop-color="#10172a"/></linearGradient>\n<radialGradient id="kb" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#4b5470"/><stop offset=".6" stop-color="#232a40"/><stop offset="1" stop-color="#12172a"/></radialGradient>\n<radialGradient id="kc" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#2e3650"/><stop offset="1" stop-color="#171d31"/></radialGradient>\n<linearGradient id="cap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9edf7"/><stop offset=".5" stop-color="#b4bccf"/><stop offset="1" stop-color="#7d86a0"/></linearGradient></defs>\n<rect x="10" y="12" width="220" height="156" rx="10" fill="url(#pn)" stroke="#2c3652" stroke-width="1.2"/>\n<g fill="#3a4466"><circle cx="19" cy="21" r="1.6"/><circle cx="221" cy="21" r="1.6"/><circle cx="19" cy="159" r="1.6"/><circle cx="221" cy="159" r="1.6"/></g>\n<g><g stroke="#6a7494" stroke-width="1.2" stroke-linecap="round"><path d="M37.4 52.6L34.6 55.4" /><path d="M33.5 45.9L29.6 46.9" /><path d="M33.5 38.1L29.6 37.1" /><path d="M37.4 31.4L34.6 28.6" /><path d="M44.1 27.5L43.1 23.6" /><path d="M51.9 27.5L52.9 23.6" /><path d="M58.6 31.4L61.4 28.6" /><path d="M62.5 38.1L66.4 37.1" /><path d="M62.5 45.9L66.4 46.9" /><path d="M58.6 52.6L61.4 55.4" /></g><circle cx="48" cy="44" r="12" fill="#05070d" opacity=".6"/><circle cx="48" cy="42" r="12" fill="url(#kb)" stroke="#0b0f1a" stroke-width="1"/><circle cx="48" cy="42" r="8.5" fill="url(#kc)"/><path d="M48 41L48 33" stroke="#e8edf8" stroke-width="2" stroke-linecap="round" transform="rotate(-50 48 42)"/></g><g><g stroke="#6a7494" stroke-width="1.2" stroke-linecap="round"><path d="M89.4 52.6L86.6 55.4" /><path d="M85.5 45.9L81.6 46.9" /><path d="M85.5 38.1L81.6 37.1" /><path d="M89.4 31.4L86.6 28.6" /><path d="M96.1 27.5L95.1 23.6" /><path d="M103.9 27.5L104.9 23.6" /><path d="M110.6 31.4L113.4 28.6" /><path d="M114.5 38.1L118.4 37.1" /><path d="M114.5 45.9L118.4 46.9" /><path d="M110.6 52.6L113.4 55.4" /></g><circle cx="100" cy="44" r="12" fill="#05070d" opacity=".6"/><circle cx="100" cy="42" r="12" fill="url(#kb)" stroke="#0b0f1a" stroke-width="1"/><circle cx="100" cy="42" r="8.5" fill="url(#kc)"/><path d="M100 41L100 33" stroke="#e8edf8" stroke-width="2" stroke-linecap="round" transform="rotate(20 100 42)"/></g><g><g stroke="#6a7494" stroke-width="1.2" stroke-linecap="round"><path d="M141.4 52.6L138.6 55.4" /><path d="M137.5 45.9L133.6 46.9" /><path d="M137.5 38.1L133.6 37.1" /><path d="M141.4 31.4L138.6 28.6" /><path d="M148.1 27.5L147.1 23.6" /><path d="M155.9 27.5L156.9 23.6" /><path d="M162.6 31.4L165.4 28.6" /><path d="M166.5 38.1L170.4 37.1" /><path d="M166.5 45.9L170.4 46.9" /><path d="M162.6 52.6L165.4 55.4" /></g><circle cx="152" cy="44" r="12" fill="#05070d" opacity=".6"/><circle cx="152" cy="42" r="12" fill="url(#kb)" stroke="#0b0f1a" stroke-width="1"/><circle cx="152" cy="42" r="8.5" fill="url(#kc)"/><path d="M152 41L152 33" stroke="#e8edf8" stroke-width="2" stroke-linecap="round" transform="rotate(-10 152 42)"/></g><g><g stroke="#6a7494" stroke-width="1.2" stroke-linecap="round"><path d="M193.4 52.6L190.6 55.4" /><path d="M189.5 45.9L185.6 46.9" /><path d="M189.5 38.1L185.6 37.1" /><path d="M193.4 31.4L190.6 28.6" /><path d="M200.1 27.5L199.1 23.6" /><path d="M207.9 27.5L208.9 23.6" /><path d="M214.6 31.4L217.4 28.6" /><path d="M218.5 38.1L222.4 37.1" /><path d="M218.5 45.9L222.4 46.9" /><path d="M214.6 52.6L217.4 55.4" /></g><circle cx="204" cy="44" r="12" fill="#05070d" opacity=".6"/><circle cx="204" cy="42" r="12" fill="url(#kb)" stroke="#0b0f1a" stroke-width="1"/><circle cx="204" cy="42" r="8.5" fill="url(#kc)"/><path d="M204 41L204 33" stroke="#e8edf8" stroke-width="2" stroke-linecap="round" transform="rotate(60 204 42)"/></g>\n<g transform="translate(48 0)"><rect x="-3" y="76" width="6" height="74" rx="3" fill="#05070d" stroke="#2c3652" stroke-width=".8"/><g stroke="#3d476a" stroke-width=".8"><path d="M-12 82h-4M-12 100h-4M-12 118h-4M-12 136h-4M12 82h4M12 100h4M12 118h4M12 136h4"/></g><g class="fd" style="animation-delay:0.0s"><g transform="translate(0 116)"><rect x="-10" y="-8" width="20" height="16" rx="2.5" fill="url(#cap)" stroke="#0b0f1a" stroke-width=".8"/><path d="M-10 0h20" stroke="#4b5470" stroke-width="1.4"/></g></g></g><g transform="translate(100 0)"><rect x="-3" y="76" width="6" height="74" rx="3" fill="#05070d" stroke="#2c3652" stroke-width=".8"/><g stroke="#3d476a" stroke-width=".8"><path d="M-12 82h-4M-12 100h-4M-12 118h-4M-12 136h-4M12 82h4M12 100h4M12 118h4M12 136h4"/></g><g class="fd" style="animation-delay:0.5s"><g transform="translate(0 96)"><rect x="-10" y="-8" width="20" height="16" rx="2.5" fill="url(#cap)" stroke="#0b0f1a" stroke-width=".8"/><path d="M-10 0h20" stroke="#4b5470" stroke-width="1.4"/></g></g></g><g transform="translate(152 0)"><rect x="-3" y="76" width="6" height="74" rx="3" fill="#05070d" stroke="#2c3652" stroke-width=".8"/><g stroke="#3d476a" stroke-width=".8"><path d="M-12 82h-4M-12 100h-4M-12 118h-4M-12 136h-4M12 82h4M12 100h4M12 118h4M12 136h4"/></g><g class="fd" style="animation-delay:1.0s"><g transform="translate(0 116)"><rect x="-10" y="-8" width="20" height="16" rx="2.5" fill="url(#cap)" stroke="#0b0f1a" stroke-width=".8"/><path d="M-10 0h20" stroke="#4b5470" stroke-width="1.4"/></g></g></g><g transform="translate(204 0)"><rect x="-3" y="76" width="6" height="74" rx="3" fill="#05070d" stroke="#2c3652" stroke-width=".8"/><g stroke="#3d476a" stroke-width=".8"><path d="M-12 82h-4M-12 100h-4M-12 118h-4M-12 136h-4M12 82h4M12 100h4M12 118h4M12 136h4"/></g><g class="fd" style="animation-delay:1.5s"><g transform="translate(0 96)"><rect x="-10" y="-8" width="20" height="16" rx="2.5" fill="url(#cap)" stroke="#0b0f1a" stroke-width=".8"/><path d="M-10 0h20" stroke="#4b5470" stroke-width="1.4"/></g></g></g>\n</svg>',
 "Perform": '<svg viewBox="0 0 240 180" aria-hidden="true">\n<defs><linearGradient id="sp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity=".02"/></linearGradient>\n<radialGradient id="vn" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#2a3350"/><stop offset="1" stop-color="#0b0f1a"/></radialGradient></defs>\n<path d="M108 6h24l56 132H52z" fill="url(#sp)" class="pulse"/>\n<rect x="104" y="0" width="32" height="10" rx="3" fill="#cfd6e6"/><rect x="110" y="8" width="20" height="3" fill="#6a7494"/>\n<ellipse cx="120" cy="142" rx="100" ry="24" fill="#10172a" stroke="#2c3652" stroke-width="1.2"/>\n<ellipse cx="120" cy="140" rx="86" ry="19" fill="url(#vn)" stroke="#3a4466" stroke-width="1"/>\n<g fill="none" stroke="#2a3350" stroke-width=".8"><ellipse cx="120" cy="140" rx="26" ry="5.7"/><ellipse cx="120" cy="140" rx="33" ry="7.3"/><ellipse cx="120" cy="140" rx="40" ry="8.8"/><ellipse cx="120" cy="140" rx="47" ry="10.3"/><ellipse cx="120" cy="140" rx="54" ry="11.9"/><ellipse cx="120" cy="140" rx="61" ry="13.4"/><ellipse cx="120" cy="140" rx="68" ry="15.0"/><ellipse cx="120" cy="140" rx="75" ry="16.5"/><ellipse cx="120" cy="140" rx="82" ry="18.0"/></g>\n<ellipse cx="120" cy="140" rx="20" ry="4.6" fill="#6e9be0"/><ellipse cx="120" cy="140" rx="3" ry="0.8" fill="#0b0f1a"/>\n<g fill="none" stroke="#6e9be0"><ellipse class="pulse" cx="120" cy="142" rx="96" ry="22" stroke-width="1" opacity=".5"/><ellipse class="pulse b" cx="120" cy="142" rx="106" ry="26" stroke-width=".8" opacity=".35"/></g>\n<path d="M200 96l-20 38" stroke="#aab3c8" stroke-width="2.5" stroke-linecap="round"/><circle cx="202" cy="92" r="5" fill="#cfd6e6"/><rect x="170" y="132" width="14" height="5" rx="1.5" fill="#cfd6e6" transform="rotate(-30 177 134)"/>\n</svg>',
}
cols = "".join(f'<article class="col reveal" style="transition-delay:{i*0.12:.2f}s"><span class="n">0{i+1}</span><div class="gfx">{GFX[a]}</div><h3>{a}</h3><p class="sub2">{b}</p><p class="d">{c}</p></article>' for i, (a, b, c, _) in enumerate(steps))
appr = f"""
<section class="page-hero"><h1>Our approach</h1><p>A good score is written with the whole ensemble in the room.</p></section>
<section class="proc" data-dk><div class="cols">{cols}</div><canvas class="wave" aria-hidden="true"></canvas></section>
<section class="statement"><h2>Collaboration, demonstration and training come standard.</h2>
<p>Clients see working Salesforce early and often, shape it with us, and leave with teams trained to run it. After launch, managed services keep improving it.</p></section>
{inline_cta()}
"""
page("approach.html", "Our Approach", "How Lyric Solutions turns business complexity into working Salesforce.", appr, "approach.html")

# ------------------------------------------------------------------- ABOUT --
causes = [("Pledge 1 Percent", "https://pledge1percent.org/"), ("Refugee One", "http://www.refugeeone.org/"),
          ("Lakeview Pantry", "https://www.lakeviewpantry.org/"), ("Windy City Blues Society", "https://windycityblues.org/"),
          ("Bears Ears Partnership", "https://bearsearspartnership.org/")]
cause_tiles = "".join(f'<a class="logo-tile" href="{u}" target="_blank" rel="noopener"><span>{n}</span></a>' for n, u in causes)
NOTE_A = '<svg class="nt" viewBox="0 0 120 120" aria-hidden="true"><g fill="currentColor"><ellipse cx="30" cy="92" rx="16" ry="11" transform="rotate(-20 30 92)"/><ellipse cx="92" cy="78" rx="16" ry="11" transform="rotate(-20 92 78)"/><rect x="43" y="24" width="5" height="70"/><rect x="105" y="10" width="5" height="70"/><polygon points="43,24 110,10 110,28 43,42"/></g></svg>'
NOTE_B = '<svg class="nt" viewBox="0 0 100 110" aria-hidden="true"><g fill="currentColor"><ellipse cx="34" cy="88" rx="20" ry="14" transform="rotate(-20 34 88)"/><rect x="50" y="12" width="6" height="76"/><path d="M56 12C80 28 92 44 84 72C82 52 72 42 56 36z"/></g></svg>'
CERTS = [("Platform App Builder", "platform-app-builder"), ("User Experience Designer", "ux-designer"),
         ("Sales Cloud Consultant", "sales-cloud-consultant"), ("Administrator", "administrator")]
import os
def cert_fig(n, f):
    has = os.path.exists(f"assets/certs/{f}.png")
    inner = (f'<img src="assets/certs/{f}.png" alt="Salesforce Certified {n}" loading="lazy">' if has else '<b>Salesforce</b>')
    return f'<figure class="cert"><span class="cert-b{"" if has else " ph"}">{inner}</span><figcaption>Certified<br>{n}</figcaption></figure>'
cert_row = "".join(cert_fig(n, f) for n, f in CERTS)
about = f"""
<div class="ahw"><div class="ah-glow" aria-hidden="true"></div>
<section class="ah" data-dk>
<span class="ah-hud ah-1" aria-hidden="true">Our values<br><b data-val>01 · In harmony with you</b></span><span class="ah-hud ah-2" aria-hidden="true">Office hours · Mon–Fri 9–5 CT<br><b class="ah-st"><i class="ah-dot"></i><span data-hrs>Checking…</span></b></span>
<h1>CRM tuned for performance.</h1><p>An independent Salesforce agency for growth-minded organizations.</p>
<span class="ah-hud ah-3" aria-hidden="true">Independent Salesforce agency<br>Consulting on Salesforce since 2015</span><span class="ah-hud ah-4" aria-hidden="true">Chicago, IL<br><b data-chi>--:-- --</b></span></section>
<div class="gwrap" data-dk><section class="ms"><div class="ms-sum"><h2 class="reveal">Lyric at a glance</h2><span class="ms-note" aria-hidden="true">{NOTE_A}</span><a class="btn line reveal" href="approach.html">Our approach</a></div>
<div class="ms-det"><div class="ms-head"><h3>Lyric Solutions</h3><span>Independent Salesforce agency</span></div>
<div class="certs">{cert_row}</div>
<div class="ms-body reveal"><span class="ms-val">2015</span><span class="ms-unit">Consulting on Salesforce since</span></div>
<dl class="ms-foot"><div><dt>Salesforce certifications</dt><dd>4x</dd></div><div><dt>Services</dt><dd>6</dd></div><div><dt>Led by Tony since</dt><dd>2019</dd></div><div><dt>Based in</dt><dd>Chicago</dd></div></dl>
</div></section>
<section class="statement"><h2>There is an art to Salesforce, and we have mastered it.</h2>
<div class="st-r"><span class="st-note" aria-hidden="true">{NOTE_B}</span><p>Lyric roadmaps and executes the Salesforce component of your growth plan. Our Salesforce-certified business management professionals sculpt the platform to engage your audiences, sell your products and services, and support your customers.</p></div></section>
<section class="values" data-dk><h2>Our values</h2><div class="val-grid">
  <div class="val"><span class="k">1</span><h3>In harmony with you</h3><p>We assume your business needs as our own.</p></div>
  <div class="val"><span class="k">2</span><h3>Craft over shortcuts</h3><p>Tuned, tested and trained, not just installed.</p></div>
  <div class="val"><span class="k">3</span><h3>Give back</h3><p>Through LyriCares we support causes our team believes in.</p></div>
</div></section></div></div>
<section class="leader"><div class="leader-photo"><img src="assets/tony-bagdy.jpg" alt="Tony Bagdy, President of Lyric Solutions" width="400" height="400"></div>
<div class="leader-bio"><p class="eyebrow-s">Leadership</p><h3>Tony Bagdy</h3><p class="role">President, Lyric Solutions</p>
<p>Tony has led Lyric Solutions since 2019 and has been consulting on Salesforce since 2015. He is 4x Salesforce certified (Platform App Builder, User Experience Designer, Sales Cloud Consultant and Administrator), and he guides and executes Salesforce CRM and marketing automation programs for mid-sized organizations, always with growth and efficiency in mind.</p>
<p>Before Lyric, Tony was Chief Marketing Officer at Zacks Investment Management, where he led B2B marketing with a focus on Salesforce strategy and execution. Earlier he led digital strategy at Feeding America. He has been a guest lecturer in digital marketing and new media at Northwestern University since 2015. He is based in Chicago and studied at Dickinson College.</p>
<p><a class="more" href="https://www.linkedin.com/in/tonybagdy" target="_blank" rel="noopener">Connect with Tony on LinkedIn</a></p></div></section>
<section class="clients" id="lyricares"><h2>LyriCares</h2><p class="sub">Causes we support.</p><div class="logo-grid">{cause_tiles}</div></section>
"""
page("about.html", "About Lyric", "Lyric Solutions is an independent Salesforce agency for growth-minded organizations.", about, "about.html")

# ----------------------------------------------------------------- CONTACT --
contact = f"""
<section class="page-hero"><h1>Let’s talk</h1><p>Every great relationship starts with a conversation.</p></section>
<section class="contact">
  <div><p>Book time directly on Tony’s calendar to talk through your possibilities.</p><a class="btn dark" href="{CAL}" target="_blank" rel="noopener">Schedule time to talk</a></div>
  <div class="contact-r"><h4>Call</h4><a href="tel:{PHONE.replace('-', '')}">{PHONE}</a>
  <h4>Follow</h4><a href="https://www.linkedin.com/company/lyricsolutions/" target="_blank" rel="noopener">LinkedIn</a><a href="https://twitter.com/Lyric_Solutions" target="_blank" rel="noopener">Twitter</a></div>
</section>
"""
page("contact.html", "Let’s Talk", "Schedule time with Lyric Solutions.", contact, promo=False)

os.makedirs(os.path.join(ROOT, "assets/media"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "assets/clients"), exist_ok=True)
print("built")
