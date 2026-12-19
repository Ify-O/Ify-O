"""Generate the animated SVGs for the GitHub profile README (light + dark).

Usage: python3 -I gh_svgs.py <output-dir>
Every SVG is self-contained: no scripts, no external fonts or images,
so GitHub shows it as an image. Motion uses SMIL and CSS; CSS motion
switches off under prefers-reduced-motion.
"""
import math
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]

THEMES = {
    "light": dict(
        bg="#FFFDF9", ink="#1C1C1C", muted="#5C5650", accent="#B8431C",
        pine="#14463F", pine_soft="rgba(20,70,63,0.09)", peach="#F6E1D3",
        border="#E6DED3", dot="#E9E1D6", blob="#14463F", on_blob="#FFFDF9",
        thread="rgba(28,28,28,0.28)",
    ),
    "dark": dict(
        bg="#0F1513", ink="#F3EDE4", muted="#A9A39A", accent="#E57A47",
        pine="#4FB3A0", pine_soft="rgba(79,179,160,0.12)", peach="#2B211C",
        border="#26302C", dot="#1C2522", blob="#1E5A50", on_blob="#F3EDE4",
        thread="rgba(243,237,228,0.30)",
    ),
}

SERIF = "Georgia, 'Times New Roman', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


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


def blob_path(cx, cy, radii):
    """Smooth closed blob through 6 points; same command structure for morphing."""
    n = len(radii)
    pts = []
    for i, r in enumerate(radii):
        a = 2 * math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    k = 0.55 * 4 / n * 1.5  # tangent length factor
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1 = pts[i], pts[(i + 1) % n]
        pm, p2 = pts[i - 1], pts[(i + 2) % n]
        c1 = (p0[0] + (p1[0] - pm[0]) * k / 2, p0[1] + (p1[1] - pm[1]) * k / 2)
        c2 = (p1[0] - (p2[0] - p0[0]) * k / 2, p1[1] - (p2[1] - p0[1]) * k / 2)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}"
    return d + " Z"


# ---------------------------------------------------------------- header

PHRASES = [
    "AI agents that do real work.",
    "campaigns that grow revenue.",
    "workflows that run themselves.",
    "sales pipelines that connect.",
    "data you can act on.",
    "solutions that launch fast and scale.",
]


def header(t):
    W, H = 1200, 430
    x0 = 80
    size = 25
    cw = size * 0.602  # monospace advance
    slot, start, typ, hold, dele = 4.6, 0.3, 1.5, 3.4, 3.9
    cycle = slot * len(PHRASES)
    ty = 352

    def kt(v):
        return f"{v / cycle:.4f}"

    phrases = []
    caret_x_vals, caret_times = [x0], [0.0]
    for i, p in enumerate(PHRASES):
        s = i * slot
        w = len(p) * cw + 2
        times = [0, s + start, s + start + typ, s + hold, s + dele, cycle]
        vals = [0, 0, w, w, 0, 0]
        if i == 0:
            times, vals = times[1:], vals[1:]
            times[0], vals[0] = 0, 0
            times.insert(1, start)
            vals.insert(1, 0)
        phrases.append(f'''
  <clipPath id="c{i}"><rect x="{x0}" y="{ty - 30}" height="42" width="0">
    <animate attributeName="width" dur="{cycle}s" repeatCount="indefinite"
      values="{';'.join(f'{v:.1f}' for v in vals)}" keyTimes="{';'.join(kt(x) for x in times)}"/>
  </rect></clipPath>
  <text clip-path="url(#c{i})" x="{x0}" y="{ty}" font-family="{MONO}" font-size="{size}" font-weight="700" fill="{t['accent']}">{escape(p)}</text>''')
        for tt, v in [(s + start, 0), (s + start + typ, w), (s + hold, w), (s + dele, 0)]:
            caret_times.append(tt)
            caret_x_vals.append(x0 + v + 3)
    caret_times.append(cycle)
    caret_x_vals.append(x0 + 3)

    blob_a = blob_path(930, 215, [128, 146, 120, 140, 128, 148])
    blob_b = blob_path(930, 215, [145, 124, 143, 120, 150, 128])
    blob_c = blob_path(930, 215, [135, 143, 130, 150, 120, 138])

    orbit_items = ["AI", "Ads", "CRM", "Data", "Web", "Cloud"]
    orbit = ""
    for i, label in enumerate(orbit_items):
        a = 2 * math.pi * i / len(orbit_items)
        ox, oy = 930 + 178 * math.cos(a), 215 + 178 * math.sin(a)
        wpill = 16 + len(label) * 8.5
        orbit += f'''
    <g transform="translate({ox:.1f},{oy:.1f})">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="-360" dur="48s" repeatCount="indefinite"/>
        <rect x="{-wpill / 2:.1f}" y="-14" width="{wpill:.1f}" height="28" rx="14" fill="{t['bg']}" stroke="{t['accent'] if i % 2 == 0 else t['pine']}" stroke-width="1.5"/>
        <text x="0" y="5" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="{t['ink']}">{label}</text>
      </g>
    </g>'''

    css = f"""
.fade {{ opacity: 0; animation: fadeUp 0.9s cubic-bezier(.2,.7,.2,1) forwards; }}
.d1 {{ animation-delay: .1s }} .d2 {{ animation-delay: .25s }} .d3 {{ animation-delay: .4s }}
.d4 {{ animation-delay: .55s }} .d5 {{ animation-delay: .7s }}
@keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(14px) }} to {{ opacity: 1; transform: none }} }}
.blink {{ animation: blink 1s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0 }} }}
"""
    body = f'''
<defs>
  <pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.3" fill="{t['dot']}"/>
  </pattern>
</defs>
<rect width="{W}" height="{H}" fill="{t['bg']}"/>
<rect width="{W}" height="{H}" fill="url(#grid)"/>
<rect width="{W}" height="5" fill="{t['accent']}"/>

<g class="fade d1">
  <rect x="{x0}" y="96" width="34" height="2" fill="{t['accent']}"/>
  <text x="{x0 + 46}" y="102" font-family="{SANS}" font-size="14" font-weight="700" letter-spacing="4" fill="{t['accent']}">HELLO, I'M</text>
</g>
<text class="fade d2" x="{x0 - 4}" y="196" font-family="{SERIF}" font-style="italic" font-size="86" fill="{t['ink']}">Ifeoma Osegbo</text>
<text class="fade d3" x="{x0}" y="242" font-family="{SANS}" font-size="13.5" font-weight="700" letter-spacing="3" fill="{t['muted']}">AI &amp; AUTOMATION  ·  <tspan fill="{t['pine']}">PAID MEDIA</tspan>  ·  WEB &amp; CLOUD</text>
<g class="fade d4">
  <text x="{x0}" y="306" font-family="{MONO}" font-size="19" fill="{t['muted']}"><tspan fill="{t['pine']}">~/ifeoma</tspan> $ I turn business problems into</text>
  {''.join(phrases)}
  <rect class="blink" x="{x0}" y="{ty - 22}" width="3" height="28" fill="{t['ink']}">
    <animate attributeName="x" dur="{cycle}s" repeatCount="indefinite"
      values="{';'.join(f'{v:.1f}' for v in caret_x_vals)}" keyTimes="{';'.join(kt(x) for x in caret_times)}"/>
  </rect>
</g>

<g class="fade d5">
  <path d="{blob_a}" fill="{t['blob']}">
    <animate attributeName="d" dur="14s" repeatCount="indefinite" values="{blob_a};{blob_b};{blob_c};{blob_a}" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1"/>
  </path>
  <circle cx="930" cy="215" r="178" fill="none" stroke="{t['accent']}" stroke-width="1.4" stroke-dasharray="3 9" opacity=".8">
    <animateTransform attributeName="transform" type="rotate" from="0 930 215" to="360 930 215" dur="60s" repeatCount="indefinite"/>
  </circle>
  <circle cx="1040" cy="92" r="32" fill="{t['accent']}">
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -12;0 0" dur="6s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
  </circle>
  <text x="930" y="238" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="76" fill="{t['on_blob']}">IO</text>
  <g>
    <animateTransform attributeName="transform" type="rotate" from="0 930 215" to="360 930 215" dur="48s" repeatCount="indefinite"/>
    {orbit}
  </g>
</g>
'''
    return svg(W, H, body, "Ifeoma Osegbo: AI, Paid Media, Web and Cloud",
               "I turn business problems into AI agents that do real work, campaigns that grow revenue, "
               "workflows that run themselves, sales pipelines that connect, data you can act on, "
               "and solutions that launch fast and scale.", css)


# ---------------------------------------------------------------- now / proof points

PROOF = [
    ("8+ yrs", "Sales, business development", "and client relationships"),
    ("2+ yrs", "Paid media across", "Google, Meta and TikTok"),
    ("AWS", "Certified Cloud Practitioner", "and trained software developer"),
    ("Master's", "in Management,", "Magna Cum Laude"),
]


def now(t):
    W, H = 1200, 270
    cards = ""
    for i, (v, l1, l2) in enumerate(PROOF):
        x = 80 + i * 266
        fill = t["peach"] if i % 2 == 0 else t["pine_soft"]
        line = t["accent"] if i % 2 == 0 else t["pine"]
        per = 2 * (246 + 140)
        cards += f'''
  <g class="card" style="animation-delay:{0.15 + i * 0.15:.2f}s">
    <rect x="{x}" y="96" width="246" height="140" rx="8" fill="{fill}"/>
    <rect x="{x}" y="96" width="246" height="140" rx="8" fill="none" stroke="{line}" stroke-width="1.5"
      stroke-dasharray="{per}" stroke-dashoffset="{per}">
      <animate attributeName="stroke-dashoffset" from="{per}" to="0" dur="1.6s" begin="{0.3 + i * 0.2:.1f}s" fill="freeze"/>
    </rect>
    <rect x="{x}" y="96" width="4" height="140" fill="{line}"/>
    <text x="{x + 24}" y="150" font-family="{SERIF}" font-style="italic" font-size="40" fill="{t['ink']}">{escape(v)}</text>
    <text x="{x + 24}" y="186" font-family="{SANS}" font-size="14" fill="{t['muted']}">{escape(l1)}</text>
    <text x="{x + 24}" y="206" font-family="{SANS}" font-size="14" fill="{t['muted']}">{escape(l2)}</text>
  </g>'''
    css = """
.card { opacity: 0; animation: rise .8s cubic-bezier(.2,.7,.2,1) forwards; }
@keyframes rise { from { opacity: 0; transform: translateY(16px) } to { opacity: 1; transform: none } }
.pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2s ease-out infinite; }
@keyframes pulse { from { transform: scale(1); opacity: .7 } to { transform: scale(3); opacity: 0 } }
"""
    body = f'''
<rect width="{W}" height="{H}" fill="{t['bg']}"/>
<circle cx="88" cy="46" r="5" fill="{t['pine']}"/>
<circle class="pulse" cx="88" cy="46" r="5" fill="{t['pine']}"/>
<text x="104" y="51" font-family="{SANS}" font-size="13" font-weight="700" letter-spacing="3" fill="{t['pine']}">NOW</text>
<text x="160" y="52" font-family="{SERIF}" font-size="22" fill="{t['ink']}">High-Value Account Manager, Google Ads <tspan fill="{t['muted']}" font-family="{SANS}" font-size="15">·  TP  ·  UK &amp; Ireland</tspan></text>
{cards}
'''
    return svg(W, H, body, "Now and highlights",
               "Now: High-Value Account Manager, Google Ads, TP, UK and Ireland. "
               "8+ years in sales, business development and client relationships. "
               "2+ years in paid media across Google, Meta and TikTok. "
               "AWS Certified Cloud Practitioner and trained software developer. "
               "Master's in Management, Magna Cum Laude.", css)


# ---------------------------------------------------------------- how I work

STEPS = [
    ("01", "Listen", "the business problem,", "like an account manager"),
    ("02", "Plan", "the strategy and the numbers,", "like a founder"),
    ("03", "Build", "in Python, JavaScript,", "React, Node and SQL"),
    ("04", "Automate", "with Claude, MCP and", "agents, human in the loop"),
    ("05", "Scale", "on AWS, Vercel, Supabase", "and Docker"),
]


def workflow(t):
    W, H = 1200, 300
    xs = [140 + i * 230 for i in range(5)]
    y = 110
    path = f"M{xs[0]},{y} " + " ".join(
        f"C{xs[i] + 80},{y - 46 if i % 2 == 0 else y + 46} {xs[i + 1] - 80},{y - 46 if i % 2 == 0 else y + 46} {xs[i + 1]},{y}"
        for i in range(4))
    nodes = ""
    for i, (num, title, c1, c2) in enumerate(STEPS):
        x = xs[i]
        col = t["accent"] if i in (0, 3) else t["pine"] if i in (1, 4) else t["ink"]
        nodes += f'''
  <circle cx="{x}" cy="{y}" r="36" fill="none" stroke="{col}" stroke-width="1.5" opacity=".5">
    <animate attributeName="r" values="36;50;36" dur="4s" begin="{i * 0.8:.1f}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".5;0;.5" dur="4s" begin="{i * 0.8:.1f}s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{x}" cy="{y}" r="34" fill="{t['bg']}" stroke="{col}" stroke-width="2"/>
  <text x="{x}" y="{y + 7}" text-anchor="middle" font-family="{MONO}" font-size="19" font-weight="700" fill="{col}">{num}</text>
  <text x="{x}" y="{y + 82}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="26" fill="{t['ink']}">{title}</text>
  <text x="{x}" y="{y + 110}" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{t['muted']}">{escape(c1)}</text>
  <text x="{x}" y="{y + 129}" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{t['muted']}">{escape(c2)}</text>'''
    dots = ""
    for i, col in enumerate([t["accent"], t["pine"], t["accent"]]):
        dots += f'''
  <circle r="6" fill="{col}">
    <animateMotion dur="7s" begin="{i * 2.33:.2f}s" repeatCount="indefinite" path="{path}" calcMode="spline" keyPoints="0;1" keyTimes="0;1" keySplines=".4 0 .6 1"/>
  </circle>'''
    body = f'''
<rect width="{W}" height="{H}" fill="{t['bg']}"/>
<path d="{path}" fill="none" stroke="{t['border']}" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/>
{dots}
{nodes}
'''
    return svg(W, H, body, "How I work",
               "Listen to the business problem like an account manager, plan the strategy like a founder, "
               "build in Python, JavaScript, React, Node and SQL, automate with Claude, MCP and agents with a human "
               "in the loop, and scale on AWS, Vercel, Supabase and Docker.")


# ---------------------------------------------------------------- stack

ROW_A = [("Claude", "a"), ("Gemini", "a"), ("Anthropic API", "a"), ("MCP", "a"), ("AI agents", "a"),
         ("Google Ads", "m"), ("GA4", "m"), ("Tag Manager", "m"), ("Meta Ads", "m"), ("TikTok Ads", "m"),
         ("Sales CRM", "m"), ("Salesforce", "m"), ("Apollo.io", "m"), ("Airtable", "m"), ("Notion", "m"),
         ("Slack", "m"), ("Google Sheets", "m")]
ROW_B = [("Python", "d"), ("FastAPI", "d"), ("PostgreSQL", "d"), ("SQL", "d"), ("JavaScript", "d"),
         ("TypeScript", "d"), ("React", "d"), ("Node.js", "d"), ("Express", "d"), ("HTML & CSS", "d"),
         ("Docker", "c"), ("AWS", "c"), ("CloudFormation", "c"), ("Vercel", "c"), ("Supabase", "c"),
         ("Netlify", "c"), ("Git & GitHub", "d"), ("Bash", "d"), ("Vitest", "d"), ("Jupyter", "d")]


def stack(t):
    W, H = 1200, 300
    colors = {"a": t["accent"], "m": t["pine"], "d": t["ink"], "c": t["accent"]}
    threads = [18, 52, 30, 66, 40]

    def row(items, y_top, reverse, idx):
        x = 0
        out = ""
        for j, (name, kind) in enumerate(items):
            tw = len(name) * 8.6 + 26
            cx = x + tw / 2
            th = threads[j % 5]
            dur = [2.9, 3.8, 3.3][j % 3]
            delay = -[0.8, 2.1, 1.4][j % 3]
            out += f'''
    <g class="swing" style="animation-duration:{dur}s;animation-delay:{delay}s">
      <line x1="{cx:.1f}" y1="{y_top}" x2="{cx:.1f}" y2="{y_top + th}" stroke="{t['thread']}" stroke-width="1"/>
      <circle cx="{cx:.1f}" cy="{y_top + th + 8}" r="5" fill="{colors[kind]}"/>
      <text x="{cx:.1f}" y="{y_top + th + 34}" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="{t['ink']}">{escape(name)}</text>
    </g>'''
            x += tw + 34
        width = x
        frm, to = (f"{-width:.0f} 0", "0 0") if reverse else ("0 0", f"{-width:.0f} 0")
        return f'''
  <g>
    <animateTransform attributeName="transform" type="translate" from="{frm}" to="{to}" dur="{width / 28:.0f}s" repeatCount="indefinite"/>
    <g>{out}</g>
    <g transform="translate({width:.0f},0)">{out}</g>
  </g>'''

    css = """
.swing { transform-box: fill-box; transform-origin: 50% 0; animation: swing 3.4s ease-in-out infinite alternate; }
@keyframes swing { from { transform: rotate(-6deg) } to { transform: rotate(6deg) } }
"""
    body = f'''
<defs>
  <linearGradient id="fade" x1="0" x2="1">
    <stop offset="0" stop-color="{t['bg']}" stop-opacity="1"/>
    <stop offset=".08" stop-color="{t['bg']}" stop-opacity="0"/>
    <stop offset=".92" stop-color="{t['bg']}" stop-opacity="0"/>
    <stop offset="1" stop-color="{t['bg']}" stop-opacity="1"/>
  </linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="{t['bg']}"/>
<line x1="0" y1="20" x2="{W}" y2="20" stroke="{t['border']}"/>
<line x1="0" y1="160" x2="{W}" y2="160" stroke="{t['border']}"/>
{row(ROW_A, 20, False, 0)}
{row(ROW_B, 160, True, 1)}
<rect width="{W}" height="{H}" fill="url(#fade)"/>
'''
    names = ", ".join(n for n, _ in ROW_A + ROW_B)
    return svg(W, H, body, "The stack", "Tools I work with: " + names + ".", css)


for theme, pal in THEMES.items():
    for name, fn in [("header", header), ("now", now), ("workflow", workflow), ("stack", stack)]:
        with open(f"{OUT}/{name}-{theme}.svg", "w") as f:
            f.write(fn(pal))
print("ok")
