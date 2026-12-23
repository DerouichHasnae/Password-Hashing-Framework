"""Streamlit view for the project's timing, RSS and plotting scripts."""

import csv
import io
import math
import os
import shutil
import subprocess
import sys
import tempfile
from base64 import b64encode
from pathlib import Path
from threading import Lock

import streamlit as st
from PIL import Image

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "resultats"
NAMES = {"bcrypt": "bcrypt", "scrypt": "scrypt", "argon2id": "Argon2id"}
CHARTS = {
    "hashage": ("Hashing time", "Mean execution time (ms)"),
    "verification": ("Verification time", "Mean execution time (ms)"),
    "memoire": ("Memory usage", "Mean additional peak RSS (MiB)"),
    "boxplot": ("Performance stability", "Distribution of execution times (ms)"),
}
TRIALS = 30
MEMORY_TRIALS = 10
# This imported module is shared by concurrent Streamlit sessions.
RUN_LOCK = Lock()
FILES_LOCK = Lock()


def read_csv(directory, name):
    with (directory / f"benchmark_{name}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_results(directory):
    times = read_csv(directory, "resume")
    memory = read_csv(directory, "memoire")
    timings = {(r["algorithme"], r["operation"]): float(r["moyenne_ms"]) for r in times}
    peaks = {r["algorithme"]: float(r["pic_moyen_MiB"]) for r in memory}
    if (len(times) != 2 * len(NAMES) or len(memory) != len(NAMES)
            or any(int(r["repetitions"]) != TRIALS for r in times)
            or any(int(r["repetitions"]) != MEMORY_TRIALS for r in memory)):
        raise ValueError("Incomplete trial counts")
    rows = [
        (label, timings[key, "Hashage"], timings[key, "Verification"], peaks[key])
        for key, label in NAMES.items()
    ]
    if any(not math.isfinite(x) or x < 0 for row in rows for x in row[1:]):
        raise ValueError("Invalid measurement")
    images = {}
    for key in CHARTS:
        raw = (directory / f"graphique_{key}.png").read_bytes()
        with Image.open(io.BytesIO(raw)) as image:
            image.verify()
        images[key] = b64encode(raw).decode("ascii")
    return rows, images


def execute(update):
    """Run unmodified modules with a private working directory until all succeed."""
    RESULTS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=RESULTS.parent) as temp:
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(filter(None, (str(ROOT), env.get("PYTHONPATH"))))
        env["MPLCONFIGDIR"] = str(Path(temp) / "matplotlib")
        for stage, module in enumerate(("benchmark", "benchmark_memoire", "graphiques")):
            if stage == 2:
                update(stage, 0)
            with subprocess.Popen(
                [sys.executable, "-B", "-u", "-m", f"src.{module}"],
                cwd=temp, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
            ) as process:
                try:
                    for line in process.stdout:
                        if line.startswith(("Benchmark de ", "Benchmark mémoire de ")):
                            algo = line.split()[-1].rstrip(".")
                            update(stage, list(NAMES).index(algo))
                    if process.wait():
                        raise RuntimeError(("Timing", "Memory", "Chart generation")[stage])
                finally:
                    if process.poll() is None:
                        process.kill()

        staged = Path(temp) / "resultats"
        result = load_results(staged)
        files = list(staged.glob("benchmark_*.csv")) + list(staged.glob("graphique_*.png"))
        if len(files) != 8:
            raise ValueError("Missing benchmark files")
        # Restore the previous set if publication fails partway through.
        with FILES_LOCK:
            backup = Path(temp) / "previous"
            backup.mkdir()
            replaced = []
            try:
                for file in files:
                    target = RESULTS / file.name
                    if target.exists():
                        shutil.copyfile(target, backup / file.name)
                    file.replace(target)
                    replaced.append(target)
            except OSError:
                for target in reversed(replaced):
                    original = backup / target.name
                    if original.exists():
                        original.replace(target)
                    else:
                        target.unlink(missing_ok=True)
                raise
        return result


def comparison_csv(rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Algorithm", "Hashing_ms", "Verification_ms", "Mean_peak_RSS_MiB"])
    writer.writerows(rows)
    return output.getvalue()


STYLE = """
<style>
.st-key-benchmark {width:min(96%,1440px)!important;margin:0 auto 42px;
  --blush:#fdf1f5;--rose:#875369;--border:#f8dbe5}
.st-key-benchmark, .bench, .st-key-benchmark button p {
  font:400 clamp(16px,1.4vw,20px)/1.45 Inter,"Helvetica Neue",Arial,sans-serif;color:#342f39}
.bench :is(h1,h2,h3,p) {font:inherit;margin:0;padding:0;letter-spacing:normal}
.bench h1 {font-weight:600;font-size:clamp(30px,2.9vw,44px);letter-spacing:-.025em}
.bench h2 {font-size:1.35em;font-weight:600}
.bench h3 {font-size:1.13em;font-weight:500}
.bench p {color:#706971;margin-top:6px}
.st-key-configuration,.bench .pink {background:#fdf1f5;border-radius:18px;padding:clamp(16px,2vw,28px)}
.bench .rose,.st-key-benchmark button p,.st-key-benchmark button {color:#875369}
.bench .chips,.bench .metrics {display:flex;gap:14px}
.bench .chips {flex-wrap:wrap;margin:12px 0 28px}
.bench .chips span {background:white;border-radius:12px;padding:12px 16px;color:#875369}
.bench .line {display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 0}
.bench .counts {border-top:1px solid #ead7df;padding-top:20px}
.bench b {font-weight:600}
.st-key-benchmark button {background:#fce7ee;border:1px solid transparent;min-height:54px;
  border-radius:13px;padding:12px 20px;gap:6px}
.st-key-benchmark button:hover {border-color:#dea8bc;background:#f8dce7}
.st-key-benchmark button p {font-weight:500}
.st-key-previous button {background:white}
.st-key-previous button p {color:#665f68;font-weight:400}
.st-key-export button {background:white;border-color:#efdae3}
.bench .metrics {margin:22px 0}
.bench .metrics div {flex:1;min-width:0;padding:18px 22px}
.bench .metrics b {display:block;font-size:1.45em}
.bench .metrics p {margin:0;font-size:.94em}
.bench .symbol {display:block;width:1.15em;height:1.15em;background:center/contain no-repeat;margin-bottom:6px}
.bench .charts {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-bottom:26px}
.bench article {padding:18px;border:1px solid #f8dbe5;border-radius:19px;display:flex;flex-direction:column}
.bench article p {font-size:.94em;margin-bottom:16px}
.bench article img {display:block;width:100%;height:auto;margin:auto;border-radius:10px}
.bench table {width:100%;border-collapse:collapse;margin:14px 0 24px;font-size:.91em;color:inherit}
.bench :is(th,td) {border:0;border-bottom:1px solid #f0e9ed;text-align:left;padding:14px 4px}
.bench th {font-weight:500}
.bench .observations h3 {display:flex;align-items:center;gap:6px}
.bench .observations p {color:#342f39}
.bench .ok {color:#13743d}
.bench .track {height:12px;border-radius:10px;overflow:hidden;background:#fce7ee;margin:20px 0}
.bench .track div {height:100%;background:#b17088;border-radius:10px}
.bench .line small {color:#706971}
@media(max-width:760px){
 .bench .charts {grid-template-columns:1fr}
 .bench .metrics {gap:6px}
 .bench .metrics div {padding:10px;font-size:13px}
 .bench .chips {gap:6px}
 .bench .chips span {padding:8px}
 .bench table {font-size:12px}
 .bench :is(th,td) {padding:10px 2px}
}
</style>
"""


def change_view(view):
    st.session_state.benchmark_view = view


def configuration():
    st.html("""<div class="bench"><h1>Performance Benchmark</h1>
        <p>Compare the performance of password hashing algorithms.</p></div>""")
    chips = "".join(f"<span>✓ {name}</span>" for name in NAMES.values())
    with st.container(key="configuration"):
        st.html(f"""<div class="bench">
          <h3 class="rose">Benchmark configuration</h3>
          <p>Selected algorithms</p><div class="chips">{chips}</div>
          <div class="counts">
            <div class="line">Time measurements per operation <b>{TRIALS}</b></div>
            <div class="line">Memory trials per algorithm <b>{MEMORY_TRIALS}</b></div>
          </div></div>""")
        st.button("Run Benchmark", icon=":material/play_circle:", width="stretch",
                  on_click=change_view, args=("run",))
    st.button("View Previous Results", key="previous", width="stretch",
              on_click=change_view, args=("previous",))


def progress(stage, current):
    # Each algorithm has one timing batch and one memory batch, then plotting.
    done = stage * len(NAMES) + current
    total = 2 * len(NAMES) + 1
    phase = ("Measuring hashing and verification times", "Measuring memory usage",
             "Generating graphs")[stage]
    lines = []
    for index, label in enumerate(NAMES.values()):
        if stage == 2 or index < current:
            status, marker = "Completed", '<span class="ok">✓</span>'
        elif index == current:
            status, marker = "Processing…", '<span class="rose">◉</span>'
        else:
            status, marker = "Waiting", "◷"
        lines.append(f'<div class="line"><span>{marker}  {label}</span><small>{status}</small></div>')
    return f"""<div class="bench"><h2>Running benchmark…</h2>
        <p>{phase}. Please wait while the algorithms are being evaluated.</p>
        <div class="track" role="progressbar" aria-label="Completed batches"
             aria-valuenow="{done}" aria-valuemin="0" aria-valuemax="{total}">
          <div style="width:{done / total:.2%}"></div>
        </div>{"".join(lines)}</div>"""


def observations(rows):
    fastest = min(rows, key=lambda row: row[1])[0]
    verify = min(rows, key=lambda row: row[2])[0]
    smallest = min(rows, key=lambda row: row[3])[0]
    timing = (f"{fastest} had the lowest mean hashing and verification times."
              if fastest == verify else
              f"{fastest} had the lowest mean hashing time and {verify} the lowest mean verification time.")
    return (f"{timing} {smallest} used the least additional memory on average. "
            "Execution time alone does not determine password security.")


def display_results(rows, images, completed):
    charts = "".join(
        f'<article><h3>{title}</h3><p>{subtitle}</p>'
        f'<img alt="{title}" src="data:image/png;base64,{images[key]}"></article>'
        for key, (title, subtitle) in CHARTS.items()
    )
    table = "".join(
        f"<tr><td>{label}</td><td>{h:.2f} ms</td><td>{v:.2f} ms</td><td>{m:.2f} MiB</td></tr>"
        for label, h, v, m in rows
    )
    success = '<p class="ok">✓ Benchmark completed</p>' if completed else ""
    st.html(f"""<div class="bench">
        <h1>Performance Benchmark</h1>
        <p>Compare execution time, memory usage and performance stability.</p>
        {success}
        <div class="metrics">
          <div class="pink"><span class="symbol symbol-shield" aria-hidden="true"></span><b>{len(rows)}</b><p>Algorithms</p></div>
          <div class="pink"><span class="symbol symbol-sync" aria-hidden="true"></span><b>{TRIALS}</b><p>Trials per operation</p></div>
          <div class="pink"><span class="symbol symbol-bars" aria-hidden="true"></span><b>{len(rows)*2*TRIALS}</b><p>Timing measurements</p></div>
        </div>
        <div class="charts">{charts}</div>
        <h2>Comparison results</h2>
        <table><thead><tr><th>Algorithm</th><th>Hashing</th><th>Verification</th><th>Memory</th></tr></thead>
          <tbody>{table}</tbody></table>
        <div class="pink observations"><h3 class="rose"><span class="symbol symbol-bulb" aria-hidden="true"></span>Key observations</h3>
          <p>{observations(rows)}</p></div>
        </div>""")
    with st.container(horizontal=True):
        st.download_button("Download CSV", comparison_csv(rows), "benchmark_comparison.csv",
                           "text/csv", icon=":material/download:", key="export", on_click="ignore")
        st.button("Run Again", icon=":material/sync:", on_click=change_view, args=("run",))


def show_benchmark(icons, icon_style):
    symbols = {
        "shield": icons["check"],
        "bars": icons["benchmark"],
        "sync": '<path d="M3 11a9 9 0 0 1 15-6l3 3m0-5v5h-5M21 13a9 9 0 0 1-15 6l-3-3m0 5v-5h5"/>',
        "bulb": '<path d="M9 18c0-4-4-4-4-9a7 7 0 1 1 14 0c0 5-4 5-4 9zM10 21h4"/>',
    }
    styles = "".join(icon_style(key, path) for key, path in symbols.items())
    st.html(STYLE + "<style>" + styles.replace("#security", ".bench") + "</style>")
    with st.container(key="benchmark"):
        view = st.session_state.get("benchmark_view", "configure")
        if view == "configure":
            configuration()
            return
        try:
            if view == "run":
                change_view("configure")
                status = st.empty()
                if not RUN_LOCK.acquire(blocking=False):
                    st.warning("A benchmark is already running. Please wait for it to finish.")
                    configuration()
                    return
                try:
                    result = execute(lambda stage, index: status.html(progress(stage, index)))
                    change_view("completed")
                finally:
                    RUN_LOCK.release()
                    status.empty()
            else:
                with FILES_LOCK:
                    result = load_results(RESULTS)
        except (OSError, ValueError, TypeError, KeyError, csv.Error, RuntimeError, SyntaxError) as exc:
            change_view("configure")
            if view != "run":
                st.warning("Saved results are missing or incomplete. Run a new benchmark to generate them.")
            elif isinstance(exc, RuntimeError):
                st.error(f"{exc} failed. Check the benchmark dependencies and try again.")
            else:
                st.error("Could not generate the results. Check file permissions and try again.")
            configuration()
            return
        display_results(*result, completed=view in ("run", "completed"))
