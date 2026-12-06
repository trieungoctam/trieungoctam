#!/usr/bin/env python3
"""Draw assets/banner-light.svg and assets/banner-dark.svg: the profile as a build log.

    python3 assets/make.py

Standard library only. Edit here, not in the SVG files. The lines appear one by one (CSS animation inside the
SVG, which GitHub renders); with reduced motion they show at once.
"""
from pathlib import Path
from xml.sax.saxutils import escape

MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"
THEMES = {
    "light": {"bg": "#f6f8fa", "win": "#ffffff", "bar": "#eef1f5", "frame": "#d0d7de", "ink": "#1f2328",
              "muted": "#59636e", "prompt": "#8250df", "step": "#0969da", "ok": "#1a7f37", "accent": "#bc4c00",
              "dots": ("#ff5f57", "#febc2e", "#28c840")},
    "dark": {"bg": "#0d1117", "win": "#0d1117", "bar": "#161b22", "frame": "#30363d", "ink": "#e6edf3",
             "muted": "#9198a1", "prompt": "#d2a8ff", "step": "#79c0ff", "ok": "#3fb950", "accent": "#ffa657",
             "dots": ("#ff5f57", "#febc2e", "#28c840")},
}

DOTS = 40  # the dotted leaders end in one column


def step(n, verb, what):
    pad = "." * max(3, DOTS - len(what))
    return [(f"  [{n}/5] ", "muted"), (f"{verb:<10}", "step"), (f"{what} ", "ink"), (pad, "muted"), (" ok", "ok")]


# Each line is a list of (text, colour) pieces.
LINES = [
    [("$ ", "prompt"), ("git clone https://github.com/trieungoctam/trieungoctam && cd trieungoctam", "ink")],
    [("$ ", "prompt"), ("make dynamite", "ink")],
    step(1, "resolve", "Triệu Tâm · Product @ BIVA · Hà Nội"),
    step(2, "discover", "the user problem, not the tech"),
    step(3, "build", "voice bots · agentic booking"),
    step(4, "verify", "fail-closed: never confirm a guess"),
    step(5, "ship", "real calls, measured by transcripts"),
    [("  ✓ build passed", "ok"), ("  ·  artifact: ", "muted"), ("dynamite", "accent"),
     (" (product builder · voice AI & agents)", "muted")],
]


def dynamite(t, boom):
    """A stick of dynamite whose fuse burns while the build runs, then goes off as SHIPPED."""
    o = []
    cx, top = 1090, 196
    fuse = f"M{cx + 72},104 C{cx + 60},150 {cx + 4},132 {cx},{top}"
    o.append(f'<path d="{fuse}" fill="none" stroke="{t["muted"]}" stroke-width="3" stroke-linecap="round"/>')
    o.append(f'<path class="m" d="{fuse}" fill="none" stroke="{t["win"]}" stroke-width="5" stroke-linecap="round" '
             f'stroke-dasharray="140" stroke-dashoffset="140">'
             f'<animate attributeName="stroke-dashoffset" from="140" to="0" begin="0.3s" dur="{boom - 0.3:.2f}s" '
             'fill="freeze"/></path>')
    for dx, h in ((-40, 0), (0, -6), (40, 0)):
        x = cx + dx - 19
        o.append(f'<rect x="{x}" y="{top + h}" width="38" height="{150 - h}" rx="9" fill="#e5484d"/>')
        o.append(f'<rect x="{x}" y="{top + h + 22}" width="38" height="9" fill="#b42330"/>')
        o.append(f'<rect x="{x}" y="{top + 116}" width="38" height="9" fill="#b42330"/>')
    o.append(f'<rect x="{cx - 64}" y="{top + 58}" width="128" height="40" rx="6" fill="#fff7e6" stroke="#b42330" '
             'stroke-width="2"/>')
    o.append(f'<text x="{cx}" y="{top + 85}" font-family="{MONO}" font-size="20" font-weight="800" fill="#b42330" '
             'text-anchor="middle">DYNAMITE</text>')
    # the spark exists only while the animation runs: hidden in static renderers and with reduced motion
    o.append(f'<circle class="m" r="7" fill="#ffd33d" opacity="0">'
             f'<set attributeName="opacity" to="1" begin="0.3s"/><set attributeName="opacity" to="0" begin="{boom:.2f}s"/>'
             f'<animateMotion path="{fuse}" begin="0.3s" dur="{boom - 0.3:.2f}s" fill="freeze"/>'
             f'<animate attributeName="r" values="5;9;5" dur="0.3s" begin="0.3s" repeatCount="{int((boom - 0.3) / 0.3)}"/>'
             '</circle>')
    star = []
    import math
    for k in range(24):
        r = 92 if k % 2 == 0 else 52
        a = math.pi * 2 * k / 24
        star.append(f"{cx + r * math.cos(a):.0f},{top + r * 0.62 * math.sin(a):.0f}")
    o.append(f'<g class="l" style="animation-delay:{boom:.2f}s">'
             f'<polygon points="{" ".join(star)}" fill="#ffd33d" stroke="#f0883e" stroke-width="3"/>'
             f'<text x="{cx}" y="{top + 8}" font-family="{MONO}" font-size="22" font-weight="800" fill="#b42330" '
             'text-anchor="middle">SHIPPED</text></g>')
    return o


def banner(theme):
    t = THEMES[theme]
    W, H = 1280, 420
    x0, y0, lh = 64, 112, 32
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         'aria-label="A terminal builds the profile: make dynamite resolves Triệu Tâm, Product at BIVA in Hà Nội, '
         'discovers the user problem, builds voice bots and agentic booking, verifies fail-closed so it never '
         'confirms a guess, ships to real calls measured by transcripts. Build passed: artifact dynamite, '
         'product builder for voice AI and agents.">']
    o.append("<style>"
             ".l{animation:in .35s ease-out both}"
             ".t0{clip-path:url(#t0)}.t1{clip-path:url(#t1)}"
             "@keyframes in{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}"
             ".c{animation:blink 1s steps(1) infinite}"
             "@keyframes blink{50%{opacity:0}}"
             "@media (prefers-reduced-motion: reduce){.l,.c{animation:none}.t0,.t1{clip-path:none}.m{display:none}}"
             "</style>")
    o.append(f'<rect width="{W}" height="{H}" rx="20" fill="{t["bg"]}"/>')
    o.append(f'<rect x="24" y="20" width="{W - 48}" height="{H - 40}" rx="14" fill="{t["win"]}" '
             f'stroke="{t["frame"]}"/>')
    o.append(f'<path d="M25,62 L25,34 Q25,21 38,21 L{W - 38},21 Q{W - 25},21 {W - 25},34 L{W - 25},62 Z" '
             f'fill="{t["bar"]}"/>')
    o.append(f'<line x1="24" y1="62" x2="{W - 24}" y2="62" stroke="{t["frame"]}"/>')
    for i, c in enumerate(t["dots"]):
        o.append(f'<circle cx="{52 + i * 22}" cy="41" r="7" fill="{c}"/>')
    o.append(f'<text x="{W / 2:.0f}" y="46" font-family="{MONO}" font-size="14" fill="{t["muted"]}" '
             'text-anchor="middle">dynamite@biva: ~/product</text>')

    # The two commands are typed: a clip that widens with the text. Static renderers ignore the animation and
    # show the whole line; the lines below fade in after the last command.
    delay, last, defs = 0.3, len(LINES) - 1, []
    for i in (0, 1):
        n = sum(len(s) for s, _ in LINES[i])
        full, typing = n * 11.6 + 8, max(0.5, n * 0.016)
        y = y0 + i * lh
        defs.append(f'<clipPath id="t{i}"><rect x="{x0}" y="{y - 22}" height="30" width="{full:.0f}">'
                    f'<animate attributeName="width" values="0;0;{full:.0f}" '
                    f'keyTimes="0;{delay / (delay + typing):.3f};1" dur="{delay + typing:.2f}s" fill="freeze"/>'
                    '</rect></clipPath>')
        delay += typing + 0.35
    o.append("<defs>" + "".join(defs) + "</defs>")
    for i, pieces in enumerate(LINES):
        y = y0 + i * lh + (10 if i >= 2 else 0) + (10 if i == last else 0)
        spans = ""
        for s, c in pieces:
            bold = ' font-weight="700"' if i == last and c in ("ok", "accent") else ""
            spans += f'<tspan fill="{t[c]}"{bold}>{escape(s)}</tspan>'
        if i < 2:
            o.append(f'<text class="t{i}" x="{x0}" y="{y}" font-family="{MONO}" font-size="19" '
                     f'xml:space="preserve">{spans}</text>')
            continue
        o.append(f'<text class="l" style="animation-delay:{delay:.2f}s" x="{x0}" y="{y}" font-family="{MONO}" '
                 f'font-size="19" xml:space="preserve">{spans}</text>')
        delay += 0.45
    y = y0 + len(LINES) * lh + 30
    o.append(f'<g class="l" style="animation-delay:{delay:.2f}s">'
             f'<text x="{x0}" y="{y}" font-family="{MONO}" font-size="19" fill="{t["prompt"]}">$</text>'
             f'<rect class="c" x="{x0 + 22}" y="{y - 17}" width="11" height="21" fill="{t["ink"]}"/></g>')
    o += dynamite(t, delay)
    o.append("</svg>")
    return "\n".join(o) + "\n"


MOBILE = [
    [("$ ", "prompt"), ("make dynamite", "ink")],
    [("✓ ", "ok"), ("resolve   ", "step"), ("Triệu Tâm · BIVA", "ink")],
    [("✓ ", "ok"), ("discover  ", "step"), ("user problem", "ink")],
    [("✓ ", "ok"), ("build     ", "step"), ("voice bots", "ink")],
    [("✓ ", "ok"), ("verify    ", "step"), ("fail-closed", "ink")],
    [("✓ ", "ok"), ("ship      ", "step"), ("real calls", "ink")],
    [("build passed", "ok")],
    [("artifact: ", "muted"), ("dynamite", "accent")],
    [("product builder · voice AI", "muted")],
]


def banner_mobile(theme):
    """A tall, short-line version for narrow screens: the same build, about three times larger there."""
    t = THEMES[theme]
    W, H, x0, size = 600, 540, 44, 24
    ys = [104, 156, 196, 236, 276, 316, 372, 408, 444]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         'aria-label="make dynamite: resolve Triệu Tâm at BIVA, discover the user problem, build voice bots, verify '
         'fail-closed, ship to real calls. Build passed: dynamite, product builder for voice AI.">']
    o.append("<style>"
             ".l{animation:in .35s ease-out both}"
             "@keyframes in{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}"
             ".c{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
             "@media (prefers-reduced-motion: reduce){.l,.c{animation:none}.m{display:none}}"
             "</style>")
    o.append(f'<rect width="{W}" height="{H}" rx="20" fill="{t["bg"]}"/>')
    o.append(f'<rect x="16" y="16" width="{W - 32}" height="{H - 32}" rx="16" fill="{t["win"]}" stroke="{t["frame"]}"/>')
    o.append(f'<path d="M17,58 L17,32 Q17,17 32,17 L{W - 32},17 Q{W - 17},17 {W - 17},32 L{W - 17},58 Z" '
             f'fill="{t["bar"]}"/>')
    o.append(f'<line x1="16" y1="58" x2="{W - 16}" y2="58" stroke="{t["frame"]}"/>')
    for i, c in enumerate(t["dots"]):
        o.append(f'<circle cx="{44 + i * 24}" cy="37" r="8" fill="{c}"/>')
    delay = 0.3
    for i, (pieces, y) in enumerate(zip(MOBILE, ys)):
        assert sum(len(s) for s, _ in pieces) <= 28, pieces  # stays left of the dynamite
        spans = ""
        for s, c in pieces:
            bold = ' font-weight="700"' if i >= 6 and c in ("ok", "accent") else ""
            spans += f'<tspan fill="{t[c]}"{bold}>{escape(s)}</tspan>'
        o.append(f'<text class="l" style="animation-delay:{delay:.2f}s" x="{x0}" y="{y}" font-family="{MONO}" '
                 f'font-size="{size}" xml:space="preserve">{spans}</text>')
        delay += 0.6 if i == 0 else 0.4
    o.append(f'<g class="l" style="animation-delay:{delay:.2f}s">'
             f'<text x="{x0}" y="490" font-family="{MONO}" font-size="{size}" fill="{t["prompt"]}">$</text>'
             f'<rect class="c" x="{x0 + 26}" y="469" width="13" height="26" fill="{t["ink"]}"/></g>')
    o.append('<g transform="translate(-196,124) scale(0.65)">')
    o += dynamite(t, delay)
    o.append("</g></svg>")
    return "\n".join(o) + "\n"


# ---------------------------------------------------------------------------------------------------------------
# More commands in the same terminal: make deps (the toolchain) and make contact.

STYLE = ("<style>.l{animation:in .35s ease-out both}"
         "@keyframes in{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}"
         "@media (prefers-reduced-motion: reduce){.l{animation:none}}</style>")

# (group, tools, what they are for)
DEPS = [
    ("languages", ["Python", "TypeScript", "JavaScript", "C++"], "what I write in"),
    ("backend", ["NestJS", "FastAPI"], "API frameworks"),
    ("agents & retrieval", ["LangChain", "LlamaIndex"], "agent and RAG frameworks"),
    ("models", ["OpenAI", "Claude", "Gemini"], "model providers"),
]


def window(t, W, H, title, label):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{escape(label)}">', STYLE,
         f'<rect width="{W}" height="{H}" rx="20" fill="{t["bg"]}"/>',
         f'<rect x="16" y="16" width="{W - 32}" height="{H - 32}" rx="14" fill="{t["win"]}" stroke="{t["frame"]}"/>',
         f'<path d="M17,58 L17,30 Q17,17 30,17 L{W - 30},17 Q{W - 17},17 {W - 17},30 L{W - 17},58 Z" '
         f'fill="{t["bar"]}"/>',
         f'<line x1="16" y1="58" x2="{W - 16}" y2="58" stroke="{t["frame"]}"/>']
    for i, c in enumerate(t["dots"]):
        o.append(f'<circle cx="{44 + i * 22}" cy="37" r="7" fill="{c}"/>')
    o.append(f'<text x="{W / 2:.0f}" y="42" font-family="{MONO}" font-size="14" fill="{t["muted"]}" '
             f'text-anchor="middle">{escape(title)}</text>')
    return o


def rows(t, lines, x0, y0, lh, size, max_chars):
    """Lines of (text, colour) pieces, fading in one by one; fully visible where animation does not run."""
    o = []
    for i, pieces in enumerate(lines):
        n = sum(len(s) for s, _ in pieces)
        assert n <= max_chars, f"line too long ({n} > {max_chars}): {pieces}"
        if not pieces:
            continue
        bold = ' font-weight="700"'
        spans = "".join(f'<tspan fill="{t[c]}"{bold if c == "accent" else ""}>{escape(s)}</tspan>'
                        for s, c in pieces)
        o.append(f'<text class="l" style="animation-delay:{0.2 + i * 0.12:.2f}s" x="{x0}" y="{y0 + i * lh}" '
                 f'font-family="{MONO}" font-size="{size}" xml:space="preserve">{spans}</text>')
    return o


def deps_lines(comments):
    out = [[("$ ", "prompt"), ("make deps", "ink")], [("dynamite@product", "accent")]]
    for g, (group, tools, why) in enumerate(DEPS):
        last_group = g == len(DEPS) - 1
        out.append([("└─┬ " if last_group else "├─┬ ", "muted"), (group, "step")])
        leaves = [" · ".join(tools)] if comments else [" · ".join(tools[i:i + 2]) for i in range(0, len(tools), 2)]
        for k, leaf in enumerate(leaves):
            stem = "  " if last_group else "│ "
            branch = "└── " if k == len(leaves) - 1 else "├── "
            line = [(stem + branch, "muted"), (leaf, "ink")]
            if comments and k == len(leaves) - 1:
                line.append((" " * (40 - len(leaf)) + "# " + why, "muted"))
            out.append(line)
    count = sum(len(tools) for _, tools, _ in DEPS)
    out.append([])
    out.append([("✓ ", "ok"), (f"{count} dependencies resolved", "ok")])
    return out


def toolchain(theme, mobile=False):
    t = THEMES[theme]
    lines = deps_lines(comments=not mobile)
    label = "make deps: " + "; ".join(f"{g}: {', '.join(tools)}" for g, tools, _ in DEPS) + "."
    if mobile:
        W, size, lh, max_chars = 600, 24, 36, 32
    else:
        W, size, lh, max_chars = 1280, 23, 33, 80
    H = 92 + len(lines) * lh
    o = window(t, W, H, "dynamite@biva: ~/product", label)
    o += rows(t, lines, 44, 100, lh, size, max_chars)
    o.append("</svg>")
    return "\n".join(o) + "\n"


def contact(theme, mobile=False):
    t = THEMES[theme]
    label = ("make contact: open to AI product roles, voice AI, and turning agent demos into products with real "
             "users. Reach me on LinkedIn: linkedin.com/in/trieungoctam.")
    last = ([("  → ", "muted"), ("turning agent demos into", "ink")], [("    ", "muted"), ("products with real users", "ink")]) \
        if mobile else ([("  → ", "muted"), ("turning agent demos into products with real users", "ink")],)
    lines = [[("$ ", "prompt"), ("make contact", "ink")], [],
             [("open to conversations about", "step")],
             [("  → ", "muted"), ("AI product roles", "ink")],
             [("  → ", "muted"), ("voice AI", "ink")],
             *last,
             *([[("reach", "step")], [("  → ", "muted"), ("linkedin.com/in/trieungoctam", "ink")]] if mobile
               else [[("reach ", "step"), ("linkedin.com/in/trieungoctam", "ink")]])]
    if mobile:
        W, size, lh, max_chars = 600, 24, 38, 32
    else:
        W, size, lh, max_chars = 1280, 22, 36, 80
    H = 92 + len(lines) * lh + (96 if mobile else 20)
    o = window(t, W, H, "dynamite@biva: ~/product", label)
    o += rows(t, lines, 44, 100, lh, size, max_chars)
    # a button-like pill: the whole image links to LinkedIn in the README
    bw, bh = 260, 50
    bx = 44 if mobile else W - 44 - bw
    by = H - 40 - bh if mobile else 100 + (len(lines) - 1) * lh - 34
    o.append(f'<g class="l" style="animation-delay:{0.2 + len(lines) * 0.12:.2f}s">'
             f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{bh / 2:.0f}" fill="#0a66c2"/>'
             f'<text x="{bx + bw / 2:.0f}" y="{by + 32}" font-family="{MONO}" font-size="19" font-weight="700" '
             'fill="#ffffff" text-anchor="middle">connect on LinkedIn ↗</text></g>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


# ---------------------------------------------------------------------------------------------------------------
# make history: the GitHub contribution calendar in the same terminal and palette.
# Data: assets/contributions.json, refreshed by `python3 assets/make.py --fetch` (GitHub GraphQL; the token
# comes from GITHUB_TOKEN, or from `gh auth token` on a laptop). A daily workflow runs it.

USER = "trieungoctam"
LEVELS = {"light": ["#ebeef1", "#aceebb", "#4ac26b", "#2da44e", "#116329"],
          "dark": ["#1c222b", "#033a16", "#196c2e", "#2ea043", "#56d364"]}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fetch_contributions(path):
    import json
    import os
    import subprocess
    import urllib.request
    token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    query = ('query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{'
             'totalContributions weeks{contributionDays{date contributionCount}}}}}}')
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    path.write_text(json.dumps({"weeks": weeks}, separators=(",", ":")) + "\n", encoding="utf-8")


def load_weeks(path):
    import json
    return json.loads(path.read_text(encoding="utf-8"))["weeks"]


def stats(weeks):
    """Total, active days, and the busiest calendar month as 'May 2026'."""
    days = [(d, c) for w in weeks for d, c in w]
    total, active = sum(c for _, c in days), sum(1 for _, c in days if c)
    months = {}
    for d, c in days:
        months[d[:7]] = months.get(d[:7], 0) + c
    if not total:
        return total, active, None
    top = max(months, key=months.get)
    return total, active, f"{MONTHS[int(top[5:7]) - 1]} {top[:4]}"


def level(count, cuts):
    return 0 if count == 0 else 1 + sum(count > c for c in cuts)


def history(theme, weeks, mobile=False):
    t, colors = THEMES[theme], LEVELS[theme]
    total, active, busiest = stats(weeks)
    nonzero = sorted(c for w in weeks for _, c in w if c)
    cuts = [nonzero[len(nonzero) * k // 4] for k in (1, 2, 3)] if nonzero else [1, 2, 3]
    shown = weeks[-24:] if mobile else weeks
    if mobile:
        W, cell, gap, size = 600, 16, 4, 22
        summary = [[("✓ ", "ok"), (f"{total} contributions", "ok")],
                   [("  ", "muted"), (f"{active} active days", "ink")],
                   *([[("  ", "muted"), (f"busiest: {busiest}", "ink")]] if busiest else [])]
        note = "last 24 weeks shown · totals for the year"
    else:
        W, cell, gap, size = 1280, 17, 4, 21
        summary = [[("✓ ", "ok"), (f"{total} contributions in the last year", "ok"),
                    (f" · {active} active days" + (f" · busiest {busiest}" if busiest else ""), "muted")]]
        note = ""
    step_ = cell + gap
    gx, gy = (44 + 44, 150)
    grid_h = 7 * step_
    H = gy + grid_h + 40 + len(summary) * 34 + (40 if note else 10) + 30
    label = (f"make history: {total} contributions in the last year, {active} active days"
             + (f", busiest month {busiest}" if busiest else "") + ", drawn as a contribution calendar.")
    o = window(t, W, H, "dynamite@biva: ~/product", label)
    o += rows(t, [[("$ ", "prompt"), ("make history", "ink")]], 44, 100, 34, size, 40)
    # month labels where a month starts
    last_month = None
    for i, week in enumerate(shown):
        month = int(week[0][0][5:7])
        if month != last_month and gx + i * step_ + 26 <= W - 18:  # label whenever it fits in the frame
            if last_month is not None or week[0][0][8:10] <= "07":
                o.append(f'<text x="{gx + i * step_}" y="{gy - 10}" font-family="{MONO}" font-size="13" '
                         f'fill="{t["muted"]}">{MONTHS[month - 1]}</text>')
        last_month = month
    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        o.append(f'<text x="44" y="{gy + r * step_ + cell - 3}" font-family="{MONO}" font-size="13" '
                 f'fill="{t["muted"]}">{name}</text>')
    # one column per week; columns light up left to right like a build sweeping through the year
    from datetime import date as Date
    for i, week in enumerate(shown):
        cells = []
        for date, count in week:
            dow = (Date.fromisoformat(date).weekday() + 1) % 7  # rows start on Sunday, like GitHub
            cells.append(f'<rect x="{gx + i * step_}" y="{gy + dow * step_}" width="{cell}" height="{cell}" '
                         f'rx="3" fill="{colors[level(count, cuts)]}"><title>{date}: {count}</title></rect>')
        o.append(f'<g class="l" style="animation-delay:{0.3 + i * (0.6 if mobile else 0.3) / 10:.2f}s">'
                 + "".join(cells) + "</g>")
    # legend
    lx = gx + len(shown) * step_ - 5 * step_ - (60 if not mobile else 50)
    ly = gy + grid_h + 20
    o.append(f'<text x="{lx - 44}" y="{ly + 13}" font-family="{MONO}" font-size="13" fill="{t["muted"]}">less</text>')
    for k, c in enumerate(colors):
        o.append(f'<rect x="{lx + k * step_}" y="{ly}" width="{cell}" height="{cell}" rx="3" fill="{c}"/>')
    o.append(f'<text x="{lx + 5 * step_ + 6}" y="{ly + 13}" font-family="{MONO}" font-size="13" '
             f'fill="{t["muted"]}">more</text>')
    sy = ly + 60
    o += rows(t, summary, 44, sy, 34, size, 90 if not mobile else 32)
    if note:
        o.append(f'<text x="44" y="{sy + len(summary) * 34 + 4}" font-family="{MONO}" font-size="14" '
                 f'fill="{t["muted"]}">{note}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def main():
    import sys
    here = Path(__file__).resolve().parent
    data = here / "contributions.json"
    if "--fetch" in sys.argv:
        fetch_contributions(data)
        print("fetched assets/contributions.json")
    weeks = load_weeks(data)
    for theme in THEMES:
        for name, svg in {f"history-{theme}.svg": history(theme, weeks),
                          f"history-mobile-{theme}.svg": history(theme, weeks, True)}.items():
            (here / name).write_text(svg, encoding="utf-8")
            print(f"wrote assets/{name}")
    if "--history-only" in sys.argv:
        return
    for theme in THEMES:
        files = {f"banner-{theme}.svg": banner(theme), f"banner-mobile-{theme}.svg": banner_mobile(theme),
                 f"toolchain-{theme}.svg": toolchain(theme), f"toolchain-mobile-{theme}.svg": toolchain(theme, True),
                 f"contact-{theme}.svg": contact(theme), f"contact-mobile-{theme}.svg": contact(theme, True)}
        for name, svg in files.items():
            (here / name).write_text(svg, encoding="utf-8")
            print(f"wrote assets/{name}")


if __name__ == "__main__":
    main()
