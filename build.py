#!/usr/bin/env python3
"""Builds the static Lyric Solutions site. Run: python3 build.py  then  python3 -m http.server 8000"""
import os, textwrap

ROOT = os.path.dirname(os.path.abspath(__file__))
CAL = "https://calendly.com/lyricsolutions/introductions_and_salesforce_plans"
PHONE = "1-312-971-2225"

NAV = [("what-we-do.html", "What We Do"), ("who-we-help.html", "Who We Help"),
       ("approach.html", "Our Approach"), ("about.html", "About Lyric")]

# --- music note SVG glyphs (original artwork) --------------------------------
def note(kind="quarter", cls=""):
    head = '<ellipse cx="22" cy="78" rx="14" ry="10" transform="rotate(-20 22 78)"/>'
    if kind == "quarter":
        body = head + '<rect x="33" y="14" width="4" height="64"/>'
    elif kind == "eighth":
        body = head + '<rect x="33" y="14" width="4" height="64"/><path d="M37 14c6 14 24 18 24 40-6-12-16-14-24-16z"/>'
    elif kind == "pair":
        body = ('<ellipse cx="22" cy="78" rx="14" ry="10" transform="rotate(-20 22 78)"/>'
                '<ellipse cx="72" cy="68" rx="14" ry="10" transform="rotate(-20 72 68)"/>'
                '<rect x="33" y="22" width="4" height="56"/><rect x="83" y="12" width="4" height="56"/>'
                '<path d="M33 22L87 10v12L33 34z"/>')
    elif kind == "chord":
        body = ('<ellipse cx="30" cy="84" rx="14" ry="10" transform="rotate(-20 30 84)"/>'
                '<ellipse cx="30" cy="62" rx="14" ry="10" transform="rotate(-20 30 62)"/>'
                '<ellipse cx="30" cy="40" rx="14" ry="10" transform="rotate(-20 30 40)"/>'
                '<rect x="41" y="10" width="4" height="74"/>')
    elif kind == "rest":
        body = '<path d="M30 14h26l-14 20 16 18-12 14c10 0 18 6 18 16 0 12-10 18-22 14 8-2 12-6 10-12-4-6-16-4-14-14 2-6 8-8 12-12L30 14z"/>'
    else:  # half
        body = '<ellipse cx="22" cy="78" rx="14" ry="10" transform="rotate(-20 22 78)" fill="none" stroke="currentColor" stroke-width="5"/><rect x="33" y="14" width="4" height="64"/>'
    return f'<svg class="note {cls}" viewBox="0 0 100 100" fill="currentColor" aria-hidden="true">{body}</svg>'

def staff(cls="", lines=5):
    ys = "".join(f'<line x1="0" x2="1000" y1="{20+i*14}" y2="{20+i*14}"/>' for i in range(lines))
    return f'<svg class="staff {cls}" viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true" stroke="currentColor" stroke-width="1.2">{ys}</svg>'

LOGO = '<span class="logo-mark">{}</span><span class="logo-word">Lyric<b>Solutions</b></span>'.format(note("eighth"))

def arrow_btn(label, href, style="primary", ext=False):
    t = ' target="_blank" rel="noopener"' if ext else ""
    return (f'<a class="btn btn-{style}" href="{href}"{t}><span class="btn-label"><span>{label}</span><span>{label}</span></span>'
            '<svg class="btn-arrow" viewBox="0 0 8 8" aria-hidden="true"><path d="M7.4 7.4H6.1V1.3H0V0h7.4z"/></svg></a>')

def page(filename, title, desc, body, active=""):
    nav = "".join(f'<a href="{h}" class="{"on" if h==active else ""}">{l}</a>' for h, l in NAV)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Lyric Solutions</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="assets/styles.css">
<script defer src="assets/main.js"></script>
</head>
<body>
<header class="site-header">
  <a class="logo" href="index.html" aria-label="Lyric Solutions home">{LOGO}<span class="tag">CRM Tuned for Performance</span></a>
  <nav class="main-nav" id="nav">{nav}</nav>
  <div class="header-cta">
    <a class="phone" href="tel:{PHONE.replace('-','')}">{PHONE}</a>
    {arrow_btn("Let’s Talk", "contact.html", "blue")}
  </div>
  <button class="burger" aria-label="Menu" aria-controls="nav" aria-expanded="false"><span></span><span></span></button>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="foot-grid">
    <div class="foot-big">Every business has its rhythm.</div>
    <div><h4>Company</h4>{''.join(f'<a href="{h}"><i>{n}</i>{l}</a>' for n,(h,l) in enumerate(NAV,1))}</div>
    <div><h4>Explore</h4><a href="what-we-do.html#implementation"><i>1</i>Salesforce Implementation</a><a href="what-we-do.html#managed"><i>2</i>Managed Services</a><a href="who-we-help.html#healthcare"><i>3</i>Healthcare</a><a href="who-we-help.html#life-sciences"><i>4</i>Life Sciences</a></div>
    <div class="foot-cta"><p>Every great project starts with a conversation.</p>{arrow_btn("Talk later?", "contact.html", "blue")}</div>
  </div>
  <div class="foot-row">
    <span>© 2026 Lyric Data Solutions LLC</span>
    <span><a href="https://www.linkedin.com/company/lyricsolutions/" target="_blank" rel="noopener">LinkedIn</a> · <a href="https://twitter.com/Lyric_Solutions" target="_blank" rel="noopener">Twitter</a></span>
    <span>Independent Salesforce agency · {PHONE}</span>
  </div>
</footer>
</body>
</html>"""
    with open(os.path.join(ROOT, filename), "w") as f:
        f.write(html)

def cta_band(h="Looking for a Salesforce team that speaks your language?"):
    return f"""<section class="cta-split">
  <div class="cta-copy"><h2 class="reveal">{h}</h2>
    <div class="cta-foot"><p class="reveal">Tell us how your business really runs. We’ll show you what Salesforce can do about it.</p>{arrow_btn("Let’s Talk", "contact.html", "dark")}</div></div>
  <div class="cta-art">{staff("s1")}{note("pair","n1")}{note("quarter","n2")}{note("eighth","n3")}</div>
</section>"""

# ---------------------------------------------------------------- HOME ------
approach_steps = [
 ("Listen", "Discovery & business analysis", "We start by learning how your people actually work: your processes, your spreadsheets, the places things fall through. Every score begins with a theme.", "quarter"),
 ("Blueprint", "Collaborative design", "Together we draft the arrangement: requirements, data model, and automation, reviewed with your team in demos before anything is built.", "pair"),
 ("Compose", "Build, automate, train", "We configure and extend Salesforce around your process, then train teams and admins so everyone plays from the same sheet.", "chord"),
 ("Perform", "Launch & ongoing improvement", "Go-live is the first performance, not the last. Managed services keep Salesforce tuned as your business changes.", "rest"),
]

def approach_block():
    nums = "".join(f"<div>{i}</div>" for i in range(1, 5))
    heads = "".join(f"<div>{a}</div>" for a, *_ in approach_steps)
    texts = "".join(f"<div><p>{c}</p></div>" for _, _, c, _ in approach_steps)
    notes = "".join(f'<div class="stage-note" data-i="{i}">{note(k)}</div>' for i, (*_, k) in enumerate(approach_steps))
    return f"""<section class="blue-scroll" id="approach-scroll" data-steps="4">
  <div class="blue-top">
    <div><h2 class="reveal">Our approach</h2></div>
    <div class="blue-top-r"><p class="reveal">We put the same care into every part of the engagement, so technology, process and people play as one.</p></div>
  </div>
  <div class="blue-track">
    <div class="blue-stage">
      <div class="stage-left">
        <div class="stage-num"><div class="strip">{nums}</div></div>
        <div class="stage-art">{staff("light")}{notes}</div>
      </div>
      <div class="stage-right">
        <div class="stage-head"><div class="strip">{heads}</div></div>
        <div class="stage-text"><div class="strip">{texts}</div></div>
        <div class="stage-dots"><span class="d on"></span><span class="d"></span><span class="d"></span><span class="d"></span></div>
      </div>
    </div>
  </div>
</section>"""

clients = ["Ethos Labs", "Eon Clinics", "Purdy Products", "W8LESS", "ACO", "University of Southern California",
           "Twenty & Oak", "Cogknition", "GES", "goodcounsel", "Mediamint"]

def clients_block():
    tiles = "".join(f'<div class="logo-tile reveal">{c}</div>' for c in clients)
    return f"""<section class="clients">
  <div class="split-head"><h2 class="reveal">Trust that is built through collaboration</h2></div>
  <div class="split-head sub"><h3 class="reveal">Clients</h3><p class="reveal">Healthcare, life sciences and growth-minded companies rely on Lyric to put Salesforce to work.</p></div>
  <div class="logo-grid">{tiles}</div>
</section>"""

home = f"""
<section class="hero">
  <div class="hero-copy">
    <p class="eyebrow reveal">Independent Salesforce agency</p>
    <h1 class="reveal">Salesforce Solutions that Perform</h1>
    <div class="hero-sub reveal">
      <p>Get out of spreadsheets and get in control of your business. Lyric brings your processes, people and Salesforce into harmony.</p>
      <div class="btn-row">{arrow_btn("Schedule Time to Talk About Your Possibilities", CAL, "blue", True)}</div>
    </div>
  </div>
  <div class="hero-art">
    {staff("s1")}{staff("s2")}
    {note("quarter","n1")}{note("eighth","n2")}{note("pair","n3")}{note("chord","n4")}{note("half","n5")}{note("eighth","n6")}
    <div class="hero-caption"><span>Our Mission</span><span>To tune Salesforce to the way your business really performs.</span></div>
  </div>
</section>

<section class="statement">
  <h2 class="reveal">Every business has its rhythm. We make the technology work in harmony.</h2>
  <div class="statement-r">
    <p class="reveal">Lyric Solutions designs, implements and optimizes Salesforce so your people, processes and data move together. There is an art to it, and it is the art we have mastered.</p>
  </div>
</section>

<section class="grid-cards" id="services">
  <div class="card-row">
    <a class="card reveal" href="what-we-do.html#implementation"><span class="k">01</span><h3>Salesforce Implementation</h3><p>Roadmapped and executed around your growth plan.</p>{note("quarter","cn")}</a>
    <a class="card reveal" href="what-we-do.html#platform"><span class="k">02</span><h3>Platform App Development</h3><p>Custom apps and automation on the Salesforce platform.</p>{note("pair","cn")}</a>
    <a class="card reveal" href="what-we-do.html#managed"><span class="k">03</span><h3>Managed Services</h3><p>Ongoing administration and improvement, kept in tune.</p>{note("chord","cn")}</a>
  </div>
</section>

{approach_block()}

<section class="who-strip">
  <h2 class="reveal">The Salesforce team that speaks your language</h2>
  <div class="who-tiles">
    <a class="who-tile reveal" href="who-we-help.html#healthcare"><span>Healthcare</span>{arrow_btn("Explore","who-we-help.html#healthcare","dark")}</a>
    <a class="who-tile reveal" href="who-we-help.html#life-sciences"><span>Life Sciences</span>{arrow_btn("Explore","who-we-help.html#life-sciences","dark")}</a>
  </div>
</section>

{clients_block()}
{cta_band()}
"""
page("index.html", "Salesforce Consulting", "Independent Salesforce agency for healthcare and life sciences. CRM Tuned for Performance.", home)

# ------------------------------------------------------------- WHAT WE DO ---
services = [
 ("implementation", "Salesforce Implementation", "Salesforce CRM", "quarter",
  "We roadmap and execute the Salesforce component of your growth plan: collaborative blueprinting, build, demonstrations and go-live, shaped around how your business actually operates."),
 ("platform", "Platform App Development", "Salesforce CRM", "pair",
  "Custom applications and process automation built on the Salesforce platform, for the workflows a standard CRM was never designed to carry."),
 ("training", "Training for Teams and Admins", "Salesforce CRM", "eighth",
  "Hands-on training so users adopt the system and admins can confidently run it day to day."),
 ("managed", "Managed Services", "Salesforce CRM", "chord",
  "Ongoing administration, support and improvements so Salesforce keeps pace as your business evolves."),
 ("marketing", "Marketing Automation", "Marketing Cloud Account Engagement", "half",
  "Marketing Cloud Account Engagement to align marketing and sales on one view of the customer."),
 ("analysis", "Business Analysis & Technology Evaluation", "Advisory", "rest",
  "Independent analysis of your processes and an honest evaluation of the technology options before you commit."),
]
rows = "".join(f"""<article class="svc" id="{i}"><div class="svc-l"><span class="k">{n:02d}</span><span class="cat">{cat}</span></div>
<div class="svc-m"><h3 class="reveal">{t}</h3><p class="reveal">{d}</p></div><div class="svc-r">{note(k)}</div></article>"""
 for n, (i, t, cat, k, d) in enumerate(services, 1))
wwd = f"""
<section class="page-hero">
  <div class="ph-l"><h1 class="reveal">What We Do</h1></div>
  <div class="ph-r"><p class="reveal">Change management and process automation, with Salesforce at the core.</p></div>
</section>
<section class="svc-list">{rows}</section>
{cta_band("Not sure which service fits? Start with a conversation.")}
"""
page("what-we-do.html", "What We Do", "Salesforce implementation, platform app development, training, managed services, marketing automation and business analysis.", wwd, "what-we-do.html")

# ------------------------------------------------------------ WHO WE HELP ---
who = f"""
<section class="page-hero">
  <div class="ph-l"><h1 class="reveal">Who We Help</h1></div>
  <div class="ph-r"><p class="reveal">Partner with the Salesforce team that speaks your language.</p></div>
</section>
<section class="industry" id="healthcare">
  <div class="ind-l"><span class="k">01</span><h2 class="reveal">Healthcare</h2></div>
  <div class="ind-r"><p class="reveal">Clinics and healthcare organizations run on relationships and referrals, and on process. We tune Salesforce to the way care teams, front offices and growth teams actually work.</p><p class="todo">Content to be confirmed with Tony: healthcare use cases, outcomes and a client story.</p></div>
  <div class="ind-art">{staff("s1")}{note("pair","n1")}{note("quarter","n2")}</div>
</section>
<section class="industry alt" id="life-sciences">
  <div class="ind-l"><span class="k">02</span><h2 class="reveal">Life Sciences</h2></div>
  <div class="ind-r"><p class="reveal">Life sciences companies need CRM that respects complex sales cycles, stakeholders and data. We build Salesforce around the way your products reach the people who need them.</p><p class="todo">Content to be confirmed with Tony: life sciences use cases, outcomes and a client story.</p></div>
  <div class="ind-art">{staff("s1")}{note("chord","n1")}{note("eighth","n2")}</div>
</section>
{clients_block()}
{cta_band()}
"""
page("who-we-help.html", "Who We Help", "Salesforce consulting for healthcare and life sciences organizations.", who, "who-we-help.html")

# ---------------------------------------------------------------- APPROACH --
appr = f"""
<section class="page-hero">
  <div class="ph-l"><h1 class="reveal">Our Approach</h1></div>
  <div class="ph-r"><p class="reveal">A good score is written with the whole ensemble in the room.</p></div>
</section>
{approach_block()}
<section class="statement">
  <h2 class="reveal">Collaboration, demonstration and training come standard.</h2>
  <div class="statement-r"><p class="reveal">Clients see working Salesforce early and often, shape it with us, and leave with teams trained to run it. After launch, managed services keep improving it.</p></div>
</section>
{cta_band()}
"""
page("approach.html", "Our Approach", "How Lyric Solutions turns business complexity into working Salesforce.", appr, "approach.html")

# ------------------------------------------------------------------- ABOUT --
causes = [("Pledge 1 Percent", "https://pledge1percent.org/"), ("Refugee One", "http://www.refugeeone.org/"),
          ("Lakeview Pantry", "https://www.lakeviewpantry.org/"), ("Windy City Blues Society", "https://windycityblues.org/"),
          ("Bears Ears Partnership", "https://bearsearspartnership.org/")]
cause_tiles = "".join(f'<a class="logo-tile reveal" href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in causes)
about = f"""
<section class="page-hero">
  <div class="ph-l"><h1 class="reveal">About Lyric</h1></div>
  <div class="ph-r"><p class="reveal">An independent Salesforce agency for healthcare and life sciences.</p></div>
</section>
<section class="statement">
  <h2 class="reveal">There is an art to Salesforce, and we have mastered it.</h2>
  <div class="statement-r"><p class="reveal">Lyric roadmaps and executes the Salesforce component of your growth plan. Our Salesforce-certified business management professionals sculpt the platform to engage your audiences, sell your products and services, and support your customers.</p></div>
</section>
<section class="values blue">
  <h2 class="reveal">Our values</h2>
  <div class="val-grid">
    <div class="val reveal"><span class="k">1</span><h3>In harmony with you</h3><p>We assume your business needs as our own.</p><p class="todo">Placeholder: replace with copy from lyricsolutions.com/values.</p></div>
    <div class="val reveal"><span class="k">2</span><h3>Craft over shortcuts</h3><p>Tuned, tested and trained, not just installed.</p></div>
    <div class="val reveal"><span class="k">3</span><h3>Give back</h3><p>Through LyriCares we support causes our team believes in.</p></div>
  </div>
</section>
<section class="leader">
  <div class="leader-photo">{staff("s1")}{note("quarter","n1")}</div>
  <div class="leader-info"><h3>Tony Bagdy</h3><p class="role">Lyric Solutions</p><p class="todo">Bio and title to come from Tony. Add portrait to assets/ and swap the placeholder.</p></div>
</section>
<section class="clients" id="lyricares">
  <div class="split-head"><h2 class="reveal">LyriCares</h2></div>
  <div class="split-head sub"><h3 class="reveal">Causes we support</h3></div>
  <div class="logo-grid">{cause_tiles}</div>
</section>
{cta_band()}
"""
page("about.html", "About Lyric", "Lyric Solutions is an independent Salesforce agency serving healthcare and life sciences.", about, "about.html")

# ----------------------------------------------------------------- CONTACT --
contact = f"""
<section class="page-hero">
  <div class="ph-l"><h1 class="reveal">Let’s Talk</h1></div>
  <div class="ph-r"><p class="reveal">Every great relationship starts with a conversation.</p></div>
</section>
<section class="contact">
  <div class="contact-l">
    <p>Book time directly on Tony’s calendar to talk through your possibilities.</p>
    {arrow_btn("Schedule Time to Talk", CAL, "blue", True)}
  </div>
  <div class="contact-r">
    <h4>Call</h4><a href="tel:{PHONE.replace('-','')}">{PHONE}</a>
    <h4>Follow</h4><a href="https://www.linkedin.com/company/lyricsolutions/" target="_blank" rel="noopener">LinkedIn</a><a href="https://twitter.com/Lyric_Solutions" target="_blank" rel="noopener">Twitter</a>
  </div>
</section>
"""
page("contact.html", "Let’s Talk", "Schedule time with Lyric Solutions.", contact)
print("built")
