"""Build the animated SVGs for the GitHub profile README (light + dark).

Usage: python3 -I scripts/build_svgs.py assets
Self-contained SVGs: no scripts, fonts or external images, so GitHub
renders them as images. Motion uses SMIL plus CSS; CSS motion stops
under prefers-reduced-motion.
"""
import math
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]

THEMES = {
    "light": dict(
        bg="#FAFAFC", panel="#FFFFFF", chrome="#F1F2F6", ink="#14151A", muted="#5E6270",
        faint="#9AA0AE", line="#E3E5EC", grid="#ECEEF4", accent="#5B3DF5",
        accent_soft="rgba(91,61,245,0.10)", ok="#0E9F6E", string="#0E7C66",
        key="#B4235A",
    ),
    "dark": dict(
        bg="#0B0D12", panel="#12151C", chrome="#191D27", ink="#E8EAF0", muted="#9097A6",
        faint="#5C6373", line="#232836", grid="#141824", accent="#8B7BFF",
        accent_soft="rgba(139,123,255,0.14)", ok="#34D399", string="#34D399",
        key="#F28DB5",
    ),
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
MONO_W = 0.602  # advance width of one monospace character, in em


def svg(w, h, body, title, desc, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">{escape(title)}</title>
<desc id="d">{escape(desc)}</desc>
<style>
{css}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
{body}
</svg>
'''


def grid(t, w, h, step=32):
    return f'''<defs><pattern id="g" width="{step}" height="{step}" patternUnits="userSpaceOnUse">
  <path d="M{step} 0H0V{step}" fill="none" stroke="{t['grid']}" stroke-width="1"/></pattern></defs>
<rect width="{w}" height="{h}" fill="{t['bg']}"/><rect width="{w}" height="{h}" fill="url(#g)"/>'''


def window(t, x, y, w, h, tab):
    return f'''
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{t['panel']}" stroke="{t['line']}"/>
<path d="M{x} {y + 10}a10 10 0 0 1 10-10h{w - 20}a10 10 0 0 1 10 10v24H{x}z" fill="{t['chrome']}"/>
<circle cx="{x + 18}" cy="{y + 17}" r="5" fill="#FF5F57"/>
<circle cx="{x + 34}" cy="{y + 17}" r="5" fill="#FEBC2E"/>
<circle cx="{x + 50}" cy="{y + 17}" r="5" fill="#28C840"/>
<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t['muted']}">{escape(tab)}</text>'''


def typed(lines, x, y, lh, size, start, per_char, gap, clip_prefix, t):
    """Type each line of coloured (text, colour) runs once, then hold."""
    out, at = "", start
    cw = size * MONO_W
    for i, runs in enumerate(lines):
        text_len = sum(len(s) for s, _ in runs)
        width = text_len * cw + 4
        dur = max(0.15, text_len * per_char)
        yy = y + i * lh
        tspans = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in runs)
        out += f'''
  <clipPath id="{clip_prefix}{i}"><rect x="{x}" y="{yy - size - 2}" height="{size + 10}" width="0">
    <animate attributeName="width" from="0" to="{width:.1f}" begin="{at:.2f}s" dur="{dur:.2f}s" fill="freeze"/>
  </rect></clipPath>
  <text x="{x}" y="{yy}" font-family="{MONO}" font-size="{size}" xml:space="preserve" clip-path="url(#{clip_prefix}{i})">{tspans}</text>'''
        at += dur + gap
    return out, at


# ---------------------------------------------------------------- header

def header(t):
    W, H = 1200, 500
    a, s, k, m, i_ = t["accent"], t["string"], t["key"], t["muted"], t["ink"]
    code = [
        [("const ", a), ("ifeoma", i_), (" = {", m)],
        [("  role", k), (": ", m), ('"High-Value Account Manager, Google Ads"', s), (",", m)],
        [("  focus", k), (": [", m), ('"AI agents"', s), (", ", m), ('"web apps"', s), (", ", m), ('"automation"', s), ("],", m)],
        [("  builds", k), (": [", m), ('"Kiakia"', s), (", ", m), ('"secure web apps"', s), ("],", m)],
        [("  stack", k), (": [", m), ('"Claude"', s), (", ", m), ('"Python"', s), (", ", m), ('"React"', s), (", ", m), ('"AWS"', s), ("],", m)],
        [("  certified", k), (": [", m), ('"AWS"', s), (", ", m), ('"Google Ads Search"', s), ("],", m)],
        [("  ships", k), (": ", m), ("true", a), (",", m)],
        [("};", m)],
    ]
    wx, wy, ww, wh = 60, 196, 650, 270
    gutter = "".join(
        f'<text x="{wx + 30}" y="{wy + 66 + j * 24}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{t["faint"]}">{j + 1}</text>'
        for j in range(len(code)))
    lines, end = typed(code, wx + 46, wy + 66, 24, 14.5, 0.8, 0.016, 0.08, "cl", t)
    caret_y = wy + 66 + (len(code) - 1) * 24
    caret_x = wx + 46 + 2 * 14.5 * MONO_W + 2

    # node network
    cx, cy = 950, 300
    names = ["AI agents", "Web apps", "CRM", "Data", "Automation", "Cloud"]
    nodes, edges, pulses = "", "", ""
    pts = []
    for j, n in enumerate(names):
        ang = -math.pi / 2 + j * 2 * math.pi / len(names)
        px, py = cx + 165 * math.cos(ang), cy + 150 * math.sin(ang)
        pts.append((px, py))
    for j, (px, py) in enumerate(pts):
        nx, ny = pts[(j + 1) % len(pts)]
        edges += f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{t["line"]}" stroke-width="1.5"/>'
        edges += f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{t["line"]}" stroke-width="1" stroke-dasharray="3 5"/>'
        pulses += f'''
  <circle r="4" fill="{a}">
    <animateMotion dur="2.4s" begin="{j * 0.4:.1f}s" repeatCount="indefinite" path="M{cx},{cy} L{px:.1f},{py:.1f}"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.8;1" dur="2.4s" begin="{j * 0.4:.1f}s" repeatCount="indefinite"/>
  </circle>'''
        label_y = py + (34 if py >= cy - 5 else -24)
        nodes += f'''
  <circle cx="{px:.1f}" cy="{py:.1f}" r="15" fill="{t['accent_soft']}">
    <animate attributeName="r" values="12;20;12" dur="2.4s" begin="{j * 0.4 + 2.2:.1f}s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{px:.1f}" cy="{py:.1f}" r="8" fill="{t['panel']}" stroke="{a}" stroke-width="2.5"/>
  <text x="{px:.1f}" y="{label_y:.1f}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{i_}">{names[j]}</text>'''

    css = """
.in { opacity: 0; animation: in .8s cubic-bezier(.2,.7,.2,1) forwards; }
.i1 { animation-delay: .05s } .i2 { animation-delay: .2s } .i3 { animation-delay: .35s } .i4 { animation-delay: .5s }
@keyframes in { from { opacity: 0; transform: translateY(10px) } to { opacity: 1; transform: none } }
.blink { animation: blink 1.05s steps(1) infinite; }
@keyframes blink { 50% { opacity: 0 } }
.spin { transform-box: fill-box; transform-origin: center; animation: spin 26s linear infinite; }
@keyframes spin { to { transform: rotate(360deg) } }
"""
    body = f'''
{grid(t, W, H)}
<text class="in i1" x="60" y="62" font-family="{MONO}" font-size="14" fill="{a}">// github.com/Ify-O</text>
<text class="in i2" x="58" y="122" font-family="{SANS}" font-size="58" font-weight="800" letter-spacing="-1.5" fill="{i_}">Ifeoma Osegbo</text>
<text class="in i3" x="60" y="162" font-family="{SANS}" font-size="22" fill="{m}">Business problems in. <tspan fill="{a}" font-weight="700">Working solutions out.</tspan></text>
<g class="in i4">
  {window(t, wx, wy, ww, wh, "ifeoma.ts")}
  {gutter}
  {lines}
  <rect class="blink" x="{caret_x:.1f}" y="{caret_y - 14}" width="8" height="17" fill="{a}" opacity="0">
    <set attributeName="opacity" to="1" begin="{end:.2f}s"/>
  </rect>
</g>
<g class="in i4">
  <circle class="spin" cx="{cx}" cy="{cy}" r="215" fill="none" stroke="{t['line']}" stroke-dasharray="2 10"/>
  {edges}
  {pulses}
  {nodes}
  <circle cx="{cx}" cy="{cy}" r="40" fill="{a}"/>
  <circle cx="{cx}" cy="{cy}" r="40" fill="none" stroke="{a}" stroke-width="2" opacity=".5">
    <animate attributeName="r" values="40;62" dur="2.4s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".5;0" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="{cx}" y="{cy + 8}" text-anchor="middle" font-family="{MONO}" font-size="22" font-weight="700" fill="#FFFFFF">IO</text>
</g>
'''
    return svg(W, H, body, "Ifeoma Osegbo",
               "Ifeoma Osegbo. Business problems in, working solutions out. A code editor types out a profile: "
               "Account Manager in Google Ads, focused on AI agents, automation and web apps, building Kiakia "
               "and secure web apps with Claude, Python, React and AWS, certified in AWS and Google Ads Search. "
               "Beside it, a network links AI agents, web apps, CRM, data, automation and cloud.", css)


# ---------------------------------------------------------------- highlights (terminal)

def highlights(t):
    W, H = 1200, 300
    a, m, i_, ok = t["accent"], t["muted"], t["ink"], t["ok"]
    rows = [
        ("✓", ok, "8+ yrs  ", "sales, business development and client relationships"),
        ("✓", ok, "AI      ", "designs and ships AI agents and automations with Claude"),
        ("✓", ok, "AWS     ", "Certified Cloud Practitioner, trained software developer"),
        ("✓", ok, "Master's", "in Business Management, Magna Cum Laude"),
        ("→", a, "now     ", "High-Value Account Manager, Google Ads · TP · UK & Ireland"),
    ]
    cmd, end = typed([[("$ ", ok), ("ifeoma ", i_), ("--highlights", a)]], 92, 104, 0, 16, 0.4, 0.05, 0, "cm", t)
    out = ""
    for j, (mark, col, k, v) in enumerate(rows):
        y = 146 + j * 28
        b = end + 0.25 + j * 0.22
        out += f'''
  <g opacity="0">
    <set attributeName="opacity" to="1" begin="{b:.2f}s"/>
    <text x="92" y="{y}" font-family="{MONO}" font-size="15" xml:space="preserve"><tspan fill="{col}">{mark}</tspan>  <tspan fill="{i_}" font-weight="700">{escape(k)}</tspan>  <tspan fill="{m}">{escape(v)}</tspan></text>
  </g>'''
    css = """.blink { animation: blink 1.05s steps(1) infinite; } @keyframes blink { 50% { opacity: 0 } }"""
    body = f'''
{grid(t, W, H)}
{window(t, 60, 50, 1080, 230, "zsh · highlights")}
{cmd}
{out}
<rect class="blink" x="92" y="{146 + 5 * 28 - 13}" width="8" height="16" fill="{a}" opacity="0">
  <set attributeName="opacity" to="1" begin="{end + 0.25 + 5 * 0.22:.2f}s"/>
</rect>
'''
    return svg(W, H, body, "Highlights",
               "8+ years in sales, business development and client relationships. "
               "Designs and ships AI agents and automations with Claude. AWS Certified Cloud Practitioner and trained software developer. "
               "Master's in Business Management, Magna Cum Laude. Now: High-Value Account Manager, Google Ads, TP, UK and Ireland.",
               css)


# ---------------------------------------------------------------- pipeline

STAGES = [
    ("listen", "understand the business", "like an account manager"),
    ("plan", "strategy, budget, numbers", "like a founder"),
    ("build", "Python · JS · React · SQL", "tested and reviewed"),
    ("automate", "Claude · MCP · agents", "human in the loop"),
    ("ship", "AWS · Vercel · Docker", "built to scale"),
]


def pipeline(t):
    W, H = 1200, 250
    a, ok, m, i_ = t["accent"], t["ok"], t["muted"], t["ink"]
    cycle, run = 9.0, 6.0
    bx, bw, gap, by, bh = 60, 196, 25, 70, 120
    line_y = by + bh / 2
    total_w = len(STAGES) * bw + (len(STAGES) - 1) * gap
    stages = ""
    for j, (name, c1, c2) in enumerate(STAGES):
        x = bx + j * (bw + gap)
        done_at = run * (j + 1) / len(STAGES)
        kt = f"0;{done_at / cycle:.3f};{done_at / cycle:.3f};1"
        stages += f'''
  <rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{t['panel']}" stroke="{t['line']}"/>
  <rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="none" stroke="{ok}" stroke-width="1.6" opacity="0">
    <animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>
  </rect>
  <g transform="translate({x + 24},{by + 30})">
    <g opacity="1">
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>
      <circle r="8" fill="none" stroke="{t['line']}" stroke-width="2.5"/>
      <path d="M0,-8 A8,8 0 0 1 8,0" fill="none" stroke="{a}" stroke-width="2.5" stroke-linecap="round">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur=".9s" repeatCount="indefinite"/>
      </path>
    </g>
    <g opacity="0">
      <animate attributeName="opacity" values="0;0;1;1" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>
      <circle r="9" fill="{ok}"/>
      <path d="M-4,0 L-1,3 L4,-3" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
  </g>
  <text x="{x + 42}" y="{by + 35}" font-family="{MONO}" font-size="16" font-weight="700" fill="{i_}">{name}</text>
  <text x="{x + 24}" y="{by + 72}" font-family="{SANS}" font-size="13" fill="{m}">{escape(c1)}</text>
  <text x="{x + 24}" y="{by + 92}" font-family="{SANS}" font-size="13" fill="{m}">{escape(c2)}</text>'''
    body = f'''
{grid(t, W, H)}
<text x="60" y="44" font-family="{MONO}" font-size="14" fill="{m}"><tspan fill="{a}">workflow</tspan> · how-i-work.yml · <tspan fill="{ok}">running</tspan></text>
<rect x="{bx}" y="{by + bh + 22}" width="{total_w}" height="4" rx="2" fill="{t['line']}"/>
<rect x="{bx}" y="{by + bh + 22}" width="0" height="4" rx="2" fill="{a}">
  <animate attributeName="width" values="0;{total_w};{total_w}" keyTimes="0;{run / cycle:.3f};1" dur="{cycle}s" repeatCount="indefinite"/>
</rect>
{stages}
'''
    return svg(W, H, body, "How I work",
               "A pipeline that runs in five stages: listen, to understand the business like an account manager; "
               "plan the strategy, budget and numbers like a founder; build in Python, JavaScript, React and SQL, "
               "tested and reviewed; automate with Claude, MCP and agents with a human in the loop; ship on AWS, "
               "Vercel and Docker, built to scale.")


# ---------------------------------------------------------------- stack rings

RINGS = [
    (118, 12, "accent", 70, "Claude · Gemini · Anthropic API · MCP · AI agents · Claude · Gemini · Anthropic API · MCP · AI agents · "),
    (190, 13, "ink", -95, "GA4 · Tag Manager · Sales CRM · Salesforce · Apollo.io · Airtable · Notion · Slack · Google Sheets · "),
    (262, 13, "muted", 130, "Python · FastAPI · PostgreSQL · SQL · JavaScript · TypeScript · React · Node.js · Express · HTML & CSS · Docker · AWS · CloudFormation · Vercel · Supabase · Netlify · Git · Bash · Vitest · Jupyter · "),
]


def stack(t):
    W, H = 1200, 600
    cx, cy = 600, 300
    rings = ""
    for j, (r, size, col, dur, text) in enumerate(RINGS):
        circ = 2 * math.pi * r
        frm, to = (0, 360) if dur > 0 else (360, 0)
        rings += f'''
  <path id="r{j}" d="M{cx - r},{cy} a{r},{r} 0 1,1 {2 * r},0 a{r},{r} 0 1,1 {-2 * r},0" fill="none"/>
  <circle cx="{cx}" cy="{cy}" r="{r - size - 4}" fill="none" stroke="{t['line']}"/>
  <g>
    <animateTransform attributeName="transform" type="rotate" from="{frm} {cx} {cy}" to="{to} {cx} {cy}" dur="{abs(dur)}s" repeatCount="indefinite"/>
    <text font-family="{MONO}" font-size="{size}" font-weight="{700 if j == 0 else 500}" fill="{t[col]}">
      <textPath href="#r{j}" textLength="{circ - 6:.0f}" lengthAdjust="spacing">{escape(text)}</textPath>
    </text>
    <circle cx="{cx + r - size / 2 - 2}" cy="{cy}" r="3" fill="{t['accent']}"/>
  </g>'''
    legend = ""
    for j, (label, col) in enumerate([("AI and agents", "accent"), ("analytics, CRM, data", "ink"), ("build, cloud, ship", "muted")]):
        legend += f'''
  <circle cx="66" cy="{520 + j * 24}" r="5" fill="{t[col]}"/>
  <text x="80" y="{525 + j * 24}" font-family="{MONO}" font-size="13" fill="{t['muted']}">{['inner', 'middle', 'outer'][j]} · {label}</text>'''
    body = f'''
{grid(t, W, H)}
<circle cx="{cx}" cy="{cy}" r="62" fill="{t['accent']}"/>
<circle cx="{cx}" cy="{cy}" r="62" fill="none" stroke="{t['accent']}" stroke-width="2" opacity=".4">
  <animate attributeName="r" values="62;84" dur="3s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values=".4;0" dur="3s" repeatCount="indefinite"/>
</circle>
<text x="{cx}" y="{cy - 2}" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="700" fill="#FFFFFF">stack</text>
<text x="{cx}" y="{cy + 18}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#FFFFFF" opacity=".8">{sum(len({x.strip() for x in r[4].split("·") if x.strip()}) for r in RINGS)} tools</text>
{rings}
<text x="60" y="52" font-family="{MONO}" font-size="14" fill="{t['muted']}"><tspan fill="{t['accent']}">$</tspan> ls ~/stack --rings</text>
{legend}
'''
    tools = ", ".join(x.strip() for r in RINGS for x in dict.fromkeys(r[4].split("·")) if x.strip())
    return svg(W, H, body, "The stack", "Three rotating rings of tools. " + tools + ".")



# ---------------------------------------------------------------- education + certifications (git log)

EDUCATION = [
    ("2025-26", "Software & Web Development", "MigraCode Barcelona · 600+ hours, full stack"),
    ("2022-25", "Master's in Business Management", "EU Business School · Magna Cum Laude"),
    ("2024-25", "AWS re/Start, Cloud Computing", "MigraCode Barcelona with Amazon Web Services"),
    ("2012-16", "BA (Hons) Theatre Arts", "University of Ibadan · communication and performance"),
    ("2011", "HND Mass Communication", "University of Ibadan"),
]
CERTS = [
    ("2026", "Google Ads Search Certification", "Google"),
    ("2026", "AI-Powered Search Ads for Strategists", "Google"),
    ("2026", "Create and Convert Demand with Demand Gen", "Google"),
    ("2026", "Introduction to Python", "DataCamp"),
    ("2025", "AWS Certified Cloud Practitioner", "Amazon Web Services"),
    ("2025", "AWS re/Start Graduate", "Amazon Web Services"),
    ("", "Forward Program", "McKinsey & Company"),
]


def learning(t):
    a, ok, m, i_ = t["accent"], t["ok"], t["muted"], t["ink"]
    W = 1200
    row_h, top = 40, 108
    lane_a, lane_b = 96, 132
    rows = []  # (y, lane, kind, date, title, sub)
    y = top
    rows.append((y, None, "head", "", "education", ""))
    y += 34
    for d, ti, su in EDUCATION:
        rows.append((y, lane_a, "edu", d, ti, su)); y += row_h
    y += 6
    rows.append((y, None, "head", "", "certifications", ""))
    y += 34
    branch_start = y - row_h + 4
    for d, ti, su in CERTS:
        rows.append((y, lane_b, "cert", d, ti, su)); y += row_h
    merge_y = y + 6
    H = merge_y + 70

    edu_ys = [r[0] for r in rows if r[2] == "edu"]
    cert_ys = [r[0] for r in rows if r[2] == "cert"]
    main_len = merge_y - edu_ys[0] + 10
    branch_path = f"M{lane_a},{edu_ys[-1]} C{lane_a},{edu_ys[-1] + 40} {lane_b},{cert_ys[0] - 50} {lane_b},{cert_ys[0]} L{lane_b},{cert_ys[-1]} C{lane_b},{cert_ys[-1] + 30} {lane_a},{merge_y - 20} {lane_a},{merge_y}"

    out = ""
    for j, (yy, lane, kind, d, ti, su) in enumerate(rows):
        b = 0.5 + j * 0.16
        if kind == "head":
            out += f"""
  <g class="row" style="animation-delay:{b:.2f}s">
    <text x="180" y="{yy - 4}" font-family="{MONO}" font-size="13" fill="{m}"># <tspan fill="{a if ti == 'education' else ok}" font-weight="700">{ti}</tspan></text>
    <line x1="180" y1="{yy + 6}" x2="1140" y2="{yy + 6}" stroke="{t['line']}"/>
  </g>"""
            continue
        col = a if kind == "edu" else ok
        chip = "edu" if kind == "edu" else "cert"
        out += f"""
  <g class="row" style="animation-delay:{b:.2f}s">
    <circle cx="{lane}" cy="{yy - 5}" r="7" fill="{t['panel']}" stroke="{col}" stroke-width="3"/>
    <text x="180" y="{yy}" font-family="{MONO}" font-size="13" fill="{t['faint']}">{escape(d or '----')}</text>
    <rect x="250" y="{yy - 16}" width="44" height="20" rx="10" fill="{t['accent_soft'] if kind == 'edu' else 'none'}" stroke="{col}" stroke-width="1"/>
    <text x="272" y="{yy - 2}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" fill="{col}">{chip}</text>
    <text x="310" y="{yy}" font-family="{SANS}" font-size="16" font-weight="700" fill="{i_}">{escape(ti)}</text>
    <text x="700" y="{yy}" font-family="{SANS}" font-size="14" fill="{m}">{escape(su)}</text>
  </g>"""

    css = """
.row { opacity: 0; animation: row .6s cubic-bezier(.2,.7,.2,1) forwards; }
@keyframes row { from { opacity: 0; transform: translateX(-12px) } to { opacity: 1; transform: none } }
"""
    body = f"""
{grid(t, W, H)}
{window(t, 40, 30, 1120, H - 50, "zsh · git log --graph education certifications")}
<text x="72" y="84" font-family="{MONO}" font-size="15" fill="{i_}"><tspan fill="{ok}">$</tspan> git log --graph <tspan fill="{a}">education</tspan> <tspan fill="{ok}">certifications</tspan></text>
<line x1="{lane_a}" y1="{edu_ys[0] - 5}" x2="{lane_a}" y2="{merge_y}" stroke="{a}" stroke-width="3"
  stroke-dasharray="{main_len}" stroke-dashoffset="{main_len}">
  <animate attributeName="stroke-dashoffset" from="{main_len}" to="0" begin=".4s" dur="2.6s" fill="freeze"/>
</line>
<path d="{branch_path}" fill="none" stroke="{ok}" stroke-width="3" stroke-dasharray="900" stroke-dashoffset="900">
  <animate attributeName="stroke-dashoffset" from="900" to="0" begin="1.4s" dur="2.6s" fill="freeze"/>
</path>
{out}
<g class="row" style="animation-delay:{0.5 + len(rows) * 0.16:.2f}s">
  <circle cx="{lane_a}" cy="{merge_y}" r="10" fill="{a}"/>
  <circle cx="{lane_a}" cy="{merge_y}" r="10" fill="none" stroke="{a}" stroke-width="2">
    <animate attributeName="r" values="10;20" dur="2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".6;0" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="180" y="{merge_y + 5}" font-family="{MONO}" font-size="14" fill="{i_}"><tspan fill="{a}" font-weight="700">HEAD</tspan> merge: business + technology, ready to ship</text>
</g>
"""
    desc = ("Education, newest first: " + "; ".join(f"{ti}, {su}, {d}" for d, ti, su in EDUCATION) +
            ". Certifications: " + "; ".join(f"{ti}, {su}{', ' + d if d else ''}" for d, ti, su in CERTS) + ".")
    return svg(W, H, body, "Education and certifications", desc, css)

for theme, pal in THEMES.items():
    for name, fn in [("header", header), ("highlights", highlights), ("pipeline", pipeline), ("stack", stack), ("learning", learning)]:
        with open(f"{OUT}/{name}-{theme}.svg", "w") as f:
            f.write(fn(pal))
print("ok")
