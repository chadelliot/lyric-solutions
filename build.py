#!/usr/bin/env python3
"""Builds the static Lyric Solutions site. Run: python3 build.py  then  python3 -m http.server 8123"""
import os, re, random

ROOT = os.path.dirname(os.path.abspath(__file__))
CAL = "https://calendly.com/lyricsolutions/introductions_and_salesforce_plans"
PHONE = "1-312-971-2225"
BLUE, INK = "#0d3f88", "#0b0f1a"

NAV = [("what-we-do.html", "What We Do"), ("who-we-help.html", "Who We Help"),
       ("approach.html", "Our Approach"), ("about.html", "About")]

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

EDGE = {
    1: [("eighth", "up", "L", 8, 110, -14), ("pair", "down", "R", 55, 150, 10), ("quarter", "up", "R", 4, 80, 18)],
    2: [("sixteenth", "down", "R", 12, 120, 12), ("half", "up", "L", 62, 100, -10), ("pair", "up", "L", 6, 140, 8)],
    3: [("whole", "up", "L", 18, 90, 0), ("eighth", "down", "R", 62, 130, -12), ("quarter", "up", "L", 66, 90, 14)],
}

def edge(i):
    """Notes that straddle a card's side edges: part inside the card, part out on the page."""
    html = ""
    for kind, d, side, t, size, rot in EDGE[i]:
        pos = "right:calc(100% - 22px)" if side == "L" else "left:calc(100% - 22px)"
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

# One note per service; it follows that service everywhere.
# (id, title, one-liner, note, staff line used on the homepage score)
SERVICES = [
    ("implementation", "Salesforce Implementation", "Roadmapped around your growth plan", "quarter", 2),
    ("platform", "Platform App Development", "Custom apps on the Salesforce platform", "eighth", 0),
    ("training", "Training for Teams and Admins", "For teams and admins", "half", 3),
    ("managed", "Managed Services", "Ongoing admin and improvement", "whole", 1),
    ("marketing", "Marketing Automation", "Marketing Cloud Account Engagement", "sixteenth", 4),
    ("analysis", "Business Analysis & Tech Evaluation", "Process analysis and tech evaluation", "pair", 2),
]


# Album-cover colours: break the brand palette on purpose and follow each service across the site.
COLOR = {"implementation": "#F25C3B", "platform": "#7B5CF0", "training": "#1FB58F",
         "managed": "#F2B632", "marketing": "#E8478B", "analysis": "#2F8BEA"}
COVER_TITLE = {"implementation": "Implementation", "platform": "Platform Apps", "training": "Training",
               "managed": "Managed Services", "marketing": "Marketing Automation", "analysis": "Business Analysis"}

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
    """Six different albums: different material, layout, typography and die-cut details."""
    title = COVER_TITLE[sid].upper()
    words = title.split()
    l1, l2 = (words[0], " ".join(words[1:])) if len(words) > 1 else (words[0], "")
    if n == 0:   # scratched school-desk wood, pencil slot and thumb hole
        base = '<img class="cimg raw" src="assets/covers/wood.jpg" alt="" loading="lazy">'
        grade = "background:#e8832a;mix-blend-mode:color;opacity:.9"
        slot = ('<rect x="46" y="9" width="116" height="15" rx="7.5" fill="FILL" stroke="rgba(255,255,255,.3)" stroke-width=".8"/>'
                '<circle cx="198" cy="16" r="13" fill="FILL" stroke="rgba(255,255,255,.3)" stroke-width=".8"/>')
        sz = fit(24, 150, ART, .47)
        typ = T(188, 172, ART, sz, "osw", CREAM, "end") + T(188, 172 + sz + 3, title, fit(sz, 150, title, .47), "osw", CREAM, "end")
        return sleeve(n, base, grade, "tex-paper", cutout(n, slot), typ)
    if n == 1:   # two-tone blocks; the type changes colour where the blocks meet
        v = "#7B5CF0"
        base = (f'<svg class="cbase" viewBox="0 0 200 200" preserveAspectRatio="none"><rect width="200" height="200" fill="{v}"/>'
                f'<rect width="200" height="118" fill="#ece6d6"/></svg>')
        sz = fit(46, 168, l1, .5)
        y1, y2 = 84, 84 + sz + 2
        txt = (T(16, y1, l1, sz, "osw b", INK_) + T(16, y2, l2, sz, "osw b", INK_, extra='clip-path="url(#cl1)"') +
               T(16, y2, l2, sz, "osw b", "#ece6d6", extra='clip-path="url(#cl2)"') +
               T(16, 22, ART, 8.5, "osw", INK_, extra='letter-spacing=".22em"'))
        defs = '<defs><clipPath id="cl1"><rect width="200" height="118"/></clipPath><clipPath id="cl2"><rect y="118" width="200" height="82"/></clipPath></defs>'
        return sleeve(n, base, "background:transparent", "tex-linen", defs, txt)
    if n == 2:   # botanical shapes on linen
        leaves = "".join(
            f'<g transform="translate({x} {y}) rotate({r}) scale({sc})"><path d="M0 0C6 -34 46 -52 84 -40C80 -6 40 18 0 0Z" fill="{c}"/>'
            f'<path d="M0 0L-16 10" stroke="{c}" stroke-width="3" fill="none"/></g>'
            for x, y, r, sc, c in [(104, 38, 70, 1.0, "#2ec99f"), (36, 120, -10, .9, "#1a8a6c"), (150, 128, 120, 1.0, "#22a984"),
                                   (92, 98, 18, .7, "#3fdcb0"), (10, 28, 40, .6, "#177a5f")])
        base = f'<svg class="cbase" viewBox="0 0 200 200" preserveAspectRatio="none"><rect width="200" height="200" fill="#0c4a3a"/>{leaves}</svg>'
        typ = (T(14, 38, "LYRIC", 30, "ser", "#d9f5e8") + T(14, 66, "SOLUTIONS", fit(30, 172, "SOLUTIONS", .6), "ser", "#d9f5e8") +
               T(186, 186, title, fit(36, 172, title, .6), "ser", "#d9f5e8", "end"))
        return sleeve(n, base, "background:transparent", "tex-linen strong", "", typ)
    if n == 3:   # moody turntable photograph, thumb notch cut into the top edge
        base = '<img class="cimg raw" src="assets/covers/vinyl.jpg" alt="" loading="lazy">'
        grade = "background:linear-gradient(160deg,#f2b632,#7a3d0b);mix-blend-mode:color;opacity:.95"
        notch = ('<path d="M76 -1a24 24 0 0 0 48 0z" fill="FILL" stroke="rgba(255,255,255,.3)" stroke-width=".8"/>'
                 '<path d="M82 0a18 18 0 0 0 36 0" fill="none" stroke="rgba(255,255,255,.18)" stroke-width=".6"/>'
                 '<path d="M88 0a12 12 0 0 0 24 0" fill="none" stroke="rgba(255,255,255,.12)" stroke-width=".6"/>')
        typ = (T(14, 158, ART, fit(26, 172, ART, .72), "wide", "#fbe9bf") + T(15, 178, title, fit(12, 172, title, .74), "wide", "#fbe9bf",
               extra='letter-spacing=".06em"'))
        return sleeve(n, base, grade, "tex-paper", cutout(n, notch), typ)
    if n == 4:   # concert crowd, printed halftone, side opening
        base = '<img class="cimg raw" src="assets/covers/crowd.jpg" alt="" loading="lazy">'
        grade = "background:#e8478b;mix-blend-mode:color;opacity:.95"
        side = ('<rect x="188" y="46" width="22" height="86" rx="8" fill="FILL" stroke="rgba(255,255,255,.3)" stroke-width=".8"/>')
        typ = (T(100, 60, l1, fit(44, 164, l1, .5), "osw b", "#fff1f6", "middle") + T(100, 60 + fit(44, 164, l1, .5) + 2, l2, fit(44, 164, l2, .5), "osw b", "#fff1f6", "middle") +
               T(14, 190, ART, 8.5, "osw", "#fff1f6", extra='letter-spacing=".22em"'))
        return sleeve(n, base, grade, "tex-halftone", cutout(n, side), typ)
    # n == 5: flat illustrated bar chart on blue linen, masking tape on the corner
    hs = [34, 52, 44, 74, 62, 96]
    bars = "".join(f'<rect x="{18 + i*29}" y="{128 - h}" width="19" height="{h}" rx="2" fill="#f3ede0"/>' for i, h in enumerate(hs))
    line = '<polyline points="27,84 56,70 85,78 114,48 143,58 172,24" fill="none" stroke="#ffd166" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    base = (f'<svg class="cbase" viewBox="0 0 200 200" preserveAspectRatio="none"><rect width="200" height="200" fill="#184f93"/>'
            f'<line x1="10" x2="190" y1="130" y2="130" stroke="#f3ede0" stroke-width="2"/>{bars}{line}</svg>')
    tape = '<g transform="rotate(-38 22 14)"><rect x="-14" y="2" width="70" height="24" fill="#e9dfc2" opacity=".82"/><rect x="-14" y="2" width="70" height="24" fill="none" stroke="rgba(0,0,0,.12)"/></g>'
    typ = (T(14, 160, l1, fit(30, 172, l1, .5), "osw b", CREAM) + T(14, 160 + fit(30, 172, l1, .5) + 2, l2, fit(30, 172, l2, .5), "osw b", CREAM) +
           T(186, 18, ART, 8.5, "osw", CREAM, "end", 'letter-spacing=".22em"') + tape)
    return sleeve(n, base, "background:transparent", "tex-linen", "", typ)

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
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Lyric Solutions</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800;900&family=Oswald:wght@500;600;700&family=DM+Serif+Display&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/styles.css">
<script defer src="assets/main.js"></script>
</head>
<body>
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
  <div>
    <a class="foot-big" href="{CAL}" target="_blank" rel="noopener">Let’s talk</a>
    <div class="foot-pills"><a class="pill solid" href="{CAL}" target="_blank" rel="noopener">Schedule time</a><a class="pill" href="tel:{PHONE.replace('-', '')}">{PHONE}</a></div>
    <div class="foot-cols">
      <div><h4>Explore</h4>{foot_nav}</div>
      <div><h4>Services</h4><a href="what-we-do.html#implementation">Implementation</a><a href="what-we-do.html#managed">Managed Services</a><a href="what-we-do.html#marketing">Marketing Automation</a></div>
      <div><h4>Follow</h4><a href="https://www.linkedin.com/company/lyricsolutions/" target="_blank" rel="noopener">LinkedIn</a><a href="https://twitter.com/Lyric_Solutions" target="_blank" rel="noopener">Twitter</a></div>
    </div>
  </div>
  <div>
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
for n, (i, t, one, nk, li) in enumerate(SERVICES):
    fan_items += (f'<a class="cover" href="what-we-do.html#{i}" style="--x:{n-2.5:.2f};--r:{TILT[n]}deg" aria-label="{t}">'
                  f'{cover_sleeve(n, i)}<span class="clbl">{t}</span></a>')
cards = fan_items

badge = ('<div class="badge" aria-hidden="true"><svg viewBox="0 0 100 100"><defs><path id="c" d="M50 50m-38 0a38 38 0 1 1 76 0a38 38 0 1 1-76 0"/></defs>'
         '<text><textPath href="#c" textLength="236" lengthAdjust="spacing">THE ART OF IMPLEMENTATION · </textPath></text></svg></div>')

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

home = f"""
<div class="hero-wrap">
<section class="hero">
  <span class="sticker">CRM Tuned for Performance</span>
  <h1 class="ol" aria-label="Lyric Solutions"><span class="fill">Lyric Solutions</span><span class="out" aria-hidden="true">Lyric Solutions</span></h1>
  <p class="lede">Salesforce solutions that perform. Get out of spreadsheets and get in control of your business.</p>
  <div class="btns"><a class="btn dark" href="{CAL}" target="_blank" rel="noopener">Schedule time to talk</a><a class="btn line" href="what-we-do.html">Explore our expertise</a></div>
  {badge}
  <div class="fan">{cards}</div>
</section>
</div>

<section class="stack">
  {scatter(INK, 5, 22, 70, 170, (-3, 95), (1, 97), (.05, .09), "stack-notes")}
  <article class="sc dark first" data-dk>
    <div class="bg"></div>{bgnotes("#fff", 11, 4)}{edge(1)}
    <div class="txt"><span class="lbl">Salesforce Implementation</span><h2>Where strategy meets Salesforce: the art of implementation</h2><p>We roadmap and execute the Salesforce piece of your growth plan, shaped around how your business really operates.</p><a class="go" href="what-we-do.html#implementation">See implementation</a></div>
    <div class="panel">{anim}</div>
  </article>
  <div class="gap"></div>
  <article class="sc light">
    {bgnotes(INK, 23, 4)}{edge(2)}
    <div class="txt"><span class="lbl">Industry focus</span><h2>Built for healthcare and life sciences</h2><p>Complex relationships, regulated data and long cycles: Salesforce tuned for the people who run them.</p><a class="go" href="who-we-help.html">Who we help</a></div>
    <div class="panel media"><img class="slide s0" src="assets/media/hc-doctors-devices.jpg" alt="" loading="lazy"><div class="vlist" aria-label="Healthcare and life sciences at work"><video muted playsinline preload="metadata" src="assets/media/video/doctor-laptop.mp4"></video><video muted playsinline preload="metadata" src="assets/media/video/medical-team.mp4"></video><video muted playsinline preload="metadata" src="assets/media/video/scientist-microscope.mp4"></video><video muted playsinline preload="metadata" src="assets/media/video/pharmacy-lab.mp4"></video><video muted playsinline preload="metadata" src="assets/media/video/researcher-lab.mp4"></video></div></div>
  </article>
  <div class="gap"></div>
  <article class="sc blue" data-dk>
    {bgnotes("#fff", 37, 4)}{edge(3)}
    <div class="txt"><span class="lbl">Managed services</span><h2>Keep Salesforce in tune after launch</h2><p>Ongoing administration, support and improvement as your business changes.</p><a class="go" href="what-we-do.html#managed">See managed services</a></div>
    <div class="panel media">{dash}{video("managed-services")}</div>
  </article>
</section>
"""

ln_y = [50, 110, 170, 230, 290]
score_lines = "".join(f'<span class="ln" style="top:{y}px"></span>' for y in ln_y)
score_items = ""
for n, (i, t, one, nk, li) in enumerate(SERVICES):
    d = "down" if li <= 2 else "up"
    score_items += (f'<a class="it" href="what-we-do.html#{i}" style="left:{n*100/6:.2f}%;top:{ln_y[li]-65}px" aria-label="{t}">'
                    f'{note_svg(nk, d, INK, BLUE)}</a>')
caps = "".join(f'<a href="what-we-do.html#{s[0]}">{s[1]}<small>{s[2]}</small></a>' for s in SERVICES)
home += f"""
<section class="score-sec">
  <h2 class="reveal">One score, six movements</h2>
  <p class="sub reveal">Everything we do is written to play together.</p>
  <div class="scroller"><div class="score">{score_lines}{score_items}</div>
  <div class="caps">{caps}</div></div>
</section>

{clients_block()}
"""
page("index.html", "Salesforce Consulting", "Independent Salesforce agency for healthcare and life sciences. CRM Tuned for Performance.", home)

# ------------------------------------------------------------- WHAT WE DO ---
DESC = {
 "implementation": ("Salesforce CRM", "We roadmap and execute the Salesforce component of your growth plan: collaborative blueprinting, build, demonstrations and go-live, shaped around how your business actually operates."),
 "platform": ("Salesforce CRM", "Custom applications and process automation built on the Salesforce platform, for the workflows a standard CRM was never designed to carry."),
 "training": ("Salesforce CRM", "Hands-on training so users adopt the system and admins can confidently run it day to day."),
 "managed": ("Salesforce CRM", "Ongoing administration, support and improvements so Salesforce keeps pace as your business evolves."),
 "marketing": ("Marketing Cloud Account Engagement", "Marketing Cloud Account Engagement to align marketing and sales on one view of the customer."),
 "analysis": ("Advisory", "Independent analysis of your processes and an honest evaluation of the technology options before you commit."),
}
rows = "".join(f"""<article class="svc" id="{i}" style="--sc:{BLUE}"><div class="svc-l"><div class="svc-note">{art_notes([(nk, li, .5)], 200, 150, .75, "currentColor")}</div>
<h3>{t}</h3><span class="cat">{DESC[i][0]}</span></div>
<div class="svc-m"><p class="reveal">{DESC[i][1]}</p></div><div class="svc-r">{svc_anim(i, BLUE)}</div></article>"""
               for n, (i, t, _, nk, li) in enumerate(SERVICES, 1))
wwd = f"""
<section class="page-hero"><h1>What we do</h1><p>Change management and process automation, with Salesforce at the core.</p></section>
{rows}
{inline_cta("Not sure which service fits? Start with a conversation.")}
"""
page("what-we-do.html", "What We Do", "Salesforce implementation, platform app development, training, managed services, marketing automation and business analysis.", wwd, "what-we-do.html")

# ------------------------------------------------------------ WHO WE HELP ---
who = f"""
<section class="page-hero"><h1>Who we help</h1><p>Partner with the Salesforce team that speaks your language.</p></section>
<section class="industry" id="healthcare">
  <div><span class="k">01</span><h2>Healthcare</h2></div>
  <div><p>Clinics and healthcare organizations run on relationships, referrals and process. We tune Salesforce to the way care teams, front offices and growth teams actually work.</p><p class="todo">Content to be confirmed with Tony: healthcare use cases, outcomes and a client story.</p></div>
  <div class="ph"><img src="assets/media/hc-doctors-laptop.jpg" alt="Two healthcare professionals reviewing a record on a laptop" loading="lazy"></div>
</section>
<section class="industry alt" id="life-sciences" data-dk>
  <div><span class="k">02</span><h2>Life sciences</h2></div>
  <div><p>Life sciences companies need CRM that respects complex sales cycles, stakeholders and data. We build Salesforce around the way your products reach the people who need them.</p><p class="todo">Content to be confirmed with Tony: life sciences use cases, outcomes and a client story.</p></div>
  <div class="ph"><img src="assets/media/ls-scientist-microscope.jpg" alt="Scientist at a microscope with a laptop showing sample data" loading="lazy"></div>
</section>
{clients_block()}
{inline_cta()}
"""
page("who-we-help.html", "Who We Help", "Salesforce consulting for healthcare and life sciences organizations.", who, "who-we-help.html")

# ---------------------------------------------------------------- APPROACH --
steps = [
    ("Listen", "Discovery & business analysis", "We start by learning how your people actually work: your processes, your spreadsheets, the places things fall through.", "ring"),
    ("Blueprint", "Collaborative design", "Together we draft the arrangement: requirements, data model and automation, reviewed with your team in demos before anything is built.", "note"),
    ("Compose", "Build, automate, train", "We configure and extend Salesforce around your process, then train teams and admins so everyone plays from the same sheet.", "stripes"),
    ("Perform", "Launch & ongoing improvement", "Go-live is the first performance, not the last. Managed services keep Salesforce tuned as your business changes.", "half"),
]
nums = "".join(f"<span>{i}</span>" for i in range(1, 5))
shp = "".join(f'<svg class="{"on" if i == 0 else ""}" viewBox="0 0 80 80">{inner(shape(k, "#ffffff", "#6e9be0"))}</svg>' for i, (*_, k) in enumerate(steps))
heads = "".join(f'<h3 class="{"on" if i == 0 else ""}">{a}</h3>' for i, (a, *_) in enumerate(steps))
paras = "".join(f'<p class="{"on" if i == 0 else ""}"><strong style="display:block;color:#6e9be0;font-size:12px;letter-spacing:.14em;text-transform:uppercase;margin-bottom:8px">{b}</strong>{c}</p>' for i, (_, b, c, _) in enumerate(steps))
appr = f"""
<section class="page-hero"><h1>Our approach</h1><p>A good score is written with the whole ensemble in the room.</p></section>
<section class="stepper" id="stepper" data-steps="4"><div class="pin" data-dk><canvas class="wave" aria-hidden="true"></canvas>
  <div><div class="num"><div class="strip">{nums}</div></div><div class="shape">{shp}</div></div>
  <div class="body">{heads}{paras}<div class="dots"><i class="on"></i><i></i><i></i><i></i></div></div>
</div></section>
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
about = f"""
<section class="page-hero"><h1>About Lyric</h1><p>An independent Salesforce agency for healthcare and life sciences.</p></section>
<section class="statement"><h2>There is an art to Salesforce, and we have mastered it.</h2>
<p>Lyric roadmaps and executes the Salesforce component of your growth plan. Our Salesforce-certified business management professionals sculpt the platform to engage your audiences, sell your products and services, and support your customers.</p></section>
<section class="values" data-dk><h2>Our values</h2><div class="val-grid">
  <div class="val"><span class="k">1</span><h3>In harmony with you</h3><p>We assume your business needs as our own.</p><p class="todo">Placeholder: replace with copy from lyricsolutions.com/values.</p></div>
  <div class="val"><span class="k">2</span><h3>Craft over shortcuts</h3><p>Tuned, tested and trained, not just installed.</p></div>
  <div class="val"><span class="k">3</span><h3>Give back</h3><p>Through LyriCares we support causes our team believes in.</p></div>
</div></section>
<section class="leader"><div class="leader-photo">{art_notes([("quarter", 1, .5)], 200, 200, .9)}</div>
<div><h3>Tony Bagdy</h3><p class="role">Lyric Solutions</p><p class="todo">Bio and title to come from Tony. Add a portrait to assets/ and swap the placeholder.</p></div></section>
<section class="clients" id="lyricares"><h2>LyriCares</h2><p class="sub">Causes we support.</p><div class="logo-grid">{cause_tiles}</div></section>
"""
page("about.html", "About Lyric", "Lyric Solutions is an independent Salesforce agency serving healthcare and life sciences.", about, "about.html")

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
