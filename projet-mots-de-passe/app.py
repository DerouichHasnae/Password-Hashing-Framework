"""Password Security landing page."""

from base64 import b64encode

import streamlit as st

st.set_page_config(page_title="Password Security", layout="wide")

TOOLS = {
    "hash-verify": ("Hash & Verify", "Generate and verify password hashes."),
    "benchmark": ("Benchmark", "Compare speed and memory usage."),
    "simulation": ("Attack Simulation", "Explore the risks of weak passwords."),
}

ICONS = {
    "check": '<path d="M12 2 21 6v6c0 5-3.5 9-9 10-5.5-1-9-5-9-10V6Z"/><path d="m9 12 2 2 4-5"/>',
    "hash-verify": """
        <path d="M3 10a9.3 9.3 0 0 1 16.6-4M2 13v3m19-6q1 3 0 6
                 M6 14v-2a6 6 0 0 1 10-4m1.7 3q.5 3-.1 6M5.7 17l-.8 3
                 M10 14v-2a2.1 2.1 0 0 1 4.2 0v4m-.3 3-.5 3m-3.5-5-.7 4"/>""",
    "benchmark": """
        <rect x="4" y="12" width="5.3" height="8" rx="1.4"/>
        <rect x="9.3" y="4" width="5.3" height="16" rx="1.4"/>
        <rect x="14.6" y="8" width="5.3" height="12" rx="1.4"/>""",
    "simulation": """
        <path d="M12 2q4 3 8 3v7q0 7-8 10-8-3-8-10V5q4 0 8-3Z"/>
        <path d="M12 8v4m0 4v.1"/>""",
    "arrow": '<path d="M4 12h15m-6-6 6 6-6 6"/>',
}


def svg_background(drawing):
    """Keep vector art in CSS because st.html strips inline SVG elements."""
    data = b64encode(drawing.encode("utf-8")).decode("ascii")
    return f"url(data:image/svg+xml;base64,{data})"


def icon(name):
    return f'<span class="symbol symbol-{name}" aria-hidden="true"></span>'


def icon_style(name, paths):
    color = "#bc6784" if name == "arrow" else "#b17088"
    drawing = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"
        fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"
        stroke-linejoin="round">{paths}</svg>"""
    return f"#security .symbol-{name} {{background-image:{svg_background(drawing)}}}"


HERO = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">
  <circle cx="200" cy="200" r="197" fill="#fdf5f8"/>
  <circle cx="200" cy="200" r="155" fill="#fbe8ef"/>
  <circle cx="200" cy="200" r="182" fill="none" stroke="#efbfd2"
          stroke-width="2.5" stroke-dasharray="7.2 15.2"/>
  <g fill="#ebc3d2">
    <circle cx="342" cy="63" r="7.5"/><circle cx="47" cy="323" r="10"/>
  </g>
  <g stroke="#b17088" fill="none">
    <path d="M32 78h30M47 63v30m282 211h30m-15-15v30"
          stroke-linecap="round" stroke-width="5"/>
    <path d="M200 62 316 107V207Q316 293 200 347 84 293 84 207V107Z"
          fill="white" stroke-width="6"/>
    <path d="M166 187v-33a34 34 0 0 1 68 0v33" stroke-width="12"/>
  </g>
  <rect x="143" y="178" width="114" height="91" rx="17" fill="#ebc3d2"/>
  <circle cx="200" cy="210" r="10" fill="#805267"/>
  <rect x="195" y="210" width="10" height="35" rx="5" fill="#805267"/>
</svg>
"""

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;450;500;600;650&display=swap');
[data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer {display:none}
.stApp, [data-testid="stMain"] {background:white}
.stMainBlockContainer {max-width:none; padding:0}
#security {
  --ink:#342f39; --muted:#7b727b; --rose:#bc6784; --blush:#fce7ee;
  color:var(--ink); font:400 17px/1.4 Inter,"Helvetica Neue",Arial,sans-serif;
  background:white; padding-bottom:24px;
}
#security * {box-sizing:border-box}
#security :is(h1,h2,h3,p) {font:inherit; color:inherit; margin:0; padding:0; letter-spacing:normal}
#security a {display:inline-flex; align-items:center; gap:7px; color:inherit; text-decoration:none}
#security a:focus-visible {outline:3px solid var(--rose); outline-offset:5px}
#security .symbol, #security .illustration {
  display:block; flex:none; background:center / contain no-repeat;
}
#security .symbol {width:1em; height:1em}
#security .symbol-arrow {font-size:16px}
#security .start .symbol-arrow {filter:brightness(.78)}
#security .wrap {width:min(96%,1440px); margin:auto}
#security .top {border-bottom:1px solid #fae6ee}
#security .row, #security nav {display:flex; align-items:center; justify-content:space-between}
#security .row {min-height:clamp(66px,8vh,86px)}
#security .brand {font-size:20px; font-weight:600; gap:14px}
#security .brand .symbol {font-size:34px; color:#b17088}
#security nav {gap:clamp(14px,1.25vw,22px); font-size:19px}
#security nav a {border-bottom:2px solid transparent; padding-top:2px}
#security nav :is(a:hover,[aria-current]) {color:var(--rose); border-color:var(--rose)}
#security .hero {display:grid; grid-template-columns:60% 40%; align-items:center;
                 padding:clamp(26px,5vh,68px) 0}
#security .illustration {width:min(100%,clamp(340px,34vw,440px)); aspect-ratio:1; justify-self:center}
#security .label {color:var(--rose); font-size:clamp(16px,1.62vw,19px); font-weight:500; letter-spacing:.02em}
#security h1 {font-weight:600; font-size:clamp(40px,4.75vw,60px); line-height:1.2;
              letter-spacing:-.025em; margin:19px 0}
#security .intro {font-size:clamp(17px,1.7vw,20px); color:var(--muted); max-width:33em}
#security .start {margin-top:20px; color:#875369; background:var(--blush); border-radius:17px;
                  padding:19px 20px; font-weight:500; font-size:20px}
#security .start:hover {background:#f7d6e3}
#security .grid {display:grid; grid-template-columns:repeat(3,1fr); gap:13px}
#security .algos {text-align:center; background:#fdf5f8; border-radius:24px; padding:19px 19px 20px}
#security .algos .grid {margin-top:18px}
#security .algo {background:white; border-radius:18px; display:flex; flex-direction:column;
                 align-items:center; gap:11px; padding:20px 12px; font-size:clamp(24px,2.65vw,32px); font-weight:600}
#security .algo .symbol {font-size:22px; color:#b96b86}
#security h2.title {text-align:center; font-size:clamp(30px,3.14vw,37px); font-weight:600;
                    margin:clamp(20px,3vh,38px) 0 3px; letter-spacing:-.02em}
#security .subtitle {text-align:center; color:#6c6b6f; font-size:20px; margin-bottom:30px}
#security .card {display:flex; flex-direction:column; align-items:flex-start; padding:20px;
                 border:1px solid #f8dbe5; border-radius:24px; gap:21px}
#security .badge {display:grid; place-items:center; background:var(--blush); color:#b17088;
                  width:68px; height:68px; font-size:32px; border-radius:19px}
#security h3 {font-size:22px; font-weight:500}
#security .card p {color:var(--muted); font-size:19px; margin-bottom:21px; max-width:16em}
#security .explore {color:var(--rose); margin-top:auto; font-weight:450; font-size:19px}
#security .explore:hover {text-decoration:underline}
@media(max-width:800px) {
  #security .wrap {width:92%}
  #security .row {flex-direction:column; padding:14px 0; gap:12px}
  #security nav {font-size:clamp(12px,3.5vw,16px); gap:3vw}
  #security .grid {gap:9px}
  #security .card {padding:15px}
  #security .card p {font-size:16px}
  #security .algo {font-size:20px}
}
@media(max-width:660px) {
  #security .hero {grid-template-columns:1fr; gap:18px}
  #security .illustration {width:52%}
  #security h1 {font-size:clamp(29px,8.7vw,46px)}
  #security .algos {padding:12px 9px}
  #security .algo {font-size:16px; padding:10px 2px}
  #security .features {grid-template-columns:1fr}
}
""" + "".join(icon_style(name, paths) for name, paths in ICONS.items()) + f"""
#security .illustration {{background-image:{svg_background(HERO)}}}
</style>
"""


def homepage():
    algorithms = "".join(
        f'<div class="algo">{icon("check")}{name}</div>'
        for name in ("bcrypt", "scrypt", "Argon2id")
    )
    cards = "".join(
        f"""<article class="card">
            <span class="badge">{icon(route)}</span>
            <h3>{title}</h3><p>{description}</p>
            <a class="explore" target="_self" href="./{route}" aria-label="Explore {title}">
                Explore {icon("arrow")}
            </a>
        </article>"""
        for route, (title, description) in TOOLS.items()
    )
    return f"""
        <section class="hero">
          <div>
            <p class="label">PASSWORD HASHING &amp; SECURITY</p>
            <h1>Understand password<br>security.</h1>
            <p class="intro">Explore, compare and test modern password hashing algorithms in one place.</p>
            <a class="start" target="_self" href="./hash-verify">Get started {icon("arrow")}</a>
          </div>
          <div class="illustration" aria-hidden="true"></div>
        </section>
        <section class="algos">
          <h2 class="label">SUPPORTED ALGORITHMS</h2>
          <div class="grid">{algorithms}</div>
        </section>
        <section>
          <h2 class="title">Explore the features</h2>
          <p class="subtitle">Three tools. One security platform.</p>
          <div class="grid features">{cards}</div>
        </section>
    """


SIMULATION_INPUT_STYLE = """
<style>
.st-key-demo [data-testid=stTextInput] {color-scheme:light}
.st-key-demo [data-testid=stTextInput] label {margin-bottom:8px}
.st-key-demo [data-testid=stTextInput] [data-baseweb=input] {
  display:flex;align-items:center;height:48px!important;box-sizing:border-box;
  padding:0!important;border:1px solid #efccda!important;border-radius:12px;
  background:#fff!important}
.st-key-demo [data-testid=stTextInput] [data-baseweb=input]:focus-within {
  border-color:#cd8da5!important;box-shadow:0 0 0 3px #fce7ee}
.st-key-demo [data-testid=stTextInput] [data-baseweb=input] div {
  display:flex;align-items:center;background:#fff!important;min-width:0;height:46px}
.st-key-demo [data-testid=stTextInput] input {
  box-sizing:border-box;height:46px!important;padding:0 14px!important;
  background:#fff!important;color:#342f39!important;caret-color:#342f39;
  -webkit-text-fill-color:#342f39;box-shadow:inset 0 0 0 48px white}
.st-key-demo [data-testid=stTextInput] button {
  display:flex!important;align-items:center;justify-content:center;
  height:44px!important;min-height:0!important;flex:0 0 44px;margin:0 2px;
  padding:0!important;background:#fff!important;color:#b17088!important;
  border:0;border-radius:10px}
.st-key-demo [data-testid=stTextInput] button svg {width:22px;height:22px;display:block}
.st-key-demo [data-testid=stTextInput] [data-testid=InputInstructions] {display:none}
</style>
"""


def render(route=""):
    labels = {"": "Home", "hash-verify": "Hash & Verify", "benchmark": "Benchmark", "simulation": "Simulation"}
    links = []
    for path, label in labels.items():
        current = 'aria-current="page"' if path == route else ""
        links.append(f'<a target="_self" href="./{path}" {current}>{label}</a>')

    content = homepage() if not route else f"<h1>{TOOLS[route][0]}</h1>"
    if route in ("hash-verify", "benchmark", "simulation"):
        content = ""

    st.html(f"""
        {STYLE}
        <div id="security">
          <div class="top">
            <div class="wrap row">
              <a class="brand" target="_self" href="./">{icon("check")}Password Security</a>
              <nav aria-label="Main navigation">{"".join(links)}</nav>
            </div>
          </div>
          <div class="wrap">{content}</div>
        </div>
    """)

    if route == "hash-verify":
        from hash_verify import show

        show(ICONS)
    elif route == "benchmark":
        from benchmark_page import show_benchmark

        show_benchmark(ICONS, icon_style)
    elif route == "simulation":
        from simulation_page import show_simulation

        st.html(SIMULATION_INPUT_STYLE)
        show_simulation(ICONS, icon_style)


# Keep a shared navigation bar across the tool pages.
pages = [st.Page(render, title="Home", default=True)]
for route, (title, _) in TOOLS.items():
    pages.append(st.Page(lambda path=route: render(path), title=title, url_path=route))

st.navigation(pages, position="hidden").run()
