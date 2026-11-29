# Short pipeline diagram for slides: the knowledge-base pipeline of reports/pipeline_diagrams.py (diagram 1) cut to
# its steps, left to right, with NEO-SMART's results in the cells. Same visual language as the full diagram: square
# cells, blue "on" cells and grey "off" cells, the output filter as a frame, the technology profile in the v1 orange,
# a heavy frame for the knowledge base, the Engine-people tie in orange and the partner tie in blue.
# Drawn 1:1 for a 1664 px slide column, with presentation attributes only (no <style>, no classes), so that it can be
# pasted inline into a slide.
# Numbers: data/processed/core_base/summary.csv (946 papers, 285 patents, 361 codes, precision 83% and 90%),
# data/processed/People_engineweb_nsf.csv (10 people), data/manual/partners_site.csv (74 partners).
# Run: python3 reports/pipeline_short.py  ->  nsf_engines_pipeline_short.svg

from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1664, 690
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
        f'<marker id="ak" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#222"/></marker>'
        f'<marker id="ao" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="20" markerHeight="20" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{ORANGE}"/></marker>'
        f'<marker id="ab" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="20" markerHeight="20" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>'
        f'</defs>')

# columns (x, width) and lanes (top: Engine people, bottom: partners)
C1, C2, C3, C4, C5, C6 = (30, 180), (265, 215), (535, 250), (840, 255), (1150, 245), (1450, 200)
TOP, BOT, BH = 50, 300, 150

# 1. sources
cell(C1[0], TOP, C1[1], BH, "NSF award", ["PI, co-PIs,", "abstract"])
cell(C1[0], BOT, C1[1], BH, "Engine website", ["team, partners"])
# 2. registries
cell(C2[0], TOP, C2[1], BH, "People", [], num="10")
text(C2[0] + C2[1] / 2, TOP + BH - 18, "PI, board, staff", 20, 400, "#333")
cell(C2[0], BOT, C2[1], BH, "Partners", [], num="74")
text(C2[0] + C2[1] / 2, BOT + BH - 18, "organizations", 20, 400, "#333")
# 3. classification
cell(C3[0], TOP, C3[1], BH, "4 roles", ["no researcher in the", "Engine's technologies"], kind="off")
cell(C3[0], BOT, C3[1], BH, "4 types", [], kind="on", num="7")
text(C3[0] + C3[1] / 2, BOT + BH - 18, "research partners in region", 19, 400, "#2d3f5c")
# 4. works and patents
cell(C4[0], TOP, C4[1], BH, "People's works", ["no papers or patents in", "the technology since 2021"], kind="off")
cell(C4[0], BOT, C4[1], BH, "Partners' works", ["papers: OpenAlex ID", "patents: owner name"], kind="on")
# 5. output filter: a frame with three cells
FX, FY, FW, FH = C5[0], 30, C5[1], 440
rect(FX, FY, FW, FH, "none", "#222", 1.5)
text(FX + FW / 2, FY + 32, "Output filter", 22, 700)
for i, (t, l) in enumerate((("Time", "2021 to 2025"), ("Place", "18 counties"), ("Technology", "361 codes"))):
    cy = FY + 52 + i * 128
    cell(FX + 14, cy, FW - 28, 112, t, [l], kind="on")
# 6. knowledge base
KY, KH = 110, 280
cell(C6[0], KY, C6[1], KH, "Knowledge", [], kind="kb")
text(C6[0] + C6[1] / 2, KY + 60, "base", 22, 700)
text(C6[0] + C6[1] / 2, KY + 116, "946", 40, 700)
text(C6[0] + C6[1] / 2, KY + 142, "papers", 20, 400)
text(C6[0] + C6[1] / 2, KY + 200, "285", 40, 700)
text(C6[0] + C6[1] / 2, KY + 226, "patents", 20, 400)
text(C6[0] + C6[1] / 2, KY + 262, "83% and 90% on topic", 18, 400, "#333", italic=True)
# technology profile (v1 orange key cell) under the filter, fed by the grant text
PX, PY, PW, PH = FX, 525, FW, 100
rect(PX, PY, PW, PH, "#f8dfa6", "#c27c00", 3.5)
text(PX + PW / 2, PY + 36, "Technology profile", 22, 700, "#6b4100")
text(PX + PW / 2, PY + 66, "6 grant technologies", 20, 400, "#6b4100")
text(PX + PW / 2, PY + 90, "→ 361 codes", 20, 400, "#6b4100")
line(f"M{PX + PW / 2},{PY} V{FY + FH + 4}", "#222", 1.5, "ak")
line(f"M{C1[0]},{TOP + BH / 2} H12 V{PY + PH / 2} H{PX - 3}", "#222", 1.5, "ak")
text(600, PY + PH / 2 - 10, "grant text", 19, 400, "#555", italic=True)

# flows: thin black from the sources, orange for the Engine people, blue for the partners
mid_t, mid_b = TOP + BH / 2, BOT + BH / 2
line(f"M{C1[0] + C1[1]},{mid_t} H{C2[0] - 3}", "#222", 1.5, "ak")
line(f"M{C1[0] + C1[1]},{mid_b} H{C2[0] - 3}", "#222", 1.5, "ak")
line(f"M{C1[0] + C1[1] + 20},{mid_b} V{TOP + BH - 20} H{C2[0] - 3}", "#222", 1.5, "ak")   # website team -> people
line(f"M{C2[0] + C2[1]},{mid_t} H{C3[0] - 4}", ORANGE, 5, "ao")
line(f"M{C3[0] + C3[1]},{mid_t} H{C4[0] - 4}", ORANGE, 5, "ao")
line(f"M{C4[0] + C4[1]},{mid_t} H{C4[0] + C4[1] + 22}", ORANGE, 5)                       # stops: nothing to pass on
text(C4[0] + C4[1] + 30, mid_t + 7, "×", 26, 700, ORANGE, anchor="start")
line(f"M{C2[0] + C2[1]},{mid_b} H{C3[0] - 4}", BLUE, 5, "ab")
line(f"M{C3[0] + C3[1]},{mid_b} H{C4[0] - 4}", BLUE, 5, "ab")
line(f"M{C4[0] + C4[1]},{mid_b} H{FX - 4}", BLUE, 5, "ab")
line(f"M{FX + FW},{KY + KH / 2} H{C6[0] - 4}", BLUE, 5, "ab")

# legend
LY = 665
for i, (c, t) in enumerate(((ORANGE, "tie through Engine people"), (BLUE, "tie through partners"))):
    x = 30 + i * 380
    line(f"M{x},{LY} H{x + 44}", c, 5)
    text(x + 56, LY + 7, t, 20, 400, "#333", anchor="start")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
       f'aria-label="NEO-SMART knowledge base pipeline: from the NSF award and the Engine website to 946 papers and 285 patents">',
       defs, f'<rect width="{W}" height="{H}" fill="#fff"/>'] + o + ['</svg>']
(ROOT / "nsf_engines_pipeline_short.svg").write_text("\n".join(svg), encoding="utf-8")
print(f"written: nsf_engines_pipeline_short.svg ({sum(len(x) for x in svg)} bytes)")
