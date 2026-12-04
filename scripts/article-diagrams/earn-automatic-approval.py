"""Generates the SVG diagrams for the earn-automatic-approval article."""
import math
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

INK = "#08090b"
MUTED = "#5e6268"
LINE = "#d4d4d2"
PAPER = "#ffffff"
SOFT = "#f3f2ff"
LOW = "#dddaff"
MED = "#b4aeff"
HIGH = "#766bff"
EMPTY = "#ebebe8"
WARM = "#d8a06d"
WARM_TEXT = "#9a5c24"
CYAN_SOFT = "#e6f9fc"
CYAN = "#3fb7ca"

SANS = "Geist, 'Geist Variable', -apple-system, system-ui, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'Geist Mono', 'Geist Mono Variable', ui-monospace, 'SF Mono', Menlo, monospace"
SERIF = "'Instrument Serif', Georgia, 'Times New Roman', serif"


def svg(name, w, h, title, body):
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">
<title id="t">{escape(title)}</title>
<defs>
<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="{MUTED}"/></marker>
<marker id="aw" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="{WARM}"/></marker>
</defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{PAPER}" stroke="{LINE}"/>
{body}
</svg>
"""
    (OUT / f"{name}.svg").write_text(doc)


def rect(x, y, w, h, fill=PAPER, stroke=LINE, dash=None, rx=8, sw=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def text(x, y, s, size=13, weight=400, anchor="middle", fill=INK, family=SANS, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{fill}"{extra}>{escape(s)}</text>'
    )


def label(x, y, s, anchor="start", fill=MUTED):
    return text(x, y, s.upper(), size=10.5, anchor=anchor, fill=fill, family=MONO, extra=' letter-spacing="0.08em"')


def arrow(d, dash=None, color=MUTED, marker="a"):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.5"{da} marker-end="url(#{marker})"/>'


# 1. Two questions -----------------------------------------------------------
b = []
b.append(rect(16, 110, 120, 56))
b.append(text(76, 143, "Pull request", 14, 600))
b.append(label(176, 27, "Question 1: defects"))
b.append(rect(176, 36, 200, 72))
b.append(text(276, 66, "Findings review", 15, 600))
b.append(text(276, 88, "Did we find defects?", 13, fill=MUTED))
b.append(label(176, 159, "Question 2: consequences", fill=HIGH))
b.append(rect(176, 168, 200, 72, fill=SOFT, stroke=HIGH, sw=1.5))
b.append(text(276, 194, "Risk assessment", 15, 600))
b.append(text(276, 214, "How bad is a mistake?", 13, fill=MUTED))
b.append(text(276, 231, "separate session", 10.5, fill=HIGH, family=MONO))
b.append(rect(400, 52, 124, 40, rx=20))
b.append(text(462, 76, "Findings", 13))
b.append(rect(400, 184, 124, 40, rx=20, fill=SOFT, stroke=HIGH))
b.append(text(462, 208, "Rating + reasons", 13))
b.append(rect(552, 110, 92, 56, stroke=INK, sw=1.5))
b.append(text(598, 134, "Approval", 13, 600))
b.append(text(598, 151, "policy", 13, 600))
b.append(arrow("M136 130 C 156 130, 152 72, 172 72"))
b.append(arrow("M136 146 C 156 146, 152 204, 172 204"))
b.append(arrow("M376 72 L 396 72"))
b.append(arrow("M376 204 L 396 204"))
b.append(arrow("M524 72 C 544 72, 532 128, 548 128"))
b.append(arrow("M524 204 C 544 204, 532 148, 548 148"))
svg(
    "two-questions", 660, 260,
    "A pull request goes through two separate steps. The findings review asks whether there are defects. "
    "The risk assessment, in a separate session, asks how bad a mistake is. Both outputs feed the approval policy.",
    "\n".join(b),
)

# 2. Three dimensions ---------------------------------------------------------
LEVEL = {"L": (1, "Low"), "M": (2, "Medium"), "H": (3, "High")}
prs = [
    ("Retry policy", "1 line changed", "HLH"),
    ("Lock ordering", "10 lines changed", "LHM"),
    ("Private rename", "400 lines changed", "LLL"),
]
rows = ["Blast radius", "Complexity", "Potential damage"]
b = []
b.append(label(16, 30, "Three example pull requests"))
cols = [148, 318, 488]
for (name, size, levels), cx in zip(prs, cols):
    b.append(text(cx, 60, name, 15, 600, anchor="start"))
    b.append(text(cx, 80, size, 12, anchor="start", fill=MUTED, family=MONO))
    for r, lv in enumerate(levels):
        y = 116 + r * 40
        n, word = LEVEL[lv]
        for s in range(3):
            fill = HIGH if s < n else EMPTY
            b.append(f'<rect x="{cx + s * 30}" y="{y - 7}" width="26" height="14" rx="3" fill="{fill}"/>')
        b.append(text(cx + 96, y + 4.5, word, 12, anchor="start", fill=INK if n == 3 else MUTED, family=MONO))
b.append(f'<line x1="16" y1="94" x2="644" y2="94" stroke="{LINE}"/>')
for r, row in enumerate(rows):
    b.append(text(16, 116 + r * 40 + 4.5, row, 13, 500, anchor="start"))
b.append(f'<line x1="16" y1="210" x2="644" y2="210" stroke="{LINE}"/>')
b.append(text(16, 236, "The size of the diff predicts none of the three ratings.", 13, anchor="start", fill=MUTED))
svg(
    "three-dimensions", 660, 260,
    "Three example pull requests rated on blast radius, complexity, and potential damage. "
    "A one-line retry policy change is high, low, high. A ten-line lock ordering change is low, high, medium. "
    "A 400-line private rename is low on all three.",
    "\n".join(b),
)

# 3. Layered gates ---------------------------------------------------------------
b = []
b.append(rect(130, 14, 140, 36, rx=18, fill=SOFT, stroke=HIGH))
b.append(text(200, 37, "A change", 13, 600))
gates = [
    ("1", "Source eligibility", "Who made it, and its track record"),
    ("2", "Scope rules", "Paths that never merge alone"),
    ("3", "Risk score", "Below the threshold for this source"),
    ("4", "Findings review", "No risk signal, high confidence"),
    ("5", "Build and tests", "On top of the queue ahead"),
    ("6", "Landing delay", "A human can still stop it"),
]
gy = 72
for i, (num, title, sub) in enumerate(gates):
    y = gy + i * 60
    b.append(rect(20, y, 360, 44))
    b.append(text(40, y + 27, num, 12, 600, fill=HIGH, family=MONO))
    b.append(text(62, y + 19, title, 13.5, 600, anchor="start"))
    b.append(text(62, y + 35, sub, 12, anchor="start", fill=MUTED))
    b.append(arrow(f"M380 {y + 22} L 476 {y + 22}", dash="4 3"))
    b.append(text(428, y + 16, "fail", 10.5, fill=MUTED, family=MONO))
    top = 50 if i == 0 else y - 16
    b.append(arrow(f"M200 {top} L 200 {y - 4}"))
last = gy + 5 * 60
b.append(arrow(f"M200 {last + 44} L 200 {last + 72}"))
b.append(rect(110, last + 76, 180, 38, rx=19, fill=CYAN_SOFT, stroke=CYAN))
b.append(text(200, last + 100, "Merges without a human", 13, 600))
b.append(rect(480, gy, 164, last + 44 - gy, fill="#fafaf8", stroke=INK, sw=1.5))
b.append(text(562, gy + 150, "Human review", 15, 600))
b.append(text(562, gy + 172, "Any failed gate", 12, fill=MUTED))
b.append(text(562, gy + 189, "Any unknown", 12, fill=MUTED))
svg(
    "layered-gates", 660, last + 130,
    "A change passes six gates in order: source eligibility, scope rules, risk score, findings review, build and "
    "tests, and a landing delay. If it fails any gate, or if any result is unknown, it goes to human review. "
    "Only a change that passes all six merges without a human.",
    "\n".join(b),
)

# 3b. Track record per source -------------------------------------------------
b = []
b.append(label(16, 30, "Source"))
b.append(label(232, 30, "Merged changes, last 60 days"))
b.append(label(644, 30, "Lane", anchor="end"))
b.append(f'<line x1="16" y1="44" x2="644" y2="44" stroke="{LINE}"/>')
sources = [
    ("Agent runbook A", "lint fixes", 30, [], "Eligible", CYAN_SOFT, CYAN, INK),
    ("Agent runbook B", "lint fixes", 30, [9, 22], "Blocked", "#fbf3ea", WARM, WARM_TEXT),
    ("Agent runbook C", "new, few changes", 5, [], "Too little history", PAPER, LINE, MUTED),
]
for r, (name, sub, n, bad, lane, fill, stroke, color) in enumerate(sources):
    y = 82 + r * 62
    b.append(text(16, y - 3, name, 13.5, 600, anchor="start"))
    b.append(text(16, y + 15, sub, 11, anchor="start", fill=MUTED, family=MONO))
    b.append(f'<line x1="232" y1="{y + 4}" x2="512" y2="{y + 4}" stroke="{LINE}"/>')
    for k in range(n):
        x = 238 + k * (268 / 29) if n > 1 else 238
        if k in bad:
            b.append(f'<path d="M{x - 5:.1f} {y - 3} L {x + 5:.1f} {y + 7} M{x + 5:.1f} {y - 3} L {x - 5:.1f} {y + 7}" stroke="{WARM}" stroke-width="2.2" stroke-linecap="round"/>')
        else:
            b.append(f'<circle cx="{x:.1f}" cy="{y + 2}" r="3.2" fill="{HIGH}"/>')
    b.append(rect(524, y - 14, 120, 32, rx=16, fill=fill, stroke=stroke))
    b.append(text(584, y + 6, lane, 11.5 if len(lane) > 12 else 12.5, 600, fill=color))
b.append(f'<line x1="16" y1="250" x2="644" y2="250" stroke="{LINE}"/>')
b.append(f'<circle cx="22" cy="272" r="3.2" fill="{HIGH}"/>')
b.append(text(32, 276, "clean merge", 11, anchor="start", fill=MUTED, family=MONO))
b.append(f'<path d="M127 268 L 135 278 M135 268 L 127 278" stroke="{WARM}" stroke-width="2.2" stroke-linecap="round"/>')
b.append(text(142, 276, "revert or incident", 11, anchor="start", fill=MUTED, family=MONO))
b.append(text(644, 276, "Illustration. No real data.", 10.5, anchor="end", fill=MUTED, family=MONO))
b.append(text(16, 304, "Runbooks A and B make the same change. Only their history differs.", 13, anchor="start", fill=MUTED))
svg(
    "track-record", 660, 324,
    "An illustration of eligibility per source. Agent runbooks A and B both make lint fixes. A has 30 clean merges in "
    "60 days and is eligible. B has two reverts and is blocked. Runbook C has only five merges and has too little "
    "history to qualify.",
    "\n".join(b),
)

# 4. Outcome shape -----------------------------------------------------------
b = []
base, top = 236, 84
panels = [(56, "A rating that sorts", [0.22, 0.5, 1.0]), (380, "A rating that sorts nothing", [0.55, 0.55, 0.55])]
for x0, title, values in panels:
    b.append(text(x0, 40, title, 14, 600, anchor="start"))
    b.append(f'<line x1="{x0}" y1="{top - 12}" x2="{x0}" y2="{base}" stroke="{LINE}"/>')
    b.append(f'<line x1="{x0}" y1="{base}" x2="{x0 + 240}" y2="{base}" stroke="{MUTED}"/>')
    b.append(text(x0 - 10, (base + top) / 2, "Trouble rate", 11, anchor="middle", fill=MUTED, family=MONO,
                  extra=f' transform="rotate(-90 {x0 - 10} {(base + top) / 2})"'))
    for i, (v, name, fill) in enumerate(zip(values, ["Low", "Medium", "High"], [LOW, MED, HIGH])):
        bx = x0 + 20 + i * 76
        h = v * (base - top)
        b.append(f'<rect x="{bx}" y="{base - h}" width="56" height="{h}" rx="3" fill="{fill}"/>')
        b.append(text(bx + 28, base + 20, name, 12, fill=MUTED, family=MONO))
lx = 56 + 20
lh = 0.22 * (base - top)
b.append(f'<rect x="{lx - 4}" y="{base - lh - 4}" width="64" height="{lh + 4}" rx="5" fill="none" stroke="{WARM}" stroke-width="2" stroke-dasharray="4 3"/>')
b.append(text(lx - 4, 118, "Escapes live here:", 12, 600, anchor="start", fill=WARM_TEXT))
b.append(text(lx - 4, 134, "rated low, then trouble", 12, anchor="start", fill=WARM_TEXT))
b.append(arrow(f"M{lx + 28} 142 L {lx + 28} {base - lh - 8}", color=WARM, marker="aw"))
b.append(text(644, 288, "Schematic. No real data.", 10.5, anchor="end", fill=MUTED, family=MONO))
svg(
    "outcome-shape", 660, 304,
    "Two schematic bar charts of the trouble rate by rating, with no real data. On the left, a rating that sorts: "
    "the rate rises from low to medium to high, and the low bar holds the escapes. On the right, a rating that sorts "
    "nothing: all three bars have the same height.",
    "\n".join(b),
)

# 5. Feedback loop -----------------------------------------------------------
stations = [
    ("Score at merge", None),
    ("Merge", None),
    ("Wait for both windows", None),
    ("Join with outcomes", "rollbacks, hotfixes"),
    ("Find escapes", None),
    ("Change the assessment", None),
    ("Backtest on old PRs", None),
]
cx, cy, rx, ry = 330, 222, 244, 160
W, H = 660, 416
bw = 156
angles = [-90 + k * 360 / len(stations) for k in range(len(stations))]
boxes = []
for (name, sub), a in zip(stations, angles):
    t = math.radians(a)
    x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
    bh = 50 if sub else 40
    boxes.append((x - bw / 2, y - bh / 2, bw, bh))


def inside(px, py, box, pad=7):
    x, y, w, h = box
    return x - pad <= px <= x + w + pad and y - pad <= py <= y + h + pad


b = []
for k in range(len(stations)):
    a0, a1 = angles[k], angles[k] + 360 / len(stations)
    pts = []
    for i in range(121):
        t = math.radians(a0 + (a1 - a0) * i / 120)
        px, py = cx + rx * math.cos(t), cy + ry * math.sin(t)
        if not inside(px, py, boxes[k]) and not inside(px, py, boxes[(k + 1) % len(stations)]):
            pts.append((px, py))
    if len(pts) > 1:
        d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
        escape_arc = k == 3
        b.append(arrow(d, color=WARM if escape_arc else MUTED, marker="aw" if escape_arc else "a"))
for (name, sub), (x, y, w, h) in zip(stations, boxes):
    hot = name == "Find escapes"
    first = name == "Score at merge"
    fill = "#fbf3ea" if hot else SOFT if first else PAPER
    stroke = WARM if hot else HIGH if first else LINE
    b.append(rect(round(x, 1), round(y, 1), w, h, fill=fill, stroke=stroke, sw=1.5 if (hot or first) else 1))
    if sub:
        b.append(text(round(x + w / 2, 1), round(y + 21, 1), name, 13, 600))
        b.append(text(round(x + w / 2, 1), round(y + 38, 1), sub, 11, fill=MUTED, family=MONO))
    else:
        b.append(text(round(x + w / 2, 1), round(y + h / 2 + 4.5, 1), name, 12.5, 600, fill=WARM_TEXT if hot else INK))
b.append(text(cx, cy - 4, "Every escape", 22, family=SERIF))
b.append(text(cx, cy + 22, "changes the assessment", 22, family=SERIF))
svg(
    "feedback-loop", W, H,
    "A loop with seven steps: score at merge, merge, wait for the short and long windows, join with outcomes such as rollbacks, reverts, and "
    "hotfixes, find escapes, change the assessment, backtest on old pull requests, and score again.",
    "\n".join(b),
)

# 6. Open work overlap ----------------------------------------------------------
b = []
mods = ["auth", "billing", "config", "search", "web"]
prs_open = [
    ("Pull request A", "renames a config key", {"config": 2, "auth": 1, "billing": 1}),
    ("Pull request B", "reads the old key", {"billing": 2, "config": 1}),
    ("Pull request C", "tunes search ranking", {"search": 2, "web": 1}),
]
x0, cw = 228, 84
b.append(label(16, 34, "Open pull requests"))
for i, m in enumerate(mods):
    b.append(text(x0 + i * cw + 36, 34, m, 11.5, fill=MUTED, family=MONO))
b.append(f'<line x1="16" y1="48" x2="644" y2="48" stroke="{LINE}"/>')
for r, (name, sub, cells) in enumerate(prs_open):
    cy = 84 + r * 54
    b.append(text(16, cy - 3, name, 13.5, 600, anchor="start"))
    b.append(text(16, cy + 14, sub, 11, anchor="start", fill=MUTED, family=MONO))
    for i, m in enumerate(mods):
        lvl = cells.get(m, 0)
        fill = HIGH if lvl == 2 else LOW if lvl == 1 else "#f4f4f2"
        b.append(f'<rect x="{x0 + i * cw}" y="{cy - 16}" width="72" height="32" rx="6" fill="{fill}"/>')
ox = x0 + 1 * cw - 6
b.append(f'<rect x="{ox}" y="{84 - 24}" width="{2 * cw - 12 + 12}" height="{54 + 48}" rx="10" fill="none" stroke="{WARM}" stroke-width="2" stroke-dasharray="5 4"/>')
b.append(text(ox + cw, 196 + 38, "A and B overlap", 12.5, 600, fill=WARM_TEXT))
b.append(f'<line x1="16" y1="252" x2="644" y2="252" stroke="{LINE}"/>')
b.append(f'<rect x="16" y="266" width="16" height="12" rx="3" fill="{HIGH}"/>')
b.append(text(40, 276, "changed", 11, anchor="start", fill=MUTED, family=MONO))
b.append(f'<rect x="120" y="266" width="16" height="12" rx="3" fill="{LOW}"/>')
b.append(text(144, 276, "reached through dependencies", 11, anchor="start", fill=MUTED, family=MONO))
b.append(text(644, 276, "Illustration", 10.5, anchor="end", fill=MUTED, family=MONO))
b.append(text(16, 306, "Each pull request passes alone. Test A and B together, and score A again after B merges.", 13, anchor="start", fill=MUTED))
svg(
    "open-work", 660, 326,
    "An illustration of three open pull requests and the modules they reach. Pull request A changes the configuration module and reaches "
    "auth and billing. Pull request B changes billing and reaches the configuration module. Their blast radii overlap on billing and configuration. "
    "Pull request C changes search and reaches web, with no overlap.",
    "\n".join(b),
)

print("\n".join(sorted(p.name for p in OUT.glob("*.svg"))))
