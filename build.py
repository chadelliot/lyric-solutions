#!/usr/bin/env python3
"""Builds the static Lyric Solutions site. Run: python3 build.py  then  python3 -m http.server 8123"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
CAL = "https://calendly.com/lyricsolutions/introductions_and_salesforce_plans"
PHONE = "1-312-971-2225"
BLUE, INK, GRAY = "#0d3f88", "#0b0f1a", "#aeb3c1"

NAV = [("what-we-do.html", "What We Do"), ("who-we-help.html", "Who We Help"),
       ("approach.html", "Our Approach"), ("about.html", "About")]

# ---- monochrome geometric shapes (80x80 box) -------------------------------
def shape(kind, c1=INK, c2=BLUE):
    s = {
        "circle": f'<circle cx="40" cy="40" r="28" fill="{c1}"/>',
        "half": f'<path d="M12 56a28 28 0 0 1 56 0z" fill="{c2}"/>',
        "note": f'<rect x="46" y="10" width="7" height="48" fill="{c1}"/><circle cx="38" cy="58" r="14" fill="{c1}"/>',
        "tri": f'<path d="M40 12L68 62H12z" fill="{c2}"/>',
        "ring": f'<circle cx="40" cy="40" r="24" fill="none" stroke="{c1}" stroke-width="10"/>',
        "diamond": f'<path d="M40 8L72 40L40 72L8 40z" fill="{c1}"/>',
        "stripes": "".join(f'<rect x="{8+i*16}" y="12" width="9" height="56" fill="{c2 if i%2 else c1}"/>' for i in range(4)),
    }[kind]
    return f'<svg viewBox="0 0 80 80" aria-hidden="true">{s}</svg>'

def art(kinds, w=200, h=140, lines=3):
    """Panel art: thin staff lines with 1-2 shapes sitting on them."""
    gap = h / (lines + 1)
    ls = "".join(f'<line x1="0" x2="{w}" y1="{gap*(i+1):.0f}" y2="{gap*(i+1):.0f}" stroke="currentColor" stroke-width="1.4" opacity=".55"/>' for i in range(lines))
    sh = ""
    for n, (k, li, xf) in enumerate(kinds):
        y = gap * (li + 1) - 54 * (h / 140)
        sc = 0.78 * (h / 140)
        inner = shape(k, "currentColor", BLUE).replace('<svg viewBox="0 0 80 80" aria-hidden="true">', '').replace('</svg>', '')
        sh += f'<g transform="translate({w*xf:.0f} {y:.0f}) scale({sc:.2f})">{inner}</g>'
    return f'<svg viewBox="0 0 {w} {h}" aria-hidden="true">{ls}{sh}</svg>'

SERVICES = [
    ("implementation", "Salesforce Implementation", "Roadmapped around your growth plan", "note",
     [("note", 1, .18), ("circle", 2, .58)]),
    ("platform", "Platform App Development", "Custom apps on the Salesforce platform", "diamond",
     [("diamond", 2, .2), ("ring", 1, .6)]),
    ("training", "Training for Teams and Admins", "For teams and admins", "tri",
     [("tri", 2, .25), ("circle", 0, .6)]),
    ("managed", "Managed Services", "Ongoing admin and improvement", "ring",
     [("ring", 2, .22), ("stripes", 1, .6)]),
    ("marketing", "Marketing Automation", "Marketing Cloud Account Engagement", "half",
     [("half", 2, .2), ("note", 0, .62)]),
    ("analysis", "Business Analysis & Tech Evaluation", "Process analysis and tech evaluation", "stripes",
     [("stripes", 2, .2), ("diamond", 1, .62)]),
]

def page(filename, title, desc, body, active=""):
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
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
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
<main>
{body}
</main>
<footer class="foot">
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

def inline_cta(h="Looking for a Salesforce team that speaks your language?"):
    return f'<section class="cta-inline"><h2>{h}</h2><a class="btn" href="{CAL}" target="_blank" rel="noopener">Schedule time to talk</a></section>'

clients = ["Ethos Labs", "Eon Clinics", "Purdy Products", "W8LESS", "ACO", "University of Southern California",
           "Twenty & Oak", "Cogknition", "GES", "goodcounsel", "Mediamint"]

def clients_block():
    tiles = "".join(f'<div class="logo-tile">{c}</div>' for c in clients)
    return f"""<section class="clients">
  <h2 class="reveal">Trust built through collaboration</h2>
  <p class="sub reveal">Healthcare, life sciences and growth-minded companies rely on Lyric to put Salesforce to work.</p>
  <div class="logo-grid">{tiles}</div>
</section>"""

# ---------------------------------------------------------------- HOME ------
cards = "".join(
    f'<a class="card" href="what-we-do.html#{i}"><div class="art">{art(sh)}</div><span class="num">0{n}</span><h3>{t}</h3><p>{one}</p></a>'
    for n, (i, t, one, _, sh) in enumerate(SERVICES, 1))

badge = ('<div class="badge" aria-hidden="true"><svg viewBox="0 0 100 100"><defs><path id="c" d="M50 50m-38 0a38 38 0 1 1 76 0a38 38 0 1 1-76 0"/></defs>'
         '<text><textPath href="#c">Salesforce · Healthcare · Life Sciences · </textPath></text></svg></div>')

big_panel_1 = art([("note", 2, .15), ("circle", 3, .5), ("diamond", 1, .7)], 400, 300, 5)
big_panel_2 = art([("half", 3, .12), ("ring", 2, .45), ("tri", 3, .72)], 400, 300, 5)
big_panel_3 = art([("stripes", 3, .12), ("note", 1, .48), ("ring", 4, .74)], 400, 300, 5)

# score: staff with a shape per service
ln_y = [50, 110, 170, 230, 290]
placements = [2, 0, 3, 1, 4, 2]
score_lines = "".join(f'<span class="ln" style="top:{y}px"></span>' for y in ln_y)
score_items = "".join(
    f'<a class="it" href="what-we-do.html#{s[0]}" style="left:{i*100/6:.2f}%;top:{ln_y[placements[i]]-76}px" aria-label="{s[1]}">{shape(s[3], INK, BLUE)}</a>'
    for i, s in enumerate(SERVICES))
caps = "".join(f'<a href="what-we-do.html#{s[0]}">{s[1]}<small>{s[2]}</small></a>' for s in SERVICES)

home = f"""
<section class="hero">
  <canvas id="wave" aria-hidden="true"></canvas>
  <span class="sticker">CRM Tuned for Performance</span>
  <h1>Lyric Solutions</h1>
  <p class="lede">Salesforce solutions that perform. Get out of spreadsheets and get in control of your business.</p>
  <div class="btns"><a class="btn dark" href="{CAL}" target="_blank" rel="noopener">Schedule time to talk</a><a class="btn line" href="what-we-do.html">Explore our expertise</a></div>
  {badge}
  <div class="cards">{cards}</div>
  <a class="tab" href="who-we-help.html"><span class="mouse"></span><span>Who we help<small>Healthcare · Life Sciences</small></span></a>
</section>

<section class="stack">
  <p class="stack-head">What we do</p>
  <article class="sc dark">
    <div class="txt"><span class="lbl">Salesforce Implementation</span><h2>Where strategy meets Salesforce: the art of implementation</h2><p>We roadmap and execute the Salesforce piece of your growth plan, shaped around how your business really operates.</p><a class="go" href="what-we-do.html#implementation">See implementation</a></div>
    <div class="panel">{big_panel_1}</div>
  </article>
  <div class="gap"></div>
  <article class="sc light">
    <div class="txt"><span class="lbl">Industry focus</span><h2>Built for healthcare and life sciences</h2><p>Complex relationships, regulated data and long cycles: Salesforce tuned for the people who run them.</p><a class="go" href="who-we-help.html">Who we help</a></div>
    <div class="panel">{big_panel_2}</div>
  </article>
  <div class="gap"></div>
  <article class="sc blue">
    <div class="txt"><span class="lbl">Managed services</span><h2>Keep Salesforce in tune after launch</h2><p>Ongoing administration, support and improvement as your business changes.</p><a class="go" href="what-we-do.html#managed">See managed services</a></div>
    <div class="panel">{big_panel_3}</div>
  </article>
</section>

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
rows = "".join(f"""<article class="svc" id="{i}"><div><span class="k">{n:02d}</span><span class="cat">{DESC[i][0]}</span></div>
<div><h3 class="reveal">{t}</h3><p class="reveal">{DESC[i][1]}</p></div><div class="ill">{art(sh)}</div></article>"""
               for n, (i, t, _, _, sh) in enumerate(SERVICES, 1))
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
  <div class="ill">{art([("note", 2, .2), ("circle", 1, .6)])}</div>
</section>
<section class="industry alt" id="life-sciences">
  <div><span class="k">02</span><h2>Life sciences</h2></div>
  <div><p>Life sciences companies need CRM that respects complex sales cycles, stakeholders and data. We build Salesforce around the way your products reach the people who need them.</p><p class="todo">Content to be confirmed with Tony: life sciences use cases, outcomes and a client story.</p></div>
  <div class="ill">{art([("ring", 2, .2), ("stripes", 1, .6)])}</div>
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
def inner(svg): return svg.split(">",1)[1].rsplit("</svg>",1)[0]
shp = "".join(f'<svg class="{"on" if i == 0 else ""}" viewBox="0 0 80 80">{inner(shape(k, "#ffffff", "#6e9be0"))}</svg>' for i, (*_, k) in enumerate(steps))
heads = "".join(f'<h3 class="{"on" if i == 0 else ""}">{a}</h3>' for i, (a, *_) in enumerate(steps))
paras = "".join(f'<p class="{"on" if i == 0 else ""}"><strong style="display:block;color:#6e9be0;font-size:12px;letter-spacing:.14em;text-transform:uppercase;margin-bottom:8px">{b}</strong>{c}</p>' for i, (_, b, c, _) in enumerate(steps))
appr = f"""
<section class="page-hero"><h1>Our approach</h1><p>A good score is written with the whole ensemble in the room.</p></section>
<section class="stepper" id="stepper" data-steps="4"><div class="pin">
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
cause_tiles = "".join(f'<a class="logo-tile" href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in causes)
about = f"""
<section class="page-hero"><h1>About Lyric</h1><p>An independent Salesforce agency for healthcare and life sciences.</p></section>
<section class="statement"><h2>There is an art to Salesforce, and we have mastered it.</h2>
<p>Lyric roadmaps and executes the Salesforce component of your growth plan. Our Salesforce-certified business management professionals sculpt the platform to engage your audiences, sell your products and services, and support your customers.</p></section>
<section class="values"><h2>Our values</h2><div class="val-grid">
  <div class="val"><span class="k">1</span><h3>In harmony with you</h3><p>We assume your business needs as our own.</p><p class="todo">Placeholder: replace with copy from lyricsolutions.com/values.</p></div>
  <div class="val"><span class="k">2</span><h3>Craft over shortcuts</h3><p>Tuned, tested and trained, not just installed.</p></div>
  <div class="val"><span class="k">3</span><h3>Give back</h3><p>Through LyriCares we support causes our team believes in.</p></div>
</div></section>
<section class="leader"><div class="leader-photo">{art([("note", 2, .3)], 200, 200)}</div>
<div><h3>Tony Bagdy</h3><p class="role">Lyric Solutions</p><p class="todo">Bio and title to come from Tony. Add a portrait to assets/ and swap the placeholder.</p></div></section>
<section class="clients" id="lyricares"><h2>LyriCares</h2><p class="sub">Causes we support.</p><div class="logo-grid">{cause_tiles}</div></section>
{inline_cta()}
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
page("contact.html", "Let’s Talk", "Schedule time with Lyric Solutions.", contact)
print("built")
