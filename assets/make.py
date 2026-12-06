#!/usr/bin/env python3
"""Draw every picture of the profile README, in light, dark and mobile (< 600 px) variants.

    python3 assets/make.py                    all pictures
    python3 assets/make.py --fetch            refresh assets/contributions.json first (GitHub GraphQL)
    python3 assets/make.py --history-only     only the shipping-cadence pictures (the daily workflow)

Standard library only. Edit here, not in the SVG files. The look is a product page: cards, one accent colour,
system sans-serif. Parts fade in one after another; with reduced motion, or where SVG animation does not run,
the finished picture shows at once.
"""
import json
import os
import subprocess
import sys
import urllib.request
from datetime import date as Date
from pathlib import Path
from xml.sax.saxutils import escape

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
THEMES = {
    "light": {"card": "#ffffff", "soft": "#f6f7f9", "line": "#e4e7ec", "ink": "#111827", "muted": "#4b5563",
              "faint": "#6b7280", "accent": "#4f46e5", "accent_soft": "#eef2ff", "green": "#15803d",
              "green_soft": "#dcfce7", "warm": "#b45309", "warm_soft": "#fef3c7", "on_accent": "#ffffff",
              "levels": ["#eef0f4", "#6b72eb", "#5b5fe0", "#4338ca", "#2e2694"]},
    "dark": {"card": "#0d1117", "soft": "#161b22", "line": "#30363d", "ink": "#e6edf3", "muted": "#b1bac4",
             "faint": "#8b949e", "accent": "#a5b4fc", "accent_soft": "#1e1b4b", "green": "#4ade80",
             "green_soft": "#052e16", "warm": "#fbbf24", "warm_soft": "#3b2a06", "on_accent": "#ffffff",
             "levels": ["#1c2128", "#6366f1", "#818cf8", "#a5b4fc", "#c7d2fe"]},
}
DESK = 960  # desktop canvas: GitHub shows a README about 830 px wide, so text stays readable
BUTTON = "#4f46e5"  # filled buttons and bot bubbles keep one indigo in both themes (white text, 6.3:1)


# ------------------------------------------------------------------------------------------------ drawing kit
def width(text, size, bold=False):
    """Rough rendered width of sans-serif text; used to wrap lines and to assert nothing overflows."""
    return len(text) * size * (0.57 if bold else 0.53)


def wrap(text, size, max_w, bold=False):
    lines, cur = [], ""
    for word in text.split():
        nxt = f"{cur} {word}".strip()
        if cur and width(nxt, size, bold) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = nxt
    return lines + [cur]


class Pic:
    def __init__(self, theme, W, label):
        self.t, self.W, self.out, self.delay = THEMES[theme], W, [], 0.15
        self.label = label

    def add(self, s):
        self.out.append(s)

    def text(self, x, y, s, size, color="ink", weight=400, anchor="start", mono=False, max_w=None):
        if max_w is not None:
            assert width(s, size, weight >= 600) <= max_w, f"text too wide: {s!r}"
        fam = MONO if mono else SANS
        self.add(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{self.t.get(color, color)}" text-anchor="{anchor}">{escape(s)}</text>')

    def rect(self, x, y, w, h, fill, rx=12, stroke=None):
        st = f' stroke="{self.t.get(stroke, stroke)}"' if stroke else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                 f'fill="{self.t.get(fill, fill)}"{st}/>')

    def pill(self, x, y, s, fg, bg, size=13, mono=True, dot=None):
        w = width(s, size) * (1.12 if mono else 1) + 28 + (14 if dot else 0)
        self.rect(x, y, w, 28, bg, rx=14)
        tx = x + 14
        if dot:
            self.add(f'<circle cx="{x + 16}" cy="{y + 14}" r="4" fill="{self.t.get(dot, dot)}"/>')
            tx += 12
        self.text(tx, y + 19, s, size, fg, 600, mono=mono)
        return w

    def begin(self, step=0.35):
        """Start a group that fades in after the previous one."""
        self.add(f'<g class="f" style="animation-delay:{self.delay:.2f}s">')
        self.delay += step

    def end(self):
        self.add("</g>")

    def svg(self, H):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{H:.0f}" '
                f'viewBox="0 0 {self.W} {H:.0f}" role="img" aria-label="{escape(self.label)}">'
                "<style>.f{animation:f .5s ease-out both}"
                "@keyframes f{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
                "@media (prefers-reduced-motion: reduce){.f{animation:none}}</style>"
                f'<rect x="0.5" y="0.5" width="{self.W - 1}" height="{H - 1:.0f}" rx="22" '
                f'fill="{self.t["card"]}" stroke="{self.t["line"]}"/>')
        return head + "\n" + "\n".join(self.out) + "\n</svg>\n"


# ------------------------------------------------------------------------------------------------ hero
NAME, ROLE = "Triệu Ngọc Tâm", "Dynamite · product builder for voice AI & agentic systems"
HEADLINE = "I build AI products that ship, and work for the person on the other end."
CHIPS = [("Voice bots in production", "accent", "accent_soft"),
         ("Verify-gated booking", "green", "green_soft"),
         ("Evals as a product discipline", "warm", "warm_soft")]
CALL = [("user", "Cho mình đặt 2 vé đi Hải Phòng sáng mai nhé."),
        ("bot", "Chuyến 7:30 còn chỗ. Mình kiểm tra ghế rồi mới xác nhận nhé.")]


def call_card(p, x, y, w):
    """A demo booking call: the bot checks before it confirms. Returns the card height."""
    t = p.t
    inner = w - 48
    p.begin(0.3)
    p.text(x + 24, y + 38, "Booking call", 17, "ink", 700)
    p.pill(x + w - 24 - 76, y + 18, "demo", "faint", "card", 12)
    bars = [6, 14, 22, 12, 28, 18, 9, 24, 16, 30, 12, 20, 8, 26, 14, 22, 10, 18, 28, 12, 6, 16, 24, 10]
    bw = inner / len(bars)
    for i, h in enumerate(bars):
        p.rect(x + 24 + i * bw + 2, y + 74 - h / 2, bw - 5, h, "accent", rx=2)
    p.end()
    cy = y + 104
    for who, said in CALL:
        lines = wrap(said, 15, inner * 0.72 - 32)
        bw_ = max(width(line, 15) for line in lines) + 32
        bh = 22 * len(lines) + 22
        bx = x + 24 if who == "user" else x + w - 24 - bw_
        p.begin(0.8)
        fill = "soft" if who == "user" else BUTTON
        p.add(f'<rect x="{bx:.1f}" y="{cy}" width="{bw_:.1f}" height="{bh}" rx="16" '
              f'fill="{t.get(fill, fill)}"{" stroke=" + chr(34) + t["line"] + chr(34) if who == "user" else ""}/>')
        for k, line in enumerate(lines):
            p.text(bx + 16, cy + 27 + 22 * k, line, 15, "ink" if who == "user" else "on_accent")
        p.end()
        cy += bh + 14
    p.begin(0.8)
    p.pill(x + 24, cy + 4, "◌ checking seat availability…", "faint", "card", 13)
    p.end()
    p.begin(0.6)
    p.pill(x + 24, cy + 42, "✓ seat verified · booking confirmed", "green", "green_soft", 13)
    p.end()
    cy += 90
    note = "Fail-closed: the bot never confirms what it can't guarantee."
    lines = wrap(note, 13, inner)
    for k, line in enumerate(lines):
        p.text(x + 24, cy + 18 * k, line, 13, "faint", 500)
    return cy + 18 * len(lines) + 10 - y


def hero(theme, mobile=False):
    label = (f"{NAME} (Dynamite), Product at BIVA in Hà Nội. {HEADLINE} Voice bots in production, verify-gated "
             "booking, evals as a product discipline. A demo booking call: the bot checks seat availability "
             "before it confirms, because it never confirms what it can't guarantee.")
    if mobile:
        W, x, col = 600, 32, 536
    else:
        W, x, col = DESK, 48, 440
    p = Pic(theme, W, label)
    p.add(f'<defs><radialGradient id="glow" cx="0.85" cy="0.1" r="0.7"><stop offset="0" '
          f'stop-color="{p.t["accent"]}" stop-opacity="0.16"/><stop offset="1" stop-color="{p.t["accent"]}" '
          'stop-opacity="0"/></radialGradient></defs>')
    p.add(f'<rect x="1" y="1" width="{W - 2}" height="100%" rx="22" fill="url(#glow)"/>')
    p.begin()
    p.pill(x, 48 if mobile else 64, "Product @ BIVA · Hà Nội", "ink", "soft", 13, mono=False, dot="green")
    p.end()
    y = 140 if mobile else 162
    p.begin()
    p.text(x, y, NAME, 44 if mobile else 50, "ink", 800, max_w=col)
    for k, line in enumerate(wrap(ROLE, 18 if mobile else 20, col)):
        p.text(x, y + 40 + 26 * k, line, 18 if mobile else 20, "muted", 500)
    p.end()
    y += 40 + 26 * len(wrap(ROLE, 18 if mobile else 20, col)) + 40
    hs = 25 if mobile else 27
    p.begin()
    lines = wrap(HEADLINE, hs, col, True)
    for k, line in enumerate(lines):
        p.text(x, y + k * (hs + 11), line, hs, "ink", 700)
    p.end()
    y += len(lines) * (hs + 11) + 18
    p.begin()
    cx = x
    for label_, fg, bg in CHIPS:
        w = width(label_, 14) + 28
        if cx + w > x + col:
            cx, y = x, y + 38
        p.pill(cx, y, label_, fg, bg, 14, mono=False)
        cx += w + 10
    p.end()
    y += 28
    p.begin()
    foot = wrap("Engineer → product builder · from ACM/ICPC to agents in production", 14, col)
    for k, line in enumerate(foot):
        p.text(x, y + 44 + 20 * k, line, 14, "faint", 500)
    p.end()
    left_bottom = y + 50 + 20 * len(foot)
    # the call card: below the text on mobile, to the right on desktop; its background goes under its content
    cx0, cy, cw = (x, left_bottom + 20, col) if mobile else (W - 48 - 400, 48, 400)
    start = len(p.out)
    h = call_card(p, cx0, cy, cw)
    p.out.insert(start, f'<rect x="{cx0}" y="{cy}" width="{cw}" height="{h}" rx="18" fill="{p.t["soft"]}" '
                        f'stroke="{p.t["line"]}"/>')
    H = cy + h + 32 if mobile else max(left_bottom + 40, cy + h + 48)
    return p.svg(H)


# ------------------------------------------------------------------------------------------------ shipped
CASES = [
    ("VOICE AI", "accent", "Callbots for intercity buses",
     "Intercity bus operators handle booking, routing and customer service by phone, in Vietnamese.",
     "Designed and deployed the callbots, owning the loop: conversation design, prompt architecture and evaluation.",
     "Iterated on real call transcripts."),
    ("BIVA", "green", "Booking that never over-promises",
     "A booking bot must never confirm a seat it can't guarantee.",
     "Verify-gated completion: fail-closed admission control before any confirmation.",
     "Product thinking applied to AI reliability."),
    ("EVALS", "warm", "Quality you can measure",
     "AI product quality judged by vibes.",
     "Structured audit frameworks: lint → simulate → refine → capture lessons.",
     "Prompts as product surfaces: versioned, tested, observable."),
]


def case_card(p, x, y, w, case):
    tag, color, title, problem, built, signal = case
    inner = w - 48
    p.pill(x + 24, y + 24, tag, color, color + "_soft", 12)
    cy = y + 92
    for k, line in enumerate(wrap(title, 21, inner, True)):
        p.text(x + 24, cy + 28 * k, line, 21, "ink", 750)
        last = k
    cy += 28 * last + 36
    for head, body, col in (("PROBLEM", problem, "muted"), ("WHAT I BUILT", built, "muted"),
                            ("SIGNAL", signal, color)):
        p.text(x + 24, cy, head, 11, "faint", 700, mono=True)
        lines = wrap(body, 15, inner)
        for k, line in enumerate(lines):
            p.text(x + 24, cy + 24 + 22 * k, line, 15, col, 600 if head == "SIGNAL" else 400)
        cy += 24 + 22 * len(lines) + 20
    return cy - y + 4


def shipped(theme, mobile=False):
    label = "Shipped: " + " ".join(f"{c[2]}. Problem: {c[3]} Built: {c[4]} Signal: {c[5]}" for c in CASES)
    W = 600 if mobile else DESK
    p = Pic(theme, W, label)
    if mobile:
        y, w = 24, W - 48
        for case in CASES:
            start = len(p.out)
            p.begin(0.3)
            h = case_card(p, 24, y, w, case)
            p.end()
            p.out.insert(start, f'<rect x="24" y="{y}" width="{w}" height="{h}" rx="18" fill="{p.t["soft"]}" '
                                f'stroke="{p.t["line"]}"/>')
            y += h + 20
        return p.svg(y + 4)
    gap, w = 20, (W - 48 - 2 * 20) / 3
    starts, heights = [], []
    for i, case in enumerate(CASES):
        starts.append(len(p.out))
        p.begin(0.3)
        heights.append(case_card(p, 24 + i * (w + gap), 24, w, case))
        p.end()
    h = max(heights)
    for i in reversed(range(3)):
        p.out.insert(starts[i], f'<rect x="{24 + i * (w + gap):.1f}" y="24" width="{w:.1f}" height="{h}" rx="18" '
                                f'fill="{p.t["soft"]}" stroke="{p.t["line"]}"/>')
    return p.svg(h + 48)


# ------------------------------------------------------------------------------------------------ how I build
STAGES = [("01", "Problem", "Start from the user problem, not the tech."),
          ("02", "Ship", "Get it in front of real users."),
          ("03", "Measure", "Transcript-observable metrics over dashboards nobody reads."),
          ("04", "Iterate", "Lint → simulate → refine → capture lessons.")]
QUOTE = "A bot that resolves 80% of calls beats a clever architecture that resolves 60%."
BRIDGE = [("Stakeholders", "unit economics"), ("Engineers", "token economics")]


def stage_card(p, x, y, w, stage, h=None):
    num, name, body = stage
    lines = wrap(body, 14, w - 44)
    hh = h or 96 + 21 * len(lines)
    p.rect(x, y, w, hh, "soft", rx=16, stroke="line")
    p.text(x + 22, y + 34, num, 13, "accent", 700, mono=True)
    p.text(x + 22, y + 64, name, 20, "ink", 750)
    for k, line in enumerate(lines):
        p.text(x + 22, y + 92 + 21 * k, line, 14, "muted")
    return hh


def loop(theme, mobile=False):
    label = ("How I build: " + "; ".join(f"{n}. {b}" for _, n, b in STAGES) + f" Then again. “{QUOTE}” "
             "Unit economics with stakeholders, token economics with engineers.")
    W = 600 if mobile else DESK
    p = Pic(theme, W, label)
    t = p.t
    arrow = f'stroke="{t["faint"]}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if mobile:
        y, w = 24, W - 48
        for i, st in enumerate(STAGES):
            p.begin(0.3)
            h = stage_card(p, 24, y, w, st)
            if i < len(STAGES) - 1:
                p.add(f'<path d="M{W / 2},{y + h + 4} L{W / 2},{y + h + 22} M{W / 2 - 6},{y + h + 16} '
                      f'L{W / 2},{y + h + 22} L{W / 2 + 6},{y + h + 16}" {arrow}/>')
            p.end()
            y += h + 26
        p.begin()
        p.text(24, y + 10, "and again, from what the transcripts say", 14, "accent", 600)
        p.end()
        y += 40
        qlines = wrap(QUOTE, 20, w - 48, True)
    else:
        gap, w = 28, (W - 48 - 3 * 28) / 4
        hs = max(96 + 21 * len(wrap(b, 14, w - 44)) for _, _, b in STAGES)
        y = 24
        for i, st in enumerate(STAGES):
            x = 24 + i * (w + gap)
            p.begin(0.25)
            stage_card(p, x, y, w, st, hs)
            if i < len(STAGES) - 1:
                ax, bx_ = x + w + 5, x + w + gap - 5
                p.add(f'<path d="M{ax:.0f},{y + hs / 2:.0f} L{bx_:.0f},{y + hs / 2:.0f} '
                      f'M{bx_ - 6:.0f},{y + hs / 2 - 5:.0f} L{bx_:.0f},{y + hs / 2:.0f} '
                      f'L{bx_ - 6:.0f},{y + hs / 2 + 5:.0f}" {arrow}/>')
            p.end()
        # the loop back from Iterate to Problem
        x1, x4 = 24 + w / 2, 24 + 3 * (w + gap) + w / 2
        yb = y + hs + 8
        p.begin()
        p.add(f'<path d="M{x4:.0f},{yb} C{x4:.0f},{yb + 30} {x4 - 40:.0f},{yb + 30} {x4 - 80:.0f},{yb + 30} '
              f'L{x1 + 80:.0f},{yb + 30} C{x1 + 40:.0f},{yb + 30} {x1:.0f},{yb + 30} {x1:.0f},{yb + 6} '
              f'M{x1 - 6:.0f},{yb + 13} L{x1:.0f},{yb + 6} L{x1 + 6:.0f},{yb + 13}" {arrow} stroke-dasharray="5 6"/>')
        p.rect(W / 2 - 170, yb + 17, 340, 28, "card", rx=14)
        p.text(W / 2, yb + 36, "and again, from what the transcripts say", 14, "accent", 600, "middle")
        p.end()
        y = yb + 70
        qlines = wrap(QUOTE, 24, W - 48 - 96, True)
    # quote and the bridge
    qh = 40 + 34 * len(qlines) + 64 + (38 if mobile else 0)
    p.begin()
    p.rect(24, y, W - 48, qh, "accent_soft", rx=18)
    p.add(f'<rect x="24" y="{y}" width="6" height="{qh}" rx="3" fill="{t["accent"]}"/>')
    size = 20 if mobile else 24
    for k, line in enumerate(qlines):
        p.text(56, y + 46 + 34 * k, line, size, "ink", 700)
    by = y + 46 + 34 * len(qlines) + 14
    bx = 56
    for who, what in BRIDGE:
        s = f"{what} with {who.lower()}"
        if bx + width(s, 13) * 1.12 + 28 > W - 40:
            bx, by = 56, by + 38
        w_ = p.pill(bx, by - 6, s, "accent", "card", 13)
        bx += w_ + 10
    p.end()
    return p.svg(y + qh + 24)


# ------------------------------------------------------------------------------------------------ built with
STACK = [("Languages", ["Python", "TypeScript", "JavaScript", "C++"]),
         ("Backend", ["NestJS", "FastAPI"]),
         ("Agents & retrieval", ["LangChain", "LlamaIndex"]),
         ("Models", ["OpenAI", "Claude", "Gemini"])]


def stack(theme, mobile=False):
    label = "Built with: " + "; ".join(f"{g}: {', '.join(n)}" for g, n in STACK) + "."
    W = 600 if mobile else DESK
    p = Pic(theme, W, label)
    cols = 2 if mobile else 4
    w = (W - 48 - (cols - 1) * 16) / cols
    rows_h = []
    for i, (group, names) in enumerate(STACK):
        x, y = 24 + (i % cols) * (w + 16), 24 + (i // cols) * 170
        p.begin(0.15)
        p.text(x + 4, y + 18, group.upper(), 11, "faint", 700, mono=True)
        cx, cy = x, y + 34
        for n in names:
            bw = width(n, 15, True) + 30
            if cx + bw > x + w:
                cx, cy = x, cy + 44
            p.rect(cx, cy, bw, 36, "soft", rx=10, stroke="line")
            p.text(cx + 15, cy + 24, n, 15, "ink", 600)
            cx += bw + 8
        p.end()
        rows_h.append(cy + 36 - (24 + (i // cols) * 170))
    rows = (len(STACK) + cols - 1) // cols
    last_row = max(rows_h[(rows - 1) * cols:])
    return p.svg(24 + (rows - 1) * 170 + last_row + 24)


# ------------------------------------------------------------------------------------------------ shipping cadence
USER = "trieungoctam"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fetch_contributions(path):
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
    return json.loads(path.read_text(encoding="utf-8"))["weeks"]


def stats(weeks):
    """Total, active days, and the busiest calendar month as 'May 2026' (None in an empty year)."""
    days = [(d, c) for w in weeks for d, c in w]
    total, active = sum(c for _, c in days), sum(1 for _, c in days if c)
    months = {}
    for d, c in days:
        months[d[:7]] = months.get(d[:7], 0) + c
    if not total:
        return total, active, None
    top = max(months, key=months.get)
    return total, active, f"{MONTHS[int(top[5:7]) - 1]} {top[:4]}"


def history(theme, weeks, mobile=False):
    total, active, busiest = stats(weeks)
    label = (f"Shipping cadence: {total} GitHub contributions in the last year, {active} active days"
             + (f", busiest month {busiest}" if busiest else "") + ". Contribution calendar, redrawn daily.")
    W = 600 if mobile else DESK
    p = Pic(theme, W, label)
    t, colors = p.t, p.t["levels"]
    # KPIs
    kpis = [(f"{total}", "contributions, last 12 months"), (f"{active}", "active days")]
    if busiest:
        kpis.append((busiest, "busiest month"))
    kw = (W - 48 - (len(kpis) - 1) * 16) / len(kpis)
    p.begin(0.2)
    for i, (big, small) in enumerate(kpis):
        x = 24 + i * (kw + 16)
        p.rect(x, 24, kw, 96 if not mobile else 104, "soft", rx=16, stroke="line")
        size = 34 if not mobile else (26 if len(big) > 5 else 30)
        p.text(x + 20, 72 if not mobile else 70, big, size, "ink", 800, max_w=kw - 30)
        for k, line in enumerate(wrap(small, 13, kw - 36)):
            p.text(x + 20, (100 if not mobile else 94) + 17 * k, line, 13, "faint", 500)
    p.end()
    # calendar
    nonzero = sorted(c for w in weeks for _, c in w if c)
    cuts = [nonzero[len(nonzero) * k // 4] for k in (1, 2, 3)] if nonzero else [1, 2, 3]
    shown = weeks[-24:] if mobile else weeks
    cell, gap = (17, 4) if mobile else (13, 3)
    step = cell + gap
    gx, gy = 24 + 40, (176 if mobile else 168)
    last_month = None
    for i, week in enumerate(shown):
        month = int(week[0][0][5:7])
        if month != last_month and gx + i * step + 26 <= W - 16:
            if last_month is not None or week[0][0][8:10] <= "07":
                p.text(gx + i * step, gy - 12, MONTHS[month - 1], 12, "faint", 500)
        last_month = month
    for r, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        p.text(24, gy + r * step + cell - 4, name, 12, "faint", 500)
    for i, week in enumerate(shown):
        cells = []
        for day, count in week:
            lvl = 0 if count == 0 else 1 + sum(count > c for c in cuts)
            row = (Date.fromisoformat(day).weekday() + 1) % 7
            cells.append(f'<rect x="{gx + i * step}" y="{gy + row * step}" width="{cell}" height="{cell}" rx="4" '
                         f'fill="{colors[lvl]}"><title>{day}: {count}</title></rect>')
        p.add(f'<g class="f" style="animation-delay:{0.4 + i * 0.02:.2f}s">' + "".join(cells) + "</g>")
    ly = gy + 7 * step + 18
    lx = W - 24 - 40 - 5 * step  # "more" ends 24 px inside the frame
    p.text(lx - 10, ly + cell - 3, "less", 12, "faint", 500, "end")
    for k, c in enumerate(colors):
        p.add(f'<rect x="{lx + k * step}" y="{ly}" width="{cell}" height="{cell}" rx="4" fill="{c}"/>')
    p.text(W - 24, ly + cell - 3, "more", 12, "faint", 500, "end")
    note = "last 24 weeks · totals for 12 months" if mobile else "GitHub contributions · redrawn daily"
    p.text(24, ly + 13, note, 12, "faint", 500)
    if mobile:
        assert gx + len(shown) * step <= W - 16
    return p.svg(ly + cell + 28)


# ------------------------------------------------------------------------------------------------ let's talk
TALK_TITLE = "Have an agent demo that needs real users?"
TALK_BODY = ("I'm open to conversations about AI product roles, voice AI, and turning agent demos into products "
             "with real users.")


def contact(theme, mobile=False):
    label = f"{TALK_TITLE} {TALK_BODY} Connect on LinkedIn: linkedin.com/in/trieungoctam."
    W = 600 if mobile else DESK
    p = Pic(theme, W, label)
    p.add(f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" '
          f'stop-color="{p.t["accent"]}" stop-opacity="0.14"/><stop offset="1" stop-color="{p.t["accent"]}" '
          'stop-opacity="0"/></linearGradient></defs>')
    col = W - 96 if mobile else 560
    ts = 26 if mobile else 32
    tl = wrap(TALK_TITLE, ts, col, True)
    bl = wrap(TALK_BODY, 17, col)
    body_h = 48 + len(tl) * (ts + 10) + 14 + len(bl) * 26
    H = body_h + (150 if mobile else 64)
    p.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="url(#g)"/>')
    p.begin()
    y = 48 + ts
    for k, line in enumerate(tl):
        p.text(48, y + k * (ts + 10), line, ts, "ink", 800)
    y += len(tl) * (ts + 10) + 6
    for k, line in enumerate(bl):
        p.text(48, y + k * 26, line, 17, "muted")
    p.end()
    bw, bh = 250, 52
    bx, by = (48, H - 48 - bh) if mobile else (W - 48 - bw, H / 2 - bh / 2)
    p.begin()
    p.add(f'<rect x="{bx}" y="{by:.0f}" width="{bw}" height="{bh}" rx="{bh / 2:.0f}" fill="{BUTTON}"/>')
    p.text(bx + bw / 2, by + 33, "Connect on LinkedIn →", 17, "on_accent", 700, "middle")
    p.end()
    return p.svg(H)


# ------------------------------------------------------------------------------------------------ main
def main():
    here = Path(__file__).resolve().parent
    data = here / "contributions.json"
    if "--fetch" in sys.argv:
        fetch_contributions(data)
        print("fetched assets/contributions.json")
    weeks = load_weeks(data)
    makers = {"history": lambda th, m: history(th, weeks, m)}
    if "--history-only" not in sys.argv:
        makers = {"hero": hero, "shipped": shipped, "loop": loop, "stack": stack, **makers, "contact": contact}
    for name, make in makers.items():
        for theme in THEMES:
            for mobile in (False, True):
                fn = f"{name}-{'mobile-' if mobile else ''}{theme}.svg"
                (here / fn).write_text(make(theme, mobile), encoding="utf-8")
                print(f"wrote assets/{fn}")


if __name__ == "__main__":
    main()
