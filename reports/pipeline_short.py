# Short pipeline diagram for slides: the knowledge-base pipeline of reports/pipeline_diagrams.py (diagram 1) cut to
# its steps, left to right, with NEO-SMART's results in the cells. Same visual language as the full diagram: square
# cells, blue "on" cells and grey "off" cells, the output filter as a frame, the technology profile in the v1 orange,
# a heavy frame for the knowledge base; all arrows black (slide version, 2026-11-29).
# Drawn 1:1 for a 1664 px slide column, with presentation attributes only (no <style>, no classes), so that it can be
# pasted inline into a slide.
# Numbers: data/processed/core_base/summary.csv (946 papers, 285 patents, 361 codes, precision 83% and 90%),
# data/processed/People_engineweb_nsf.csv (10 people), data/manual/partners_site.csv (74 partners).
# Run: python3 reports/pipeline_short.py  ->  nsf_engines_pipeline_short.svg

from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1664, 650
FONT = "Helvetica, Arial, sans-serif"
ORANGE, BLUE = "#FF6007", "#1E88E5"
o = []


def rect(x, y, w, h, fill="#fff", stroke="#222", sw=1.5):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def text(x, y, t, size=20, weight=400, fill="#111", anchor="middle", italic=False):
    st = ' font-style="italic"' if italic else ""
    o.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
             f'text-anchor="{anchor}"{st}>{E(t)}</text>')


def line(d, color="#222", sw=1.5, arrow=None):
    m = f' marker-end="url(#{arrow})"' if arrow else ""
    o.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"{m}/>')


def cell(x, y, w, h, title, lines, kind="box", num=None):
    """kind: box (white), on (blue: used), off (grey: nothing used), kb (heavy frame)."""
    fill, stroke, sw, tc, lc = {"box": ("#fff", "#222", 1.5, "#111", "#333"),
                                "on": ("#e3ecf9", "#4a6fa5", 2.5, "#111", "#2d3f5c"),
                                "off": ("#f5f6f8", "#c9d0da", 1.5, "#6b7079", "#6b7079"),
                                "kb": ("#fff", "#111", 4, "#111", "#111")}[kind]
    rect(x, y, w, h, fill, stroke, sw)
    cx, yy = x + w / 2, y + 34
    text(cx, yy, title, 22, 700, tc)
    if num:
        yy += 46
        text(cx, yy, num, 40, 700, tc)
    for l in lines:
        yy += 27
        text(cx, yy, l, 20, 400, lc)


defs = (f'<defs>'
        f'<marker id="ak" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="16" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#222"/></marker>'
        f'</defs>')

# columns (x, width) and lanes (top: Engine people, bottom: partners)
C1, C2, C3 = (30, 200), (300, 240), (610, 320)
FX, FW = 1000, 280
C6 = (1360, 280)
TOP, BOT, BH = 50, 300, 150

# 1. sources
cell(C1[0], TOP, C1[1], BH, "NSF award", ["PI, co-PIs,", "abstract"])
cell(C1[0], BOT, C1[1], BH, "Engine website", ["team, partners"])
# 2. registries
cell(C2[0], TOP, C2[1], BH, "People", [], num="10")
text(C2[0] + C2[1] / 2, TOP + BH - 18, "PI, board, staff", 20, 400, "#333")
cell(C2[0], BOT, C2[1], BH, "Partners", [], num="74")
text(C2[0] + C2[1] / 2, BOT + BH - 18, "organizations", 20, 400, "#333")
# 3. works and patents
cell(C3[0], TOP, C3[1], BH, "People's works", ["no papers or patents in the", "Engine's technologies since 2021"], kind="off")
cell(C3[0], BOT, C3[1], BH, "Partners' works", ["papers: 7 research partners,", "by OpenAlex ID", "patents: all 74, by owner name"], kind="on")
# 4. output filter: a frame with three cells
FY, FH = 30, 440
rect(FX, FY, FW, FH, "none", "#222", 1.5)
text(FX + FW / 2, FY + 32, "Output filter", 22, 700)
for i, (t, l) in enumerate((("Time", "2021 to 2025"), ("Place", "18 counties"), ("Technology", "361 codes"))):
    cy = FY + 52 + i * 128
    cell(FX + 14, cy, FW - 28, 112, t, [l], kind="on")
# 5. knowledge base
KY, KH = 110, 280
cell(C6[0], KY, C6[1], KH, "Knowledge base", [], kind="kb")
text(C6[0] + C6[1] / 2, KY + 96, "946", 40, 700)
text(C6[0] + C6[1] / 2, KY + 122, "papers", 20, 400)
text(C6[0] + C6[1] / 2, KY + 180, "285", 40, 700)
text(C6[0] + C6[1] / 2, KY + 206, "patents", 20, 400)
text(C6[0] + C6[1] / 2, KY + 252, "83% and 90% on topic", 20, 400, "#333", italic=True)
# technology profile (v1 orange key cell) under the filter, fed by the grant text
PX, PY, PW, PH = FX - 40, 515, FW + 80, 120
rect(PX, PY, PW, PH, "#f8dfa6", "#c27c00", 3.5)
text(PX + PW / 2, PY + 34, "Technology profile", 22, 700, "#6b4100")
text(PX + PW / 2, PY + 64, "6 grant technologies → 361 codes", 20, 400, "#6b4100")
text(PX + PW / 2, PY + 92, "OpenAlex topics + CPC patent classes", 20, 400, "#6b4100")
line(f"M{FX + FW / 2},{PY} V{FY + FH + 4}", "#222", 2.5, "ak")
line(f"M{C1[0]},{TOP + BH / 2} H12 V{PY + PH / 2} H{PX - 3}", "#222", 1.5, "ak")
text(560, PY + PH / 2 - 10, "grant text", 19, 400, "#555", italic=True)

# flows: all arrows black
mid_t, mid_b = TOP + BH / 2, BOT + BH / 2
line(f"M{C1[0] + C1[1]},{mid_t} H{C2[0] - 3}", "#222", 2.5, "ak")
line(f"M{C1[0] + C1[1]},{mid_b} H{C2[0] - 3}", "#222", 2.5, "ak")
line(f"M{C1[0] + C1[1] + 24},{mid_b} V{TOP + BH - 20} H{C2[0] - 3}", "#222", 1.5, "ak")   # website team -> people
line(f"M{C2[0] + C2[1]},{mid_t} H{C3[0] - 3}", "#222", 2.5, "ak")
line(f"M{C3[0] + C3[1]},{mid_t} H{C3[0] + C3[1] + 24}", "#222", 2.5)                     # stops: nothing to pass on
text(C3[0] + C3[1] + 30, mid_t + 9, "×", 28, 700, "#222", anchor="start")
line(f"M{C2[0] + C2[1]},{mid_b} H{C3[0] - 3}", "#222", 2.5, "ak")
line(f"M{C3[0] + C3[1]},{mid_b} H{FX - 3}", "#222", 2.5, "ak")
line(f"M{FX + FW},{KY + KH / 2} H{C6[0] - 3}", "#222", 2.5, "ak")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
       f'aria-label="NEO-SMART knowledge base pipeline: from the NSF award and the Engine website to 946 papers and 285 patents">',
       defs, f'<rect width="{W}" height="{H}" fill="#fff"/>'] + o + ['</svg>']
(ROOT / "nsf_engines_pipeline_short.svg").write_text("\n".join(svg), encoding="utf-8")
print(f"written: nsf_engines_pipeline_short.svg ({sum(len(x) for x in svg)} bytes)")
