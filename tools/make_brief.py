"""One-page A4 brief with real names, for the author's machine only. Numbers come from results/.

Needs private/apps.json and private/compare.csv. Writes private/brief.html, then prints it with a local
Chrome or Edge: python tools/make_brief.py <browser.exe> <output.pdf>
"""
import csv
import html
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = """@page{size:A4;margin:10mm 12mm}*{box-sizing:border-box}body{font:11pt/1.33 Arial,Helvetica,sans-serif;color:#000;margin:0}
h1{font-size:16pt;margin:0 0 1.5mm}h2{font-size:12pt;margin:3.4mm 0 1.2mm;border-bottom:.8pt solid #000}p{margin:0 0 1mm}
table{border-collapse:collapse;width:100%;font-size:10.3pt}td,th{padding:.5mm 1mm;text-align:left;vertical-align:top;border-bottom:.4pt solid #999}
th{border-bottom:.8pt solid #000}td.n,th.n{text-align:right}ol{margin:0;padding-left:5mm}li{margin:0 0 1mm}svg text{font:14px Arial}"""
SHOWN = ("app_fault", "connection", "account_login", "control_schedule", "support_returns", "pairing", "robot_breakdown")


def load(name):
    return json.loads((ROOT / "results" / f"{name}.json").read_text(encoding="utf-8"))


def chart(table):
    rows, h, x0, w = [t for t in table if t["issue"] in SHOWN], 20, 300, 6.6
    out = [f'<svg viewBox="0 0 700 {h * len(rows) + 2}" width="100%" role="img" aria-label="Share of low-star reviews by problem">']
    for k, t in enumerate(rows):
        y = k * h + 9
        out.append(f'<text x="{x0 - 8}" y="{y + 4}" text-anchor="end">{html.escape(t["title"])}</text>'
                   f'<rect x="{x0}" y="{y - 5}" width="{t["share"] * w:.1f}" height="10" fill="#8c8c8c"/>'
                   f'<path d="M{x0 + t["low"] * w:.1f} {y}H{x0 + t["high"] * w:.1f}" stroke="#000" stroke-width="1.3"/>'
                   f'<circle cx="{x0 + t["equal_brand_share"] * w:.1f}" cy="{y}" r="3.6" fill="#fff" stroke="#000" stroke-width="1.4"/>'
                   f'<text x="{x0 + max(t["high"], t["equal_brand_share"]) * w + 8:.1f}" y="{y + 4}">{t["share"]}%</text>')
    return "".join(out) + "</svg>"


def comparison():
    cells = defaultdict(dict)
    with open(ROOT / "private" / "compare.csv", encoding="utf-8-sig") as f:
        for c in csv.DictReader(f):
            cells[c["model"]][c["field"]] = c["value"].replace("not stated", "n/s")
    head = "<tr><th>Model</th><th class=n>Price</th><th class=n>Run time</th><th class=n>Filter</th><th class=n>Weight</th><th>Start on robot</th><th>Wireless link</th><th>Schedule</th></tr>"

    def unit(v, u):
        return v if v == "n/s" else f"{v} {u}"
    body = ""
    for m, c in cells.items():
        link = c["wireless"].replace(" and ", "/").replace(", Bluetooth", " + BT")
        body += (f"<tr><td>{html.escape(m)}</td><td class=n>${float(c['price_usd']):,.0f}</td><td class=n>{unit(c['run_time_floor_h'], 'h')}</td>"
                 f"<td class=n>{unit(c['finest_filter_um'], '&micro;m')}</td><td class=n>{unit(c['weight_lb'], 'lb')}</td>"
                 f"<td>{c['start_without_app'].split(',')[0]}</td><td>{link}</td><td>{c['schedule']}</td></tr>")
    return f"<table>{head}{body}</table>"


def page():
    cov, rank, chk, ev, cmp_, rec = map(load, ("coverage", "ranking", "label_check", "evidence", "compare", "recalls"))
    apps = json.loads((ROOT / "private" / "apps.json").read_text(encoding="utf-8"))
    notes = ROOT / "private" / "notes.json"  # optional remarks that name a model
    note = json.loads(notes.read_text(encoding="utf-8")).get("controls_without_app", "") if notes.exists() else ""
    o1, o2, o3 = ev["controls_without_app"], ev["setup_that_explains"], ev["status_you_can_trust"]
    by, first = {t["issue"]: t for t in rank["table"]}, apps["A"]["brand"].split()[0]
    n_a = cov["low_star_english_by_brand"]["A"]
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Robotic pool cleaners: what app reviews say</title><style>{CSS}</style>
<h1>Pool robot owners in app reviews: failures, lost links, log-ins</h1>
<p>{cov['valid_reviews']:,} public App Store reviews of six brands' apps ({', '.join(a['app'] for a in apps.values())}) in the US, Canada, UK and Australia,
{cov['years'][0]} to {cov['years'][1]}. <b>App reviews are not machine ratings:</b> they show what reviewers complain about, not how often robots fail.</p>
<h2>What the {rank['n']} one- and two-star reviews are about</h2>{chart(rank['table'])}
<p>Bar: share of reviews (one review can name several problems). Line: 95% range. Circle: share if the four brands with 30 or more
low-star reviews count equally. {first} supplies {n_a} of the {rank['n']} reviews; with equal weights, connection ({by['connection']['equal_brand_share']}%) and app failure ({by['app_fault']['equal_brand_share']}%) are too close to rank.
Corrected for errors found in the label check, app failure is about {chk['corrected_share']['app_fault']:.0f}%, connection {chk['corrected_share']['connection']:.0f}% and log-in {chk['corrected_share']['account_login']:.0f}%: three problems of similar size, no clear first.</p>
<h2>{cmp_['models']} current models, from the brands' own pages on 24 December 2026</h2>{comparison()}
<p>n/s: not stated on the page, which does not mean missing. BT: Bluetooth. Prices are holiday offers. Filter: finest one included. Run time: longest stated, floor only on some pages, a whole cycle on others.</p>
<h2>Three opportunities, each with a test</h2><ol>
<li><b>Set-up that names the cause</b> (Wi-Fi band, signal, distance) and falls back to Bluetooth. {o2['share']}% name connection or pairing.
<b>Test:</b> 12 people, five broken home networks, old and new flow. Pass: 80% connect first time, 30 points better than the old flow.</li>
<li><b>Status people can trust:</b> battery, time left, finished and stuck alerts, saved weekly plan. {o3['share']}% name control, schedule or status; {cmp_['say_done_alert']} of {cmp_['models']} pages mention a finish alert.
<b>Test:</b> 10 owners, two weeks, app against a poolside camera. Pass: 95% of alerts right within 2 minutes.</li>
<li><b>Core controls that work without the app.</b> {o1['share']}% of low-star reviews name an app failure or log-in trouble; {cmp_['say_start_on_robot']} of {cmp_['models']} pages describe starting on the robot{note}.
<b>Test:</b> 12 owners, logged out and router off, start a floor clean. Pass: 10 finish in 60 seconds.</li></ol>
<p><b>Safety limit.</b> Across the category, US records show {rec['recalls']} recalls since {rec['years'][0]} (about {rec['us_units']:,} units, {rec['reports']} reports), all for overheating batteries, cords or adapters. Any charging change needs its own safety test first.</p>
<h2>How far to trust this</h2>
<p>Keyword rules sorted the reviews. An AI assistant, which also wrote the rules, reviewed 100 unseen ones: precision {chk['rules']['precision']:.2f}, recall {chk['rules']['recall']:.2f}.
The tests are proposals; none has been run. Every table cell has its web address in the attached sheet. Wenjie Luo, December 2026.</p></html>"""


def main():
    browser, pdf = sys.argv[1:3]
    src = ROOT / "private" / "brief.html"
    src.write_text(page(), encoding="utf-8", newline="\n")
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()],
                   check=True, timeout=60, capture_output=True)


if __name__ == "__main__":
    main()
