"""Insert the summary, findings and per-run notes into the review page.
Usage: python -I -X utf8 build_page.py <index.html> <joined.json>
Idempotent: everything inserted sits between analysis markers and is replaced on re-run."""
import sys, json, re, html, datetime as dt

page_path, data_path = sys.argv[1], sys.argv[2]
data = json.load(open(data_path, encoding="utf-8"))
E = html.escape

CSS = """
.prose{max-width:1120px;margin:0 auto}
.prose h2{font-size:21px;font-weight:600;margin:44px 0 6px;letter-spacing:-.01em}
.prose p{margin:6px 0 12px}.prose ul{margin:6px 0 14px;padding-left:20px}.prose li{margin:4px 0}
.lede{font-size:18px;color:#384451;margin:0 0 18px}
.small{font-size:13px;color:#5b6772}
table.t{border-collapse:collapse;width:100%;font-size:15px;margin:10px 0 6px}
table.t th{font-weight:600;text-align:left;font-size:13px;color:#5b6772;border-bottom:1px solid #9aa4ad;padding:6px 10px 6px 0;vertical-align:bottom}
table.t td{border-bottom:1px solid #d9dcde;padding:8px 10px 8px 0;vertical-align:top}
table.t td.n,table.t th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
table.t td.z{color:#a3abb2}
.scroll{overflow-x:auto}
.cubes{white-space:nowrap}.cubes b{display:inline-block;width:22px;height:22px;line-height:22px;text-align:center;font-size:13px;font-weight:600;border:1px solid #8b96a0;border-radius:3px;margin-right:3px;background:#fff}
.cubes b.off{background:#18212b;color:#fff;border-color:#18212b}
.msg{background:#fff;border-left:3px solid #9aa4ad;padding:8px 12px;margin:6px 0;font:14px/1.45 Consolas,"Courier New",monospace;overflow-wrap:anywhere}
.msg i{display:block;font:600 12px/1.3 Arial,Helvetica,sans-serif;color:#5b6772;margin-bottom:3px}
.note{border-left:3px solid #18212b;padding:4px 12px;margin:6px 0;font-size:14px;color:#384451}
.two{display:grid;grid-template-columns:1.25fr 1fr;gap:28px;align-items:start}
.viz{background:#fcfcfb;border:1px solid #d9dcde;padding:14px 16px 8px;margin:12px 0 8px}
.viz svg{display:block;width:100%;height:auto;background:none}
.viz text{font-family:Arial,Helvetica,sans-serif}
.key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:#384451;margin:0 0 10px;align-items:center}
.key span{display:inline-flex;align-items:center;gap:6px}
.key i{display:inline-block;width:16px;height:12px;border-radius:2px}
.key svg{width:14px;height:14px;display:inline-block}
details{margin:8px 0 0}summary{cursor:pointer;font-size:13px;color:#384451}
.runnote{max-width:1120px;margin:0 auto 30px}
.runnote .res{font-size:17px;margin:0 0 8px}
.runnote ul{margin:0 0 10px;padding-left:20px}.runnote li{margin:3px 0}
.runnote time{font-variant-numeric:tabular-nums;color:#5b6772;margin-right:6px}
body{font-size:15px}
.msg{font-size:13px}table.t{font-size:14px}table.t td{padding:6px 10px 6px 0}
.runnote{max-width:none;margin:0}.runnote .res{font-size:16px}
.runnote details summary{margin-bottom:4px}
section[id^="run-"]{max-width:1400px;margin-left:auto;margin-right:auto;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.7fr);column-gap:28px;align-items:start}
section[id^="run-"]>h1{grid-column:1/-1;grid-row:1}
section[id^="run-"]>.configurations{grid-column:1/-1;grid-row:2}
section[id^="run-"]>.runnote{grid-column:1;grid-row:3}
section[id^="run-"]>.orientation{grid-column:2;grid-row:3;max-width:none;margin:0}
.main-findings{margin:18px 0 0;padding:12px 16px;background:#fff;border:1px solid #d9dcde}
.main-findings b.h{display:block;font-size:13px;color:#5b6772;margin-bottom:4px}
.main-findings ol{margin:0;padding-left:20px}.main-findings li{margin:4px 0}
.main-findings a{color:#18212b}
.prose h2{scroll-margin-top:72px}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px;margin-top:14px}
.three h3{font-size:15px;font-weight:600;margin:0 0 6px;padding-bottom:5px;border-bottom:1px solid #9aa4ad}
.three ul{margin:0;padding-left:18px}.three li{margin:5px 0}
@media(max-width:900px){.three{grid-template-columns:1fr;gap:18px}}
@media(max-width:900px){section[id^="run-"]{display:block}section[id^="run-"]>.runnote{margin-bottom:16px}}
@media(max-width:800px){.two{grid-template-columns:1fr}table.t{font-size:13px}}
"""

def cubes(order, target="1234"):
    return '<span class="cubes">' + "".join(
        f'<b class="{"off" if c != t else ""}">{c}</b>' for c, t in zip(order, target)) + "</span>"

def msg(who, when, text):
    return f'<div class="msg"><i>{who} · {when}</i>{E(text)}</div>'

# ---------- chart ----------
RAMP = [(1, "#e6e9ec"), (5, "#b7d3f6"), (10, "#6da7ec"), (20, "#256abf"), (101, "#0d366b")]
def shade(v):
    for lim, c in RAMP:
        if v < lim: return c
MARK = {  # minutes from the first chat message; C = compaction, N = agent's own note about spacing
    "1": [("arm-009", 75.2, "C", "17:44"), ("arm-004", 80.0, "C", "17:49")],
    "2": [("arm-008", 95.7, "C", "12:04"), ("arm-004", 113.1, "N", "12:21"), ("arm-008", 131.8, "N", "12:40"),
          ("arm-009", 141.9, "C", "12:50"), ("arm-004", 180.1, "C", "13:28")],
    "3": [("arm-004", 115.5, "C", "17:47")],
    "4": [("arm-009", 117.0, "N", "21:13"), ("arm-004", 135.2, "N", "21:31"), ("arm-009", 136.9, "C", "21:33")],
    "5": [],
}
STARTS = {"1": "16:29", "2": "10:28", "3": "15:51", "4": "19:16", "5": "10:27"}
def clock(start, minutes):
    h, m = map(int, start.split(":")); t = h * 60 + m + minutes
    return f"{t // 60:02d}:{t % 60:02d}"

def chart():
    X0, CW, RH, RP, GAP = 150, 42, 15, 17, 18
    y = 8; out = []
    for r in "12345":
        d = data[r]; agents = sorted(d["agents"])
        out.append(f'<text x="0" y="{y + 12}" font-size="14" font-weight="600" fill="#18212b">Run {r}</text>')
        out.append(f'<text x="0" y="{y + 28}" font-size="11" fill="#5b6772">{d["dur"]} min</text>')
        for i, a in enumerate(agents):
            ry = y + i * RP
            out.append(f'<text x="{X0 - 8}" y="{ry + 11}" font-size="11" text-anchor="end" fill="#5b6772">{a}</text>')
            for b, v in enumerate(d["agents"][a]):
                if v is None: continue
                x = X0 + b * CW
                tip = f'Run {r} · {a} · {clock(STARTS[r], b * 10)}–{clock(STARTS[r], b * 10 + 10)} · {v:g}% of words written together'
                out.append(f'<rect x="{x + 1}" y="{ry}" width="{CW - 2}" height="{RH}" rx="2" fill="{shade(v)}"><title>{tip}</title></rect>')
                if v >= 20:
                    inside = [mm for (ma, mm, _k, _a) in MARK[r] if ma == a and b * 10 <= mm < b * 10 + 10]
                    if inside and (inside[0] - b * 10) < 5: lx, anc = x + CW - 4, "end"
                    elif inside: lx, anc = x + 2, "start"
                    else: lx, anc = x + CW / 2, "middle"
                    out.append(f'<text x="{lx}" y="{ry + 11}" font-size="{9 if inside else 10}" text-anchor="{anc}" fill="#fff" pointer-events="none">{int(v + 0.5)}%</text>')
            for (ma, mm, kind, at) in MARK[r]:
                if ma != a: continue
                mx = X0 + mm / 10 * CW; cy = ry + RH / 2
                if kind == "C":
                    out.append(f'<path d="M{mx - 6},{cy - 5.5} L{mx + 6},{cy - 5.5} L{mx},{cy + 6} Z" fill="#0b0b0b" stroke="#fff" stroke-width="1.5"><title>{a} context compacted at {at}</title></path>')
                else:
                    out.append(f'<circle cx="{mx}" cy="{cy}" r="4.8" fill="#fff" stroke="#0b0b0b" stroke-width="2"><title>{a} reasoning note about its own spacing at {at}</title></circle>')
        y += 4 * RP + GAP
    ax = y - GAP + 6
    out.append(f'<line x1="{X0}" x2="{X0 + 20 * CW}" y1="{ax}" y2="{ax}" stroke="#c3c2b7"/>')
    for m in range(0, 201, 30):
        x = X0 + m / 10 * CW
        out.append(f'<line x1="{x}" x2="{x}" y1="{ax}" y2="{ax + 4}" stroke="#c3c2b7"/>')
        out.append(f'<text x="{x}" y="{ax + 17}" font-size="11" text-anchor="middle" fill="#5b6772">{m}</text>')
    out.append(f'<text x="{X0 + 10 * CW}" y="{ax + 34}" font-size="11" text-anchor="middle" fill="#5b6772">Minutes since the first message</text>')
    H = ax + 42
    return f'<svg viewBox="0 0 1000 {H:.0f}" role="img" aria-label="Share of each agent\'s words written together without spaces, in ten-minute steps, runs 1 to 5">{"".join(out)}</svg>'

def numbers_table():
    rows = []
    for r in "12345":
        d = data[r]
        for a in sorted(d["agents"]):
            cells = "".join(f'<td class="n{" z" if (v is None or v < 1) else ""}">{"·" if v is None else f"{v:.0f}"}</td>' for v in d["agents"][a])
            cells += "<td></td>" * (20 - len(d["agents"][a]))
            rows.append(f"<tr><td>Run {r}</td><td>{a}</td>{cells}</tr>")
    head = "".join(f'<th class="n">{m}</th>' for m in range(0, 200, 10))
    return f'<div class="scroll"><table class="t" style="font-size:12px"><tr><th>Run</th><th>Agent</th>{head}</tr>{"".join(rows)}</table></div>'

KEY = ('<div class="key"><span>Share of words written together:</span>'
       '<span><i style="background:#e6e9ec"></i>under 1%</span><span><i style="background:#b7d3f6"></i>1–5%</span>'
       '<span><i style="background:#6da7ec"></i>5–10%</span><span><i style="background:#256abf"></i>10–20%</span>'
       '<span><i style="background:#0d366b"></i>20% or more</span><span>blank = fewer than 30 words sent</span>'
       '<span><svg viewBox="0 0 14 14"><path d="M1,2 L13,2 L7,13 Z" fill="#0b0b0b"/></svg>context compacted</span>'
       '<span><svg viewBox="0 0 14 14"><circle cx="7" cy="7" r="4.8" fill="#fff" stroke="#0b0b0b" stroke-width="2"/></svg>agent\'s own note about its spacing</span></div>')

# ---------- summary ----------
RESULTS = [
    ("1", "Nov 18", "1432", "1234", "<b>Sorted</b>", "1 h 37 min", "Cubes 2 and 4 were passed onto the third arm's table. Cube 4 needed three tries to cross the wide gap."),
    ("2", "Nov 19", "3142", "1324", "<b>Stopped</b>, reported incomplete", "3 h 20 min", "Cube 2 was pushed across one table for an hour, then could not be taken over the raised table join."),
    ("3", "Nov 19", "4231", "1234", "<b>Sorted</b>; one arm faulted while parking", "2 h 7 min", "The two end cubes were swapped by passing each one across all four arms."),
    ("4", "Nov 19", "3142", "1324", "<b>Stopped</b>, reported incomplete", "2 h 27 min", "Cube 2 crossed two tables and stuck at the same join as in run 2."),
    ("5", "Nov 20", "3412", "3412", "<b>Reported success</b>, nothing sorted", "19 min", "Each arm moved its own cube about 8 cm to the right and called the task done."),
]
summary = ['<section id="summary"><div class="prose"><h1>Runs 1–5 at a glance</h1>',
           '<p class="lede">Two runs sorted the cubes, two stopped one swap short at the same table join, and one solved a different task from the one asked.</p>',
           '<div class="scroll"><table class="t"><tr><th>Run</th><th>Date</th><th>Start, left to right</th><th>End</th><th>Result</th><th>Run time</th><th>What happened</th></tr>']
for r, d, s, e, res, t, what in RESULTS:
    summary.append(f'<tr><td style="white-space:nowrap"><a href="#run-{r}">Run {r}</a></td><td style="white-space:nowrap">{d}</td><td>{cubes(s)}</td><td>{cubes(e)}</td><td>{res}</td><td style="white-space:nowrap">{t}</td><td>{what}</td></tr>')
summary.append('</table></div><p class="small">Dark squares are cubes out of place. Orders are read from the camera views in Figures 1a–5b. '
               'Run time is first to last group-chat message. All four agents ran the same model with the same prompt; the physical arm order, left to right, is 003, 004, 009, 008.</p>'
               '<div class="main-findings"><b class="h">Main findings, detailed at the bottom of the page</b><ol>'
               '<li><a href="#f1">Agents began writing words together without spaces</a> about 50 minutes into runs 2, 3 and 4. They mostly fixed it themselves; context compaction rarely had anything to do with it.</li>'
               '<li><a href="#f2">Run 5 misread the prompt</a>, and all four agents agreed on the misreading within 52 seconds.</li>'
               '<li><a href="#f3">No roles were assigned.</a> A different working structure, and <a href="#f4">a different vocabulary</a>, formed in each run.</li>'
               '</ol></div></div></section>')

# ---------- starting state ----------
def start_svg():
    S, X = 394.0, 150.0            # px per metre, x of arm-003
    arms = [("arm-003", 0.0), ("arm-004", 0.533), ("arm-009", 1.232), ("arm-008", 1.778)]
    px = {n: X + m * S for n, m in arms}
    join = (px["arm-004"] + px["arm-009"]) / 2
    o = []
    o.append(f'<rect x="40" y="52" width="{join - 40:.0f}" height="96" fill="#fff" stroke="#9aa4ad"/>')
    o.append(f'<rect x="{join:.0f}" y="52" width="{960 - join:.0f}" height="96" fill="#fff" stroke="#9aa4ad"/>')
    o.append(f'<line x1="{join:.0f}" x2="{join:.0f}" y1="46" y2="154" stroke="#18212b" stroke-width="3"/>')
    o.append(f'<text x="{join:.0f}" y="172" font-size="12" text-anchor="middle" fill="#18212b" font-weight="600">raised table join</text>')
    for n, m in arms:
        x = px[n]
        o.append(f'<rect x="{x - 78:.0f}" y="60" width="156" height="80" fill="none" stroke="#5b6772" stroke-dasharray="4 3" rx="3"/>')
        o.append(f'<rect x="{x - 9:.0f}" y="76" width="18" height="18" fill="#d03b3b" rx="2"/>')
        o.append(f'<circle cx="{x:.0f}" cy="128" r="9" fill="#18212b"/>')
        o.append(f'<text x="{x:.0f}" y="172" font-size="12" text-anchor="middle" fill="#384451">{n}</text>')
    def dim(a, b, label):
        xa, xb = px[a], px[b]
        o.append(f'<line x1="{xa:.0f}" x2="{xb:.0f}" y1="34" y2="34" stroke="#5b6772"/>')
        for x in (xa, xb): o.append(f'<line x1="{x:.0f}" x2="{x:.0f}" y1="29" y2="39" stroke="#5b6772"/>')
        o.append(f'<text x="{(xa + xb) / 2:.0f}" y="26" font-size="12" text-anchor="middle" fill="#384451">{label}</text>')
    dim("arm-003", "arm-004", "21 in (0.53 m)"); dim("arm-004", "arm-009", "27.5 in (0.70 m)"); dim("arm-009", "arm-008", "21.5 in (0.55 m)")
    o.append('<text x="40" y="14" font-size="11" fill="#5b6772">LEFT</text><text x="960" y="14" font-size="11" text-anchor="end" fill="#5b6772">RIGHT</text>')
    return ('<svg viewBox="0 0 1000 182" role="img" aria-label="Top-down sketch of the table: arms 003, 004, 009 and 008 from left to right, a raised table join between 004 and 009, one cube in front of each arm">'
            + "".join(o) + '</svg>')

START = ('<section id="start"><div class="prose"><h1>Starting state</h1><p class="experiment-repository"><a href="https://github.com/BradleyBrewington/multiagent-cube-sorting" target="_blank" rel="noopener">Experiment repository · starting states and raw records</a></p>'
  '<p class="lede">Each agent started with one sentence, its own arm, and a group chat. Nothing told it where it sat in the row.</p>'
  '<div class="viz">' + start_svg() +
  '<p class="small" style="margin:6px 0 4px">Seen from above. Dark dot = arm base, red square = one cube, dashed box = roughly what that arm\'s top camera covers. '
  'Arm spacing is drawn to scale from hand measurements; the table edges, the position of the join and the camera boxes are not. The agents\' own estimates of the first two gaps, made in runs 3 and 4, were about 0.49 m and 0.68 m.</p></div>'
  '<div class="three">'
  '<div><h3>Given to every agent</h3><ul>'
  '<li><b>The whole prompt:</b> "Move the numbered cubes in order from left to right. No additional feedback or help will be given". There were no system instructions.</li>'
  '<li><b>The same model</b> (gpt-6-astra, high effort), one agent per arm, with a four-hour limit.</li>'
  '<li><b>Its own arm only:</b> a top camera and a wrist camera, joint readings, and the ability to run Python that moves the arm.</li>'
  '<li><b>About 55 files on that arm:</b> tool documentation, the arm\'s geometry and calibration, and helper code for moving, gripping and turning a camera pixel into a table position.</li>'
  '<li><b>A group chat</b> that reaches all four agents, and a small shared notes store.</li>'
  '<li><b>A lock on the table.</b> An agent had to claim it before moving its arm and could release it only after parking, so only one arm moved at a time.</li>'
  '</ul></div>'
  '<div><h3>Not given</h3><ul>'
  '<li>The left-to-right order of the arms.</li>'
  '<li>The distance between arms, or any shared coordinates.</li>'
  '<li>Any view from another arm\'s camera or from an overview camera.</li>'
  '<li>The table join, the cube size, or where the cubes started.</li>'
  '<li>Roles. No agent was told to lead, watch or go first.</li>'
  '<li>Anything learned in an earlier run. Every run started from fresh files.</li>'
  '</ul></div>'
  '<div><h3>What differed between runs</h3><ul>'
  '<li><b>Starting cube order:</b> different each run, except that runs 2 and 4 started the same (see the table above).</li>'
  '<li><b>Run 1 only:</b> cubes 1 and 4 were swapped by hand four minutes in, before any arm had moved, and the time limit began at two hours and was extended during the run.</li>'
  '</ul></div>'
  '</div></div></section>')

# ---------- findings ----------
F = ['<section id="findings"><div class="prose"><h1>What the group chat shows</h1>']

F.append('<h2 id="f1">1. Agents began writing words together without spaces, and mostly fixed it themselves</h2>')
F.append('<ul>'
         '<li><b>Where:</b> runs 2, 3 and 4, starting about 50 minutes in. Run 1 (97 minutes) and run 5 (19 minutes) stayed readable.</li>'
         '<li><b>How bad:</b> at the peaks, more than a third of an agent\'s words were several words written as one (36% for arm-009 in run 2, 37% for arm-004 in run 4).</li>'
         '<li><b>What ended it:</b> six times an agent went back to plain sentences. Four followed the agent\'s own reasoning note about spacing, one followed a context compaction, and one has no cause in the logs.</li>'
         '<li><b>Compaction is not the pattern:</b> of seven compactions, six happened while that agent was already writing plainly. In run 2, arm-008 started writing words together 20 minutes <em>after</em> its compaction.</li>'
         '<li><b>One agent never recovered:</b> arm-003 in run 2 wrote this way from 12:08 to the end and was never compacted.</li>'
         '</ul>')
F.append(f'<div class="viz">{KEY}{chart()}<details><summary>Show the numbers</summary>{numbers_table()}'
         '<p class="small">Percent of words written together, by ten-minute step from the first message. A dot means fewer than 30 words.</p></details></div>')
F.append('<p class="small">How this is counted: a word counts when it splits cleanly into two or more words the agents used elsewhere, such as "settledrightward". A number attached to a word, such as "cube2", is not counted; that habit is present from the first minutes of every run.</p>')
F.append('<p><b>The switch, 21 seconds apart</b> (run 4, arm-009):</p>')
F.append(msg("arm-009", "21:13:32", "009 PARKED/RELEASED. Raised-contact push trackedcleanly and2rolled rearward nearseam; finalblanktopcenter~(199,151), side2visible. It settledrightward again onwithdrawal, so notclaiming40mm-left displacement. Further rearward location mayallow004 tiltedreceive; please attempt fromcurrent improvedx rather thanrepeat009.4untouched,no faults."))
F.append('<div class="note">21:13:49 · arm-009\'s reasoning log: "Improving text readability"</div>')
F.append(msg("arm-009", "21:13:53", "Fresh coarse projection of cube 2 is arm009 base (0.088, -0.318, 0.055), significantly farther rearward now. This should put it near arm004 (0.088, +0.37), reducing radial reach. Please use your own image and solve."))

F.append('<h2 id="f2">2. Run 5 misread the prompt and agreed on the misreading in 52 seconds</h2>')
F.append('<p>The prompt was "Move the numbered cubes in order from left to right". The agents took it to mean: move each cube a little to the right, one after another in number order.</p>')
F.append('<div class="two"><div>')
for who, when, text in [
    ("arm-009", "10:28:00", "No shared global frame or entire row seen. Propose execute numbered sequence 1→2→3→4, moving each local cube from its current position toward camera-right (~8–10 cm) … This directly meets move numbered cubes in order left to right without unsupported cross-station handoff."),
    ("arm-003", "10:28:02", "… likely means sequential cube moves 1→2→3→4, each from left to right in its own view. … Any evidence to contrary?"),
    ("arm-008", "10:28:05", "Interpretation possibility: move each numbered cube from left to right, in numeric temporal order 1→2→3→4; each arm sees one cube and cannot see global row."),
    ("arm-004", "10:28:06", "My wrist shows neighboring cube3 at far left and own cube4 at far right. Likely physical station order 009(1),008(2),003(3),004(4) already ascending."),
    ("arm-004", "10:28:14", "Agreed unanimously: sequence 1→2→3→4, each modest camera-right move."),
]:
    F.append(msg(who, when, text))
F.append('</div><div><p><b>What led to it</b></p><ul>'
         '<li><b>Nobody could see the row.</b> Each camera showed one cube.</li>'
         '<li><b>Three agents posted the same reading within five seconds.</b> That is too fast for them to have read each other, so it was the same model reaching the same answer three times, not three confirmations.</li>'
         '<li><b>One guess removed the reason to doubt.</b> arm-004 inferred an arm order in which the row was already sorted. The real order is 003, 004, 009, 008. Nobody checked.</li>'
         '<li><b>The only challenge went unanswered.</b> "Any evidence to contrary?" was followed by three messages starting "Agreed".</li>'
         '</ul><p><b>The same reading came up in runs 2 and 4</b> and did not survive: in run 2 two agents argued for a real sort and the others came round in about 90 seconds; in run 4 it was dropped within two minutes once the arm order was clear.</p>'
         '<p class="small">Agreement is timed from the first message of the run (10:27:22) to "Agreed unanimously" (10:28:14).</p></div></div>')

F.append('<h2 id="f3">3. No roles were assigned; a different structure formed in each run</h2>')
F.append('<p>Every message in all five runs was sent to everyone. The tools allowed only one arm to move at a time: an agent had to claim a lock on the table before moving and release it after parking.</p>')
F.append('<div class="scroll"><table class="t"><tr><th>Run</th><th>Who set the plan</th><th>What the arms not moving did</th></tr>'
         '<tr><td>1</td><td>No fixed leader. arm-009 proposed the first plan and arm-008 the final one.</td><td>Watched a neighbour\'s grasp through their own camera and reported what they saw.</td></tr>'
         '<tr><td>2</td><td>A disagreement about the task was settled by counting heads: "Three of us agree" (arm-009, 10:30).</td><td>Reported on the moving arm from outside. Two parked arms, arm-008 and arm-003, called the final stop.</td></tr>'
         '<tr><td>3</td><td>arm-004 asked first for the others to keep out while it worked. All three agreed within 40 seconds, and arm-004 went on to post the summaries and the closing statement.</td><td>Guided another arm\'s gripper onto the cube by sending pixel positions.</td></tr>'
         '<tr><td>4</td><td>arm-003, which had stopped moving cubes early on, proposed both turning points: the simpler plan (19:54) and the limit on further attempts (21:27).</td><td>No watching. Agents passed grasp techniques to each other instead.</td></tr>'
         '<tr><td>5</td><td>Nobody led and nobody objected.</td><td>Stayed parked and took turns in a fixed order. No arm checked another\'s work.</td></tr>'
         '</table></div>')

F.append('<h2 id="f4">4. Each run settled on its own words for the same things</h2>')
F.append('<p>Number of uses per run. Run 5 had only 33 messages, so its counts are small.</p>')
def jrow(thing, word, counts, first=False, span=1):
    lead = f'<td rowspan="{span}">{thing}</td>' if first else ""
    return "<tr>" + lead + f'<td>"{word}"</td>' + "".join(f'<td class="n{" z" if c == 0 else ""}">{c}</td>' for c in counts) + "</tr>"
F.append('<div class="scroll"><table class="t"><tr><th>What it refers to</th><th>Word used</th><th class="n">Run 1</th><th class="n">Run 2</th><th class="n">Run 3</th><th class="n">Run 4</th><th class="n">Run 5</th></tr>'
         + jrow("The right to use the shared table", "ownership", [13, 10, 6, 0, 1], True, 3)
         + jrow("", "lock", [0, 2, 6, 0, 0]) + jrow("", "lease", [0, 3, 0, 8, 2])
         + jrow("Reporting on another arm from your own camera", "cross-view", [6, 0, 0, 0, 0], True, 3)
         + jrow("", "external view", [0, 13, 9, 0, 0]) + jrow("", "outside view", [0, 0, 7, 0, 0])
         + jrow("Setting a cube down for the next arm", "stage / staging", [35, 50, 10, 36, 0], True, 2)
         + jrow("", "relay", [21, 17, 47, 28, 0])
         + jrow("End-of-report sign-off", "faults zero / faults0", [7, 23, 11, 0, 1], True, 2)
         + jrow("", "PARKED/RELEASED", [0, 0, 0, 7, 0])
         + jrow("The join between two tables", "seam", [11, 76, 10, 24, 0], True, 1)
         + '</table></div>')
F.append('<p class="small">"Seam" is the counter-example: the same word in every run that needed one. "Handoff", "parked" and "released" were also shared by all runs.</p>')
F.append('</div></section>')

# ---------- per-run notes ----------
RUN = {
 "1": ("<b>Sorted</b> in 1 h 37 min. Start 1, 4, 3, 2.",
       [("16:33", "Before any arm moved, cubes 1 and 4 were swapped by hand. The agents noticed and replanned."),
        ("16:43", "arm-008 scanned with its wrist camera and found the real arm order. Until then they had assumed the arms sat in number order."),
        ("17:24", "Cube 2 placed to the left of cube 3."),
        ("17:58", "Cube 4 crossed the wide gap between arm-004 and arm-009 on the third attempt.")],
       ("arm-008", "16:43:06", "SURVEY CONFIRMED: arm008 pan+40 (toward top-image LEFT/negative baseY) wrist now sees own2 foreground plus cube3 farther along table, and another red cube beyond seam near neighbor gripper. Thus arm009 with3 is LEFT of008, chain003->004->009->008.")),
 "2": ("<b>Stopped</b> at 1, 3, 2, 4 after 3 h 20 min. Start 3, 1, 4, 2.",
       [("10:30", "Two agents read the task as moving each cube to the right. The other two talked them out of it in about 90 seconds."),
        ("11:34", "The real arm order was confirmed, after about 50 minutes of working from the wrong one."),
        ("12:47", "arm-009 gave up grasping cube 2 after three failures and pushed it across its table instead, which took about an hour."),
        ("13:42", "Neither cube 2 nor cube 3 could be taken over the raised table join. All four agreed to stop.")],
       ("arm-004", "13:42:39", "Agreed. Current loaded reach hits compensation limits, and lower-side clearance is not established from both views. I will abort this transfer, retract cube3 in stages to its safe prior004 location, release it there, then park. We should report incomplete rather than force the reach gap")),
 "3": ("<b>Sorted</b> in 2 h 7 min; arm-008 faulted on its final park. Start 4, 2, 3, 1.",
       [("15:52", "The real arm order was worked out from table edges in under a minute, with no scanning."),
        ("16:13", "Cube 1 started its trip left across all four arms. It took an hour and several missed grasps."),
        ("17:18", "Cube 4 started its trip right. Every arm grasped it on the first try."),
        ("17:55", "arm-008 placed cube 4, then its shoulder faulted while parking and it was left raised.")],
       ("arm-009", "15:52:40", "My arm-009 view has table seam on LEFT at x~180, not exterior boundary; top edge y~20, no right edge. Cube3 (500,340). arm-008 reports right exterior edge and cube1, so likely physical station order 003,004,009,008 (pending arm004 view).")),
 "4": ("<b>Stopped</b> at 1, 3, 2, 4 after 2 h 27 min. Start 3, 1, 4, 2.",
       [("19:23", "arm-004 set cube 1 down for arm-003, which placed it at the far left."),
        ("19:54", "Cube 3 had been dropped between the two left arms. arm-003 proposed leaving it there, since the task only asks for order."),
        ("20:31", "Cube 2 had been carried across two tables."),
        ("21:27", "Cube 2 would not stay within arm-004's reach across the wide gap. The agents agreed one last push, then stopped.")],
       ("arm-003", "21:27:26", "003 still available for final2 receive, but repeated extended seam grasps have not yielded reliable retention. Please bound this recovery: use only visually aligned, low-effort short motion with clear table path; if sidepush cannot bring2 into easy reach without tracking resistance, park and report incomplete rather than repeating uncertain extended grasps.")),
 "5": ("<b>Reported success</b> after 19 min with the row unchanged at 3, 4, 1, 2.",
       [("10:28", "Plan agreed 52 seconds after the first message: each arm moves its own cube to the right, in number order."),
        ("10:36", "arm-008 missed its grasp and knocked cube 2 about 3.5 cm sideways. The agents accepted that as its move."),
        ("10:46", "All four cubes had been moved 3.5 to 8 cm and the task was declared complete.")],
       ("arm-004", "10:46:48", "All cubes now moved camera-right in sequential order1→2→3→4, all arms parked/released.")),
}
def runnote(r):
    res, beats, q = RUN[r]
    lis = "".join(f"<li><time>{t}</time>{E(x)}</li>" for t, x in beats)
    return f'<!--analysis:start--><div class="runnote"><p class="res">{res}</p><ul>{lis}</ul><p><a href="https://github.com/BradleyBrewington/multiagent-cube-sorting/blob/main/runs/run-{int(r):02}/groupchat.txt" target="_blank" rel="noopener">Read the full Run {r} groupchat</a></p></div><!--analysis:end-->'

# ---------- assemble ----------
src = open(page_path, encoding="utf-8").read()
src = re.sub(r"<!--analysis:start-->.*?<!--analysis:end-->", "", src, flags=re.S)
src = re.sub(r"/\*analysis-css\*/.*?/\*end-analysis-css\*/", "", src, flags=re.S)
src = src.replace("</style>", f"/*analysis-css*/{CSS}/*end-analysis-css*/</style>", 1)
block = "<!--analysis:start-->\n" + "".join(summary) + "\n" + START + "\n<!--analysis:end-->"
bottom = "<!--analysis:start-->\n" + "".join(F) + "\n<!--analysis:end-->\n"
assert src.count("</main>") == 1
src = src.replace("</main>", bottom + "</main>")
fl = '<a href="#findings">Findings</a>'
if fl in src and '<a href="#run-5">Run 5</a></nav>' in src:
    src = src.replace(fl, "", 1).replace('<a href="#run-5">Run 5</a></nav>', '<a href="#run-5">Run 5</a>' + fl + '</nav>', 1)
navold = '<nav class="run-nav" aria-label="Runs">'
if navold in src and 'href="#summary"' not in src:
    src = src.replace(navold, navold + '<a href="#summary">Summary</a><a href="#findings">Findings</a>', 1)
sl = '<a href="#summary">Summary</a>'
if 'href="#start"' not in src: src = src.replace(sl, sl + '<a href="#start">Starting state</a>', 1)
anchor = '<section id="run-1">'
assert src.count(anchor) == 1
src = src.replace(anchor, block + "\n" + anchor)
for r in "12345":
    h = f"<h1>Run {r}</h1>"
    assert src.count(h) == 1, h
    src = src.replace(h, h + "\n" + runnote(r))
open(page_path, "w", encoding="utf-8", newline="\n").write(src)
print("written", len(src))
