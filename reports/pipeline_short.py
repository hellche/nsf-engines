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
W, H = 1664, 710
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

# columns (x, width) and lanes: top = Engine people, middle = partners' papers, bottom = partners' patents.
# Papers and patents pass different filters (the selection rule, supplementary slide): years, place and topic differ.
C1, C2, C3 = (20, 190), (260, 210), (530, 300)
FX, FW = 880, 528
C6 = (1450, 190)
TOP, TH = 20, 130                   # people lane
PAP, PAT, LH = 212, 390, 160        # papers lane, patents lane, lane height

# 1. sources
cell(C1[0], TOP, C1[1], TH, "NSF award", ["PI, co-PIs,", "abstract"])
cell(C1[0], PAP, C1[1], PAT + LH - PAP, "Engine website", ["team, partners"])
# 2. registries
cell(C2[0], TOP, C2[1], TH, "People", [], num="10")
text(C2[0] + C2[1] / 2, TOP + TH - 14, "PI, board, staff", 20, 400, "#333")
cell(C2[0], PAP, C2[1], PAT + LH - PAP, "Partners", [], num="74")
text(C2[0] + C2[1] / 2, PAP + 112, "organizations", 20, 400, "#333")
# 3. works and patents
cell(C3[0], TOP, C3[1], TH, "People's works", ["no papers or patents in the", "Engine's technologies since 2021"], kind="off")
cell(C3[0], PAP, C3[1], LH, "Partners' papers", ["OpenAlex", "7 research partners,", "by institution ID"], kind="on")
cell(C3[0], PAT, C3[1], LH, "Partners' patents", ["PatentsView, USPTO", "all 74 partners,", "by owner name"], kind="on")
# 4. output filter: a frame with one row of three cells for papers and one for patents
FY, FB = 160, 572
rect(FX, FY, FW, FB - FY, "none", "#222", 1.5)
text(FX + FW / 2, FY + 34, "Output filter", 22, 700)
CW, CG = 160, 10
rows = ((PAP + 8, (("Place", ["partner in", "the region"]), ("Topic", ["primary topic", "in the core"]))),
        (PAT + 8, (("Place", ["an inventor in", "the 18 counties"]), ("Topic", ["first CPC code", "in the core"]))))
for ry, cells in rows:
    for i, (t, l) in enumerate(cells):
        cell(FX + 14 + i * (CW + CG), ry, CW, LH - 16, t, l, kind="on")
# years: one cell for papers and patents, in the last column
YX, YY, YH = FX + 14 + 2 * (CW + CG), PAP + 8, PAT + LH - 8 - (PAP + 8)
cell(YX, YY, CW, YH, "Years", [], kind="on")
text(YX + CW / 2, YY + YH / 2 + 8, "2021 to 2025", 20, 400, "#2d3f5c")
# 5. knowledge base
KX, KW = C6
cell(KX, PAP, KW, PAT + LH - PAP, "Knowledge base", [], kind="kb")
text(KX + KW / 2, PAP + LH / 2 + 8, "946", 40, 700)
text(KX + KW / 2, PAP + LH / 2 + 36, "papers", 20, 400)
text(KX + KW / 2, PAP + LH / 2 + 62, "83% on topic", 20, 400, "#333", italic=True)
text(KX + KW / 2, PAT + LH / 2 + 8, "285", 40, 700)
text(KX + KW / 2, PAT + LH / 2 + 36, "patents", 20, 400)
text(KX + KW / 2, PAT + LH / 2 + 62, "90% on topic", 20, 400, "#333", italic=True)
# technology profile (v1 orange key cell) under the filter, fed by the grant text; it feeds both Topic cells
PX, PY, PW, PH = FX, 600, FW, 100
rect(PX, PY, PW, PH, "#f8dfa6", "#c27c00", 3.5)
text(PX + PW / 2, PY + 32, "Technology profile", 22, 700, "#6b4100")
text(PX + PW / 2, PY + 62, "6 grant technologies → 361 codes", 20, 400, "#6b4100")
text(PX + PW / 2, PY + 88, "OpenAlex topics for papers, CPC classes for patents", 20, 400, "#6b4100")
TX = FX + 14 + (CW + CG) + CW / 2                     # under the Topic column
line(f"M{TX},{PY} V{FB + 4}", "#222", 2.5, "ak")
line(f"M{C1[0]},{TOP + TH / 2} H8 V{PY + PH / 2} H{PX - 3}", "#222", 1.5, "ak")
text(520, PY + PH / 2 - 10, "grant text", 19, 400, "#555", italic=True)

# flows: all arrows black
mt, mp, mq = TOP + TH / 2, PAP + LH / 2, PAT + LH / 2
line(f"M{C1[0] + C1[1]},{mt} H{C2[0] - 3}", "#222", 2.5, "ak")
line(f"M{C1[0] + C1[1]},{(mp + mq) / 2} H{C2[0] - 3}", "#222", 2.5, "ak")
line(f"M{C1[0] + C1[1] + 24},{(mp + mq) / 2} V{TOP + TH - 20} H{C2[0] - 3}", "#222", 1.5, "ak")   # website team -> people
line(f"M{C2[0] + C2[1]},{mt} H{C3[0] - 3}", "#222", 2.5, "ak")
line(f"M{C3[0] + C3[1]},{mt} H{C3[0] + C3[1] + 24}", "#222", 2.5)                               # stops: nothing to pass on
text(C3[0] + C3[1] + 30, mt + 9, "×", 28, 700, "#222", anchor="start")
for m in (mp, mq):
    line(f"M{C2[0] + C2[1]},{m} H{C3[0] - 3}", "#222", 2.5, "ak")
    line(f"M{C3[0] + C3[1]},{m} H{FX + 11}", "#222", 2.5, "ak")
    line(f"M{FX + FW},{m} H{KX - 3}", "#222", 2.5, "ak")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
       f'aria-label="NEO-SMART knowledge base pipeline: from the NSF award and the Engine website to 946 papers and 285 patents">',
       defs, f'<rect width="{W}" height="{H}" fill="#fff"/>'] + o + ['</svg>']
(ROOT / "nsf_engines_pipeline_short.svg").write_text("\n".join(svg), encoding="utf-8")
print(f"written: nsf_engines_pipeline_short.svg ({sum(len(x) for x in svg)} bytes)")
