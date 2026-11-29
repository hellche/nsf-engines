# Draft diagram of technology profile v4 (NEO-SMART only), in the style of tech_profile_diagram.py; not on the site.
# Run: python3 reports/drafts/tech_profile_v4_diagram.py reports/drafts/tech_profile_v4_diagram.svg
# All numbers are counted from the data files. v4 fill #8fa8e0 is at least dE 20 from the v1 and v3.1 fills in
# normal vision and in protan-, deutan- and tritanopia (Machado 2009).
import csv, html, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
read = lambda f: list(csv.DictReader(open(ROOT / "data" / f, encoding="utf-8")))
prof, stA, scB = (read(f"processed/{f}") for f in ("tech_profile_v4.csv", "tech_v4_a_consensus.csv", "tech_v4_b_scores.csv"))
A = Counter((r["status"], r["kind"]) for r in stA)
kept = sum(r["in_profile"] == "True" for r in scB)
PRIOR = {"v1 by levels", "v3.1 simple"}
prior = sum(bool(set(r["via"].split("; ")) & PRIOR) for r in scB)
TECH = ["Metals", "Polymers", "Chemicals", "Coatings", "Life cycle", "AI/ML"]

E = html.escape
W, X0 = 920, 40
FW = W - 2*X0
C = W/2
o = []
def rect(c, x, y, w, h): o.append(f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}"/>')
def text(c, x, y, t): o.append(f'<text class="{c}" x="{x}" y="{y}">{E(t)}</text>')
def path(d, arrow=True): o.append(f'<path class="ln" d="{d}"' + (' marker-end="url(#a)"' if arrow else '') + '/>')
def down(x, y1, y2): path(f"M{x},{y1} V{y2-1}")
def box(c, x, y, w, h, title, lines=()):
    rect(c, x, y, w, h)
    text("t", x + w/2, y + (24 if lines else h/2 + 5), title)
    for i, l in enumerate(lines): text("s", x + w/2, y + 44 + i*17, l)
def mini(c, x, y, w, h, t): rect(c, x, y, w, h); text("qs", x + w/2, y + h/2 + 4, t)

# header, grant
rect("v4", X0, 20, FW, 46); text("th", C, 49, "v4: LLM top-down, no limit per technology (NEO-SMART only)")
down(C, 66, 96)
box("box", X0, 96, FW, 60, "1 NSF award: NEO-SMART", ["title + abstract (NSF website)"])
down(C, 156, 186)

# technologies: 4 of the common step -> 6
TY = 186
rect("box", X0, TY, FW, 212)
text("bt", X0 + 18, TY + 28, "Technologies of the grant")
cw, step = 118, 134
tx = [X0 + 26 + i*step for i in range(6)]; tc = [x + cw/2 for x in tx]
y1, y2 = TY + 64, TY + 146
text("sl", X0 + 26, y1 - 8, "common step of v1 and v3.1")
old = [("Metals", tx[0], cw), ("Polymers", tx[1], cw), ("Chemicals and coatings", tx[2], cw + step), ("AI/ML", tx[5], cw)]
for t, x, w in old: mini("q", x, y1, w, 34, t)
for i in (0, 1, 2, 3, 5): down(tc[i], y1 + 34, y2)
for i, t in enumerate(TECH): mini("chosen" if i in (2, 3, 4) else "q", tx[i], y2, cw, 40, t)
text("sm", tc[4], y2 - 10, "new")
text("sm", (tc[2] + tc[3])/2, y2 - 30, "split")

# technologies + coarse lists -> stage A
KY = TY + 212 + 30
box("box", C + 60, KY, 250, 76, "Coarse categories", ["652 CPC subclasses", "250 OpenAlex subfields"])
JY = KY + 76 + 44
bx = C + 185
path(f"M{C-185},{TY+212} V{JY-22} H{C}", False); path(f"M{bx},{KY+76} V{JY-22} H{C}", False)
down(C, JY - 22, JY)
SX, SW = C - 230, 460
QW, QH, QG = 140, 34, 46
def stage(y, title, a, b):
    rect("v4", SX, y, SW, 92); text("t", C, y + 24, title)
    q = C - QW - QG/2
    mini("q", q, y + 40, QW, QH, a); mini("q", q + QW + QG, y + 40, QW, QH, b)
    path(f"M{q+QW},{y+57} H{q+QW+QG-1}"); text("tag", SX + SW - 14, y + 62, "× 3")
stage(JY, "LLM prompt: mark coarse categories", "Technology", "Whole / part / no")

# three answers
BY = JY + 92 + 56
bw = 250; bxs = [X0, C - bw/2, X0 + FW - bw]; bc = [x + bw/2 for x in bxs]
path(f"M{C},{JY+92} V{BY-28}", False)
path(f"M{bc[0]},{BY-28} H{bc[2]}", False)
for x in bc: down(x, BY - 28, BY)
pl = lambda s: f"{A[(s,'cpc')]} CPC subclasses + {A[(s,'oa')]} subfields"
box("box", bxs[0], BY, bw, 76, "Whole", ["3 of 3 runs", pl("whole")])
box("chosen", bxs[1], BY, bw, 76, "Part", ["≥ 2 of 3 runs, not all whole", pl("part")])
box("pr", bxs[2], BY, bw, 76, "No", ["marked by 0 or 1 run", "dropped"])

# candidates of stage B: everything inside "part" + the choices of v1 and v3.1
PY = BY + 76 + 30
down(C, BY + 76, PY)
FRW = 330
rect("box", C - FRW/2, PY, FRW, 132)
text("t", C, PY + 26, f"{len(scB):,} candidates")
o.append(f'<rect class="q" x="{C-60}" y="{PY+42}" width="120" height="74"/>')
for r in range(3):
    for k in range(5):
        cx_, cy_ = C - 42 + k*21, PY + 59 + r*20
        o.append(f'<rect class="q" x="{cx_-6}" y="{cy_-6}" width="12" height="12"/>' if k < 2 else f'<circle class="q" cx="{cx_}" cy="{cy_}" r="6"/>')
text("qss", C - 112, PY + 76, "topics"); text("qss", C + 112, PY + 76, "CPC groups")
# earlier profiles join from the right
ex = bxs[2]
for (t, c), y in zip((("Profile v1", "v1"), ("Profile v3.1", "v3")), (PY + 26, PY + 74)):
    mini(c, ex + 70, y, bw - 70, 34, t); path(f"M{ex+70},{y+17} H{ex+30}", False)
path(f"M{ex+30},{PY+43} V{PY+91}", False); path(f"M{ex+30},{PY+67} H{C+FRW/2+1}")
text("qss", ex + 70 + (bw - 70)/2, PY + 126, f"{prior} of the candidates")

J2 = PY + 132 + 30
down(C, PY + 132, J2)
stage(J2, "LLM judge: score the candidates", "Candidate", "Score 0–3")
K2 = J2 + 92 + 30
down(C, J2 + 92, K2)
box("box", C - 165, K2, 330, 60, f"{kept} kept", ["score ≥ 2 in ≥ 2 of 3 runs"])

# profile v4: core (all 3 runs) inside broad (>= 2 of 3 runs)
RY = K2 + 60 + 36
path(f"M{bc[0]},{BY+76} V{RY-1}"); down(C, K2 + 60, RY)
RH = 312
rect("out1", X0, RY, FW, RH)
core = [r for r in prof if r["tier"] == "core"]
text("t", C, RY + 28, "Profile v4")
text("sl", X0 + 26, RY + 58, "items per technology: core = kept by all 3 runs, broad = core + kept by 2 of 3 runs")
ty = RY + 72
for i, t in enumerate(TECH):
    k = str(i + 1)
    rect("unst" if i == 2 else "q", tx[i], ty, cw, 106)
    text("qb", tc[i], ty + 22, t)
    rect("v4t", tx[i] + 14, ty + 34, cw - 28, 28); text("qs", tc[i], ty + 52, f"core {sum(r['tech_id'] == k for r in core)}")
    text("qs", tc[i], ty + 86, f"broad {sum(r['tech_id'] == k for r in prof)}")
text("sl", X0 + 26, ty + 138, "reported on separate lines")
n = lambda line, rows: sum(r["report_line"] == line for r in rows)
lw = (FW - 52 - 32)/3
for k, (t, line) in enumerate((("Main", "main"), ("Specialty chemicals", "Specialty chemicals"), ("C10M lubricants", "C10M lubricants"))):
    x = X0 + 26 + k*(lw + 16)
    rect("unst" if k else "chosen", x, ty + 150, lw, 62)
    text("t", x + lw/2, ty + 174, t); text("s", x + lw/2, ty + 196, f"core {n(line, core)}, broad {n(line, prof)}")
text("s", C, RY + RH + 22, f"all items: core {len(core)}, broad {len(prof)}; a technology may share items with another; dashed = apart from the main line")
H = RY + RH + 42
style = '''<defs>
<marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#222"/></marker>
<style>
text { font-family: Helvetica, Arial, "DejaVu Sans", sans-serif; }
.box { fill: #fff; stroke: #222; stroke-width: 1.5; }
.v4 { fill: #8fa8e0; stroke: #2f4b8f; stroke-width: 2; }
.v4t { fill: #8fa8e0; stroke: #2f4b8f; stroke-width: 1.2; }
.v1 { fill: #f8dfa6; stroke: #c27c00; stroke-width: 1.5; }
.v3 { fill: #c2e4f7; stroke: #0072b2; stroke-width: 1.5; }
.pr { fill: #fff; stroke: #999; stroke-width: 1.5; stroke-dasharray: 6 4; }
.unst { fill: #fff; stroke: #222; stroke-width: 1.5; stroke-dasharray: 6 4; }
.chosen { fill: #fff; stroke: #111; stroke-width: 3; }
.out1 { fill: #fff; stroke: #222; stroke-width: 2.5; }
.q { fill: #fff; stroke: #222; stroke-width: 1.2; }
.qs { font-size: 12.5px; fill: #222; text-anchor: middle; }
.qb { font-size: 12.5px; font-weight: 700; fill: #111; text-anchor: middle; }
.qss { font-size: 11.5px; fill: #555; text-anchor: middle; }
.sm { font-size: 12.5px; fill: #555; text-anchor: middle; paint-order: stroke; stroke: #fff; stroke-width: 4px; }
.sl { font-size: 12px; fill: #555; }
.th { font-size: 16px; font-weight: 700; fill: #111; text-anchor: middle; }
.t { font-size: 15px; font-weight: 700; fill: #111; text-anchor: middle; }
.s { font-size: 12.5px; fill: #555; text-anchor: middle; }
.bt { font-size: 15px; font-weight: 700; fill: #222; }
.tag { font-size: 12.5px; font-weight: 700; fill: #111; text-anchor: end; }
.ln { fill: none; stroke: #222; stroke-width: 1.5; }
</style></defs>'''
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(
    [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
     "<title>Technology profile v4, NEO-SMART (draft)</title>", style, '<rect width="100%" height="100%" fill="#fff"/>'] + o + ["</svg>"]))
print(W, H)
