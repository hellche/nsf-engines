# Figure 1 of the report: timeline from the Type 1 development grant to the Type 2 Engine (user, 2026-11-30).
# Redrawn in Helvetica to match the other figures; no title inside the image (the caption sits above it in the doc).
# Facts: NSF award 2302943 (Type 1, Case Western Reserve, PI J. Michael Oakes, $995,904) and NSF award 2532460 (Type 2).
# Run: python3 reports/timeline_fig1.py  ->  reports/drafts/neo_smart_timeline.svg
# PNG: headless Chrome at 2x (see HANDOFF, section 17).
from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT = "Helvetica, Arial, sans-serif"
W = 660
BOX_X, BOX_W = 115, 530
LINE_X = 52
items = [
    ("May 2023", ["Type 1 grant to Case Western Reserve:", "$995,904 for two years",
                  "PI J. Michael Oakes, now on the Engine's board"], False),
    ("August 2024", ["Preliminary proposal for the Type 2 Engine"], False),
    ("April 2025", ["Full proposal for the Type 2 Engine"], False),
    ("August 2026", ["Type 2 award: up to $160M over 10 years"], True),
]
o = []
y = 20
centers = []
for date, lines, last in items:
    h = 58 + 31 * len(lines)
    sw = 3.5 if last else 1.6
    o.append(f'<rect x="{BOX_X}" y="{y}" width="{BOX_W}" height="{h}" fill="#fff" stroke="#111" stroke-width="{sw}"/>')
    o.append(f'<text x="{BOX_X + 20}" y="{y + 40}" font-family="{FONT}" font-size="23" font-weight="700" fill="#111">{E(date)}</text>')
    for k, t in enumerate(lines):
        o.append(f'<text x="{BOX_X + 20}" y="{y + 74 + 31 * k}" font-family="{FONT}" font-size="21" fill="#111">{E(t)}</text>')
    cy = y + h / 2
    centers.append(cy)
    o.append(f'<rect x="{LINE_X - 9}" y="{cy - 9}" width="18" height="18" fill="#111"/>')
    o.append(f'<line x1="{LINE_X + 9}" y1="{cy}" x2="{BOX_X - 12}" y2="{cy}" stroke="#111" stroke-width="1.6"/>')
    o.append(f'<path d="M{BOX_X - 13},{cy - 6} L{BOX_X - 1},{cy} L{BOX_X - 13},{cy + 6} Z" fill="#111"/>')
    y += h + 30
H = y + 10
o.insert(0, f'<line x1="{LINE_X}" y1="10" x2="{LINE_X}" y2="{H - 22}" stroke="#111" stroke-width="2"/>')
o.insert(1, f'<path d="M{LINE_X - 8},{H - 24} L{LINE_X},{H - 8} L{LINE_X + 8},{H - 24} Z" fill="#111"/>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
       f'<rect width="{W}" height="{H}" fill="#fff"/>' + "".join(o) + "</svg>")
out = ROOT / "reports" / "drafts" / "neo_smart_timeline.svg"
out.write_text(svg, encoding="utf-8")
print(f"written: {out.relative_to(ROOT)} ({W}x{H})")
