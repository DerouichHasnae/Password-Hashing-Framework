"""Interactive Hash & Verify page. Passwords travel only in submit events."""

import re
from time import perf_counter_ns

import streamlit as st
from argon2 import extract_parameters
from argon2.exceptions import Argon2Error

from src.securite import hasher, verifier

ALGORITHMS = {"bcrypt": "bcrypt", "scrypt": "scrypt", "argon2id": "Argon2id"}


def check_hash(algorithm, value):
    if not value:
        return "Enter a stored hash."
    if len(value) > 1024:
        return "Invalid stored hash."

    # Accept both the tagged and legacy salt:hash scrypt formats.
    if re.fullmatch(r"\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}", value):
        detected = "bcrypt"
    elif re.fullmatch(r"(?:scrypt:\d+:\d+:\d+:)?[a-fA-F0-9]{32}:[a-fA-F0-9]{64}", value):
        detected = "scrypt"
    elif value.startswith("$argon2id$"):
        detected = "argon2id"
    else:
        return "Invalid or unsupported hash."

    if detected != algorithm:
        return f"This is a {ALGORITHMS[detected]} hash. Select {ALGORITHMS[detected]} to verify it."

    # Pasted hashes carry their own work factors. Bound cost before calling
    # the libraries. The scrypt backend already enforces its supported profiles.
    if detected == "bcrypt" and not 4 <= int(value[4:6]) <= 14:
        return "Unsupported bcrypt cost for this demo."
    if detected == "argon2id":
        try:
            params = extract_parameters(value)
        except (ValueError, Argon2Error, OverflowError):
            return "Invalid Argon2id hash."
        if not (1 <= params.parallelism <= 8 and 1 <= params.time_cost <= 10
                and 8 * params.parallelism <= params.memory_cost <= 131072):
            return "Unsupported Argon2id settings for this demo."
    return None


def process_request(request):
    algo = request.get("algorithm")
    action = request.get("action")
    password = request.get("password")
    if algo not in ALGORITHMS or action not in ("generate", "verify"):
        return {"error": "Select an algorithm and try again."}
    if not isinstance(password, str) or not password:
        return {"error": "Enter a password."}
    try:
        if algo == "bcrypt" and len(password.encode("utf-8")) > 72:
            return {"error": "bcrypt passwords cannot exceed 72 UTF-8 bytes."}
        if action == "generate":
            start = perf_counter_ns()
            generated = hasher(algo, password)
            elapsed = (perf_counter_ns() - start) / 1_000_000
            return {"hash": generated, "ms": f"{elapsed:.2f}"}

        stored = request.get("stored", "").strip()
        error = check_hash(algo, stored)
        if error:
            return {"error": error}
        if not verifier(algo, password, stored):
            return {"error": "Password does not match or the hash is invalid."}
        return {"match": True}
    except (ValueError, TypeError, OverflowError, Argon2Error, MemoryError):
        return {"error": "Unable to process this input. Check it and try again."}


def artwork(paths):
    return f'''<svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
        stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"
        aria-hidden="true">{paths}</svg>'''


def password_field(key, label):
    eye = artwork('<path d="M2 12Q12-4 22 12Q12 28 2 12Z"/><circle cx="12" cy="12" r="3"/><path class="slash" d="M3 3l18 18"/>')
    return f"""
      <label for="{key}">{label}</label>
      <div class="secret">
        <input type="password" id="{key}" autocomplete="off" spellcheck="false">
        <button class="eye" type="button" aria-label="Show password">{eye}</button>
      </div>"""


def markup(icons):
    options = "".join(
        f'<button type="button" data-algo="{key}" aria-pressed="{str(key == "argon2id").lower()}">{label}</button>'
        for key, label in ALGORITHMS.items()
    )
    copy = artwork('<rect x="3" y="8" width="13" height="13" rx="3"/><path d="M8 8V6a3 3 0 0 1 3-3h7a3 3 0 0 1 3 3v7a3 3 0 0 1-3 3h-2"/>')
    info = artwork('<circle cx="12" cy="12" r="10"/><path d="M12 11v6m0-10v.1"/>')
    good = artwork('<circle cx="12" cy="12" r="10"/><path d="m7.5 12 3 3 6-7"/>')
    return f"""
    <main>
      <h1>Hash &amp; Verify</h1>
      <p class="lead">Generate secure password hashes and verify their authenticity.</p>
      <section class="selector" aria-label="Select an algorithm">
        Select an algorithm<div class="choices">{options}</div>
      </section>
      <div class="panels">
        <form id="generate" autocomplete="off">
          <div class="badge">{artwork(icons["hash-verify"])}</div>
          <h2>Generate Hash</h2>
          <p>Transform a password into a secure hash.</p>
          {password_field("demo", "Demo password")}
          <button class="action" type="submit">Generate Hash</button>
          <div class="error" role="alert"></div>
          <div class="output">
            <div class="line">Generated hash
              <button type="button" id="copy" aria-label="Copy generated hash" disabled>{copy}</button>
            </div>
            <input readonly aria-label="Generated hash" id="result">
            <div class="line timing">Execution time <output id="time"></output></div>
          </div>
        </form>
        <form id="verify" autocomplete="off">
          <div class="badge">{artwork(icons["check"])}</div>
          <h2>Verify Password</h2>
          <p>Check whether a password matches a hash.</p>
          {password_field("candidate", "Password to verify")}
          <label for="stored">Stored hash</label>
          <input id="stored" autocomplete="off" spellcheck="false" autocapitalize="none">
          <button id="reuse" type="button" disabled>Use generated hash</button>
          <button class="action" type="submit">Verify Password</button>
          <div class="error" role="alert"></div>
          <div class="success" role="status" hidden>{good} Password matches</div>
        </form>
      </div>
      <p class="note">{info} Passwords are hashed, not encrypted. Hashing is a one-way process.</p>
    </main>"""


CSS = """
* {box-sizing:border-box}
main {--pink:#fce7ee; --rose:#bc6784; --dark:#875369; --edge:#f8dbe5;
  color:#342f39; font:400 clamp(16px,1.65vw,20px)/1.4 Inter,"Helvetica Neue",Arial,sans-serif;
  width:min(96%,1440px); margin:0 auto 28px; color-scheme:light}
h1,h2,p {margin:0}
h1,h2 {font-weight:600; line-height:1.2; letter-spacing:-.025em}
h1 {font-size:clamp(40px,4.75vw,60px)}
h2 {font-size:clamp(28px,3.15vw,38px)}
p,.timing {color:#6c6b6f; font-weight:400}
.lead {margin:6px 0 26px; color:#7b727b}
button,input {font:inherit; color:inherit; background:white; border:1px solid #ececee;
  border-radius:12px; min-width:0; padding:0 14px}
button {cursor:pointer; color:var(--dark); font-weight:500}
button:hover:enabled {filter:brightness(.97); color:#734057}
button:disabled {cursor:default; opacity:.65}
button:focus-visible,input:focus {outline:2px solid var(--rose); outline-offset:2px}
.selector {background:#fdf1f5; padding:20px; border-radius:19px; color:var(--dark); font-weight:500}
.choices,.panels {display:grid; gap:14px; grid-template-columns:repeat(3,minmax(0,1fr)); margin-top:13px}
.choices button,.action {height:clamp(52px,5.4vw,64px); font-size:1.08em}
button[aria-pressed=true] {background:#ebc3d2; border-color:#dfb5c5}
.panels {grid-template-columns:repeat(2,minmax(0,1fr)); gap:19px; margin-top:25px}
form {border:1px solid var(--edge); border-radius:25px; padding:19px;
  display:flex; flex-direction:column; gap:19px; font-weight:500; min-width:0}
svg {width:1.2em; height:1.2em; flex:none}
.badge {display:grid; place-items:center; background:var(--pink); color:#b17088;
  width:68px; height:68px; font-size:27px; border-radius:19px}
input {width:100%; height:53px; font-weight:400; font-size:.95em}
.secret {position:relative}
.secret input {height:clamp(52px,5.4vw,64px); padding-right:54px}
.eye,#copy,#reuse {background:transparent; color:var(--rose); border:0; padding:0;
  display:inline-flex; align-items:center; justify-content:center; border-radius:4px}
.eye {position:absolute; right:0; top:0; width:54px; height:100%}
input[type=text]+button .slash {display:none}
.action {background:var(--pink); border:0; height:clamp(56px,6.4vw,75px)}
.output {margin-top:12px; padding-top:29px; border-top:1px solid var(--edge); display:grid; gap:19px}
.line {display:flex; align-items:center; justify-content:space-between; gap:10px}
#copy {min-height:36px; font-size:.95em}
#result {background:#fdf5f8; border:0; color:var(--dark); text-overflow:ellipsis}
#time {color:var(--dark); font-weight:500}
#reuse {align-self:flex-start; font-size:.95em; font-weight:400}
#reuse:enabled:hover {text-decoration:underline}
.success,.note {display:flex; align-items:center; gap:14px; font-weight:400}
.success {color:#006f26; font-size:1.1em}
.error {color:#b4233a; font-weight:400}
[hidden],.error:empty {display:none}
.note {margin-top:30px}
.note svg {color:var(--rose); width:1.1em}
@media(max-width:760px) {
 main {width:92%} .panels {grid-template-columns:1fr}
 .choices {gap:6px} .choices button {padding:0; font-size:1em}
 .selector,form {padding:14px} form {gap:14px}
}
"""

JS = """
export default function({parentElement, data, setTriggerValue}) {
  const $ = selector => parentElement.querySelector(selector);
  const all = selector => parentElement.querySelectorAll(selector);
  const main = $('main');
  const output = $('#result');
  const stored = $('#stored');
  const copy = $('#copy');
  const reuse = $('#reuse');
  const selected = () => $('[aria-pressed=true]').dataset.algo;
  const clearVerification = () => {
    $('.success').hidden = true;
    $('#verify .error').textContent = '';
  };
  function setHash(value, time) {
    output.value = value;
    $('#time').textContent = value ? time + ' ms' : '';
    reuse.disabled = copy.disabled = !value;
    copy.innerHTML = main.copyIcon;
  }
  function select(algo) {
    all('[data-algo]').forEach(b => b.setAttribute('aria-pressed', b.dataset.algo === algo));
    stored.placeholder = {argon2id:'$argon2id$…', bcrypt:'$2b$…', scrypt:'scrypt:…'}[algo];
  }
  if (!main.copyIcon) {
    main.copyIcon = copy.innerHTML;
    select(selected());
  }
  all('[data-algo]').forEach(b => b.onclick = () => {
    if (selected() === b.dataset.algo) return;
    if (stored.value === output.value) stored.value = '';
    select(b.dataset.algo);
    setHash('', '');
    $('#generate .error').textContent = '';
    clearVerification();
  });
  all('.eye').forEach(b => b.onclick = () => {
    const field = b.previousElementSibling;
    field.type = field.type === 'password' ? 'text' : 'password';
    b.setAttribute('aria-label', field.type === 'text' ? 'Hide password' : 'Show password');
  });
  $('#verify').oninput = clearVerification;
  $('#demo').oninput = () => $('#generate .error').textContent = '';
  reuse.onclick = () => {
    stored.value = output.value;
    clearVerification();
    $('#candidate').focus();
  };
  copy.onclick = async () => {
    let copied = false;
    try {
      await navigator.clipboard.writeText(output.value);
      copied = true;
    } catch {
      output.select();
      try { copied = document.execCommand('copy'); } catch {}
    }
    copy.textContent = copied ? 'Copied' : 'Select and copy manually';
    setTimeout(() => copy.innerHTML = main.copyIcon, 1800);
  };
  all('form').forEach(form => form.onsubmit = event => {
    event.preventDefault();
    const field = form.querySelector('.secret input');
    const action = form.id;
    if (action === 'verify') clearVerification();
    const error = form.querySelector('.error');
    error.textContent = '';
    if (!field.value) {
      error.textContent = 'Enter a password.';
      field.focus();
      return;
    }
    if (action === 'verify' && !stored.value.trim()) {
      error.textContent = 'Enter a stored hash.';
      stored.focus();
      return;
    }
    const request = {action, algorithm:selected(), password:field.value};
    if (action === 'verify') request.stored = stored.value;
    field.value = '';
    field.type = 'password';
    field.nextElementSibling.setAttribute('aria-label','Show password');
    all('button,input').forEach(el => el.disabled = true);
    setTriggerValue('submit', request);
  });

  if (data && main.lastResponse !== data.id) {
    main.lastResponse = data.id;
    all('button,input').forEach(el => el.disabled = false);
    select(data.algorithm);
    if (data.action === 'generate') {
      if (stored.value === output.value) stored.value = '';
      clearVerification();
      setHash(data.hash || '', data.ms);
    } else {
      $('.success').hidden = !data.match;
    }
    copy.disabled = reuse.disabled = !output.value;
    $('#' + data.action + ' .error').textContent = data.error || '';
  }
}
"""


def show(icons):
    component = st.components.v2.component(
        "hash_verify", html=markup(icons), css=CSS, js=JS
    )
    event = component(
        key="hash_verify_panel",
        data=st.session_state.pop("hash_response", None),
        on_submit_change=lambda: None,
    ).submit
    if event and isinstance(event, dict):
        # Only send the result back to the browser. Never retain the submit payload.
        if event.get("action") not in ("generate", "verify") or event.get("algorithm") not in ALGORITHMS:
            return
        st.session_state.hash_response = {
            "id": str(perf_counter_ns()),
            "action": event["action"],
            "algorithm": event["algorithm"],
            **process_request(event),
        }
        st.rerun()
