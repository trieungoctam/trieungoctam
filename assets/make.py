#!/usr/bin/env python3
"""Draw assets/banner-light.svg and assets/banner-dark.svg for the profile README.

    python3 assets/make.py

Standard library only. Edit here, not in the SVG files.
"""
from pathlib import Path
from xml.sax.saxutils import escape

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
THEMES = {
    "light": {"bg": "#ffffff", "grid": "#e2e8f0", "ink": "#0f172a", "muted": "#475569", "faint": "#94a3b8",
              "card": "#f8fafc", "frame": "#cbd5e1", "a": "#4f46e5", "b": "#047857", "c": "#0369a1",
              "gate": "#2563eb", "gate_bg": "#eff6ff", "warn": "#b45309"},
    "dark": {"bg": "#0b1120", "grid": "#1e293b", "ink": "#f1f5f9", "muted": "#94a3b8", "faint": "#64748b",
             "card": "#111827", "frame": "#334155", "a": "#818cf8", "b": "#34d399", "c": "#38bdf8",
             "gate": "#60a5fa", "gate_bg": "#0f1e3d", "warn": "#fbbf24"},
}


def text(x, y, s, size, fill, weight=400, anchor="start", mono=False):
    return (f'<text x="{x}" y="{y}" font-family="{MONO if mono else FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


def arrow(t, pts, color, dashed=False):
    d = " ".join(f"{'M' if i == 0 else 'L'}{x},{y}" for i, (x, y) in enumerate(pts))
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    return (f'<path d="{d}" fill="none" stroke="{t[color]}" stroke-width="1.8" stroke-linejoin="round"{dash} '
            f'marker-end="url(#m-{color})"/>')


def defs(t, colors):
    out = ["<defs>"]
    for c in colors:
        out.append(f'<marker id="m-{c}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                   f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{t[c]}"/></marker>')
    out.append("</defs>")
    return out


def node(t, x, y, w, h, title, sub, color, mono_sub=True):
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{t["card"]}" stroke="{t["frame"]}"/>',
            f'<rect x="{x}" y="{y}" width="5" height="{h}" rx="2" fill="{t[color]}"/>',
            text(x + 18, y + h / 2 - 3, title, 15, t["ink"], 650),
            text(x + 18, y + h / 2 + 16, sub, 11, t["muted"], 400, mono=mono_sub)]


def banner(theme):
    t = THEMES[theme]
    W, H = 1280, 344
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         'aria-label="Triệu Ngọc Tâm (Dynamite), agentic application developer: Claude, Codex and GLM work in '
         'parallel, a different model family reviews, and a human merges.">']
    o += defs(t, ["a", "b", "c", "gate", "faint"])
    o.append(f'<rect width="{W}" height="{H}" rx="24" fill="{t["bg"]}"/>')
    for x in range(0, W, 40):
        o.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{t["grid"]}" stroke-opacity="0.6"/>')
    for y in range(0, H, 40):
        o.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{t["grid"]}" stroke-opacity="0.6"/>')
    o.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="none" stroke="{t["frame"]}"/>')

    o.append(text(64, 92, "Hi, I'm Tâm · Dynamite", 20, t["muted"], 500))
    o.append(text(64, 146, "Triệu Ngọc Tâm", 50, t["ink"], 800))
    o.append(text(64, 186, "Agentic application developer", 22, t["a"], 650))
    o.append(text(64, 226, "I build multi-agent workflows that ship:", 16, t["muted"]))
    o.append(text(64, 250, "agents plan, code and review; scripts measure; people decide.", 16, t["muted"]))
    for i, (label, color) in enumerate((("multi-agent", "a"), ("LLM evals", "b"), ("automation", "c"))):
        x = 64 + i * 138
        o.append(f'<rect x="{x}" y="276" width="126" height="30" rx="15" fill="none" stroke="{t[color]}" '
                 f'stroke-width="1.5"/>')
        o.append(text(x + 63, 296, label, 13, t[color], 650, "middle", mono=True))

    # right: the orchestration this profile is about
    o += node(t, 700, 56, 190, 58, "Claude", "writes or reviews", "a")
    o += node(t, 700, 141, 190, 58, "Codex", "writes or reviews", "b")
    o += node(t, 700, 226, 190, 58, "GLM", "writes or reviews", "c")
    o += node(t, 950, 141, 150, 58, "Review", "other model family", "gate", mono_sub=False)
    for y, c in ((85, "a"), (170, "b"), (255, "c")):
        o.append(arrow(t, [(890, y), (920, y), (920, 170), (946, 170)], c))
    cx, cy = 1170, 170
    o.append(f'<polygon points="{cx},{cy - 46} {cx + 58},{cy} {cx},{cy + 46} {cx - 58},{cy}" '
             f'fill="{t["gate_bg"]}" stroke="{t["gate"]}" stroke-width="1.8"/>')
    o.append(text(cx, cy - 4, "human", 15, t["gate"], 700, "middle"))
    o.append(text(cx, cy + 15, "merges", 13, t["gate"], 500, "middle"))
    o.append(arrow(t, [(1100, 170), (1108, 170)], "gate"))
    # BLOCK goes back to whichever model wrote the change
    o.append(f'<path d="M1025,199 L1025,316 L668,316 L668,85" fill="none" stroke="{t["faint"]}" '
             'stroke-width="1.8" stroke-dasharray="6 5"/>')
    for y in (85, 170, 255):
        o.append(arrow(t, [(668, y), (696, y)], "faint", dashed=True))
    o.append(text(846, 332, "BLOCK → back to the writer", 11, t["muted"], 500, "middle", mono=True))
    o.append("</svg>")
    return "\n".join(o) + "\n"


def main():
    here = Path(__file__).resolve().parent
    for theme in THEMES:
        (here / f"banner-{theme}.svg").write_text(banner(theme), encoding="utf-8")
        print(f"wrote assets/banner-{theme}.svg")


if __name__ == "__main__":
    main()
