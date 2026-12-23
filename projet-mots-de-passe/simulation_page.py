"""Local password-list screening and a single verification per algorithm."""

from pathlib import Path
from threading import Lock
from time import perf_counter_ns

import streamlit as st
from argon2.exceptions import Argon2Error

from src.attaque import charger_dictionnaire
from src.securite import hasher, verifier

DICTIONARY = Path(__file__).resolve().parent / "data" / "dictionnaire.txt"
ALGORITHMS = {"bcrypt": "bcrypt", "scrypt": "scrypt", "argon2id": "Argon2id"}
RUNNING = Lock()


def evaluate(password, progress):
    entries = set(charger_dictionnaire(DICTIONARY))
    if not entries:
        raise ValueError("Empty dictionary")
    found = password in entries
    durations = {}
    for index, (key, name) in enumerate(ALGORITHMS.items()):
        progress(index)
        encoded = hasher(key, password)
        start = perf_counter_ns()
        valid = verifier(key, password, encoded)
        elapsed = (perf_counter_ns() - start) / 1_000_000_000
        if not valid:
            raise RuntimeError("Unexpected verification failure")
        durations[name] = elapsed
    progress(len(durations))
    return found, len(entries), durations


CSS = """
<style>
.st-key-simulation {width:min(96%,1440px)!important;margin:0 auto 32px}
.sim,.st-key-simulation :is(label,button) p,.st-key-simulation input {
  font:400 clamp(16px,1.4vw,20px)/1.45 Inter,"Helvetica Neue",Arial,sans-serif;color:#342f39}
.sim :is(h1,h2,h3,p) {font:inherit;padding:0;margin:0;letter-spacing:normal}
.sim h1 {font-size:clamp(31px,3.1vw,46px);font-weight:600;letter-spacing:-.025em}
.sim h2 {font-size:1.35em;font-weight:600}
.sim h3 {font-size:1.15em;font-weight:500}
.sim p,.sim small,.st-key-simulation label p {color:#716c72}
.sim .lead {margin:14px 0 10px}
/* Apply the card surfaces to the stretched columns themselves. */
.st-key-simulation [data-testid=stHorizontalBlock]:has(.st-key-demo) {
  align-items:stretch}
.st-key-simulation [data-testid=stColumn]:has(.st-key-demo,.st-key-explanation),
.sim .box,.sim .pink {
  box-sizing:border-box;padding:clamp(17px,1.7vw,27px);
  border:1px solid #eadfe4;border-radius:21px;background:white}
.st-key-simulation [data-testid=stColumn]:has(.st-key-explanation),.sim .pink {
  background:#fdf5f8;border-color:transparent}
.st-key-demo {--control-height:clamp(56px,5vw,72px)}
.st-key-demo [data-testid=stForm] {border:none;padding:0}
.st-key-simulation :is(.stButton,.stFormSubmitButton) button {
  background:#fce7ee;border:1px solid transparent;border-radius:14px;
  min-height:48px;padding:10px 18px;color:#875369}
.st-key-demo .stFormSubmitButton button {min-height:var(--control-height)}
.st-key-simulation button p {color:#875369;font-weight:500}
.st-key-simulation :is(.stButton,.stFormSubmitButton) button:hover {background:#f9dce7;border-color:#efbfd2}
.sim .symbol {display:inline-block;width:1.24em;height:1.24em;flex:none;background:center/contain no-repeat}
.sim .chips,.sim .row,.sim .metrics,.sim .bar {display:flex;align-items:center;gap:13px}
.sim .chips {flex-wrap:wrap;margin:13px 0 2px;gap:10px}
.sim .chips span {color:#875369;background:#fce7ee;border-radius:10px;padding:10px 12px;font-size:.92em}
.sim .step {margin-top:20px}
.sim .tile {display:grid;place-items:center;background:white;border-radius:12px;width:2.7em;height:2.7em;flex:none}
.sim .status {margin-top:14px;padding:18px}
.sim .status small {margin-left:auto}
.sim .done {color:#197443}
.sim .spin {animation:turn 1.4s linear infinite}
@keyframes turn {to {transform:rotate(360deg)}}
.sim .metrics {align-items:stretch;margin:18px 0 23px}
.sim .metrics div {flex:1;background:#fdf1f5;border-radius:16px;padding:18px}
.sim .metrics b {display:block;color:#875369;margin-top:8px;font-size:1.35em;font-weight:600}
.sim table {width:100%;border-collapse:collapse;color:inherit;margin:12px 0 24px;font-size:.93em}
.sim :is(td,th) {text-align:left;padding:14px 3px;border:0;border-bottom:1px solid #efe9ec}
.sim th {font-weight:500}
.sim .found {color:#ab510c}
.sim .bar {margin-top:14px;font-size:.94em}
.sim .bar span {width:6em}
.sim .bar div {flex:1}
.sim .bar i {display:block;border-radius:8px;height:1.65em}
.sim .pink {margin-top:18px}
.sim .pink h3 {color:#875369;margin-bottom:6px}
@media(max-width:760px){
 .sim .metrics {gap:6px}
 .sim .metrics div {font-size:13px;padding:10px}
 .sim table,.sim .bar {font-size:13px}
 .sim .bar {gap:6px}
}
</style>
"""


def symbol(key):
    return f'<span aria-hidden="true" class="symbol symbol-{key}"></span>'


def configuration():
    st.html("""<div class="sim"><h1>Attack Simulation</h1>
        <p class="lead">Understand the risks of weak passwords. This demo checks the local dictionary directly.</p></div>""")
    left, right = st.columns(2, gap="small")
    with left, st.container(key="demo", height="stretch"):
        st.html(f'<div class="sim">{symbol("simulation")}<h2>Simulation settings</h2></div>')
        with st.form("demo_form", clear_on_submit=True, border=False):
            password = st.text_input("Demo password", type="password", autocomplete="off", key="simulation_password")
            chips = "".join(f"<span>✓ {name}</span>" for name in ALGORITHMS.values())
            st.html(f'<div class="sim"><p>Algorithms to compare</p><div class="chips">{chips}</div></div>')
            submitted = st.form_submit_button("Start Simulation", icon=":material/play_circle:", width="stretch")
    with right, st.container(key="explanation", height="stretch"):
        steps = [
            ("list", "Read the local password dictionary."),
            ("search", "Check if the demo password appears in the list."),
            ("lock", "Hash the demo password with each algorithm."),
            ("benchmark", "Time one verification per algorithm."),
        ]
        items = "".join(
            f'<div class="row step"><div class="tile">{symbol(key)}</div>{i}. {text}</div>'
            for i, (key, text) in enumerate(steps, 1)
        )
        st.html(f"""<div class="sim"><h2>How does it work?</h2>
            {items}</div>""")
    st.html(f'<div class="sim"><p class="row">{symbol("info")} Educational simulation. Use fictitious passwords only.</p></div>')
    return password if submitted else None


def progress_html(current):
    rows = []
    for index, name in enumerate(ALGORITHMS.values()):
        if index < current:
            mark, status = '<span class="done">✓</span>', "Completed"
        elif index == current:
            mark, status = '<span class="spin">◌</span>', "Processing…"
        else:
            mark, status = "◷", "Waiting"
        rows.append(f'<div class="box row status">{mark} {name}<small>{status}</small></div>')
    return f"""<div class="sim"><h2>Simulation in progress…</h2>
        <p>Hashing and verifying the demo password.</p>{"".join(rows)}</div>"""


def results(found, count, durations):
    title, retry = st.columns([4, 1], vertical_alignment="center")
    title.html('<div class="sim"><h2>Simulation results</h2></div>')
    if retry.button("Try Again", icon=":material/sync:", width="stretch"):
        del st.session_state.simulation_result
        st.rerun()
    heading = "Weak password detected" if found else "No dictionary match"
    message = ("The demo password was found in the local dictionary." if found else
               "The demo password was not found in this list. This does not establish that it is secure.")
    observation = ("A common password can be easy to guess even when it is securely hashed." if found else
                   "This dictionary covers only a small sample of possible passwords.")
    rows, bars = [], []
    maximum = max(durations.values())
    colors = ("#f5d5e2", "#ebc3d2", "#b17088")
    for (name, seconds), color in zip(durations.items(), colors):
        rows.append(f'<tr><td>{name}</td><td class="done">Verified</td><td>1</td><td>{seconds:.4f} s</td></tr>')
        width = seconds / maximum if maximum else 0
        bars.append(f"""<div class="bar"><span>{name}</span>
            <div><i style="width:{width:.3%};background:{color}"></i></div>{seconds:.4f} s</div>""")
    st.html(f"""<div class="sim">
        <div class="box row">{symbol("simulation")}<div><h3>{heading}</h3><p>{message}</p></div></div>
        <div class="metrics">
          <div><p>Password found</p><b>{"Yes" if found else "No"}</b></div>
          <div><p>Dictionary entries</p><b>{count}</b></div>
          <div><p>Algorithms tested</p><b>{len(durations)}</b></div>
        </div>
        <h3>Algorithm comparison</h3>
        <table><thead><tr><th>Algorithm</th><th>Status</th><th>Verifications</th><th>Duration</th></tr></thead>
        <tbody>{"".join(rows)}</tbody></table>
        <div class="box"><h3>Verification duration (seconds)</h3>{"".join(bars)}</div>
        <div class="pink"><h3 class="row">{symbol("bulb")} Key observation</h3>
        {observation} Use a long, unique password for every account.</div>
        </div>""")


def show_simulation(icons, icon_style):
    symbols = {
        "simulation": icons["simulation"], "benchmark": icons["benchmark"],
        "list": '<path d="M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13"/>',
        "search": '<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
        "lock": '<rect x="4" y="10" width="16" height="12" rx="2"/><path d="M7 10V7a5 5 0 0 1 10 0v3m-5 5v3"/>',
        "info": '<circle cx="12" cy="12" r="10"/><path d="M12 11v6m0-10v.1"/>',
        "bulb": '<path d="M9 18c0-4-4-4-4-9a7 7 0 1 1 14 0c0 5-4 5-4 9zM10 21h4"/>',
    }
    styles = "".join(icon_style(key, path) for key, path in symbols.items())
    st.html(CSS + "<style>" + styles.replace("#security", ".sim") + "</style>")
    with st.container(key="simulation"):
        if "simulation_result" in st.session_state:
            results(*st.session_state.simulation_result)
            return
        slot = st.empty()
        with slot.container():
            password = configuration()
        if password is None:
            return
        if not password or len(password.encode("utf-8")) > 72:
            st.error("Enter a fictitious password between 1 and 72 UTF-8 bytes for bcrypt compatibility.")
            return
        if not RUNNING.acquire(blocking=False):
            st.warning("A simulation is already running. Please wait for it to finish.")
            return
        try:
            st.session_state.simulation_result = evaluate(password, lambda i: slot.html(progress_html(i)))
        except (OSError, UnicodeError, ValueError, RuntimeError, Argon2Error, MemoryError):
            slot.error("Unable to complete the simulation. Check the local dictionary and try again.")
            if st.button("Try Again"):
                st.rerun()
            return
        finally:
            RUNNING.release()
        st.rerun()
