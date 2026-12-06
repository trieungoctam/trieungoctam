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


def main():
    here = Path(__file__).resolve().parent
    for theme in THEMES:
        (here / f"banner-{theme}.svg").write_text(banner(theme), encoding="utf-8")
        (here / f"banner-mobile-{theme}.svg").write_text(banner_mobile(theme), encoding="utf-8")
        print(f"wrote assets/banner-{theme}.svg and assets/banner-mobile-{theme}.svg")


if __name__ == "__main__":
    main()
