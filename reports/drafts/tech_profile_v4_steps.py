# Diagram of technology profile v4 core (NEO-SMART) with the steps named, and the two classification trees below.
# Run: python3 reports/drafts/tech_profile_v4_steps.py reports/drafts/tech_profile_v4_steps.svg
# Slide version (no "v4" header and no arrow from it): add --pres, e.g.
#   python3 reports/drafts/tech_profile_v4_steps.py reports/drafts/tech_profile_v4_steps_v2_pres.svg --pres
# All numbers are counted from the data files. v4 fill #8fa8e0 is at least dE 20 from the v1 and v3.1 fills in
# normal vision and in protan-, deutan- and tritanopia (Machado 2009).
import csv, html, sys
PRES = "--pres" in sys.argv
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
read = lambda f: list(csv.DictReader(open(ROOT / "data" / f, encoding="utf-8")))
prof, stA, scB = (read(f"processed/{f}") for f in ("tech_profile_v4.csv", "tech_v4_a_consensus.csv", "tech_v4_b_scores.csv"))
A = Counter((r["status"], r["kind"]) for r in stA)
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
    for i, l in enumerate(lines): text("si" if l.startswith("(") else "s", x + w/2, y + 44 + i*17, l)
def mini(c, x, y, w, h, t): rect(c, x, y, w, h); text("qs", x + w/2, y + h/2 + 4, t)

# header; award -> technologies (one row)
def right(x1, x2, y): path(f"M{x1},{y} H{x2-1}")
def step_label(x, y, t): text("stp", x, y, t)
R_ = X0 + FW
if not PRES: rect("v4", X0, 20, FW, 36); text("th", C, 44, "v4: LLM top-down, no limit per technology (NEO-SMART only)")
AY, AH = 88, 84
AW = 206
box("box", X0, AY, AW, AH, "1 NSF award: NEO-SMART", ["title + abstract", "(NSF website)"])
o[-1] = o[-1].replace('class="si"', 'class="s"')
if not PRES: down(X0 + AW/2, 56, AY)
TX = X0 + AW + 34
right(X0 + AW, TX, AY + AH/2)
rect("box", TX, AY, R_ - TX, AH)
text("bt", TX + 14, AY + 24, "6 technologies of the grant")
tw_ = (R_ - TX - 28 - 5*8)/6
for k, t in enumerate(TECH): mini("q", TX + 14 + k*(tw_ + 8), AY + 38, tw_, 32, t)
step_label(TX, AY - 9, "Step 1")

# coarse categories -> Step 2
QW, QH, QG = 126, 32, 40
SH = 80
def stage(x, w, y, title, a, b):
    rect("v4", x, y, w, SH); text("t", x + w/2, y + 23, title)
    q = x + w/2 - QW - QG/2 - 8
    mini("q", q, y + 36, QW, QH, a); mini("q", q + QW + QG, y + 36, QW, QH, b)
    path(f"M{q+QW},{y+52} H{q+QW+QG-1}"); text("tag", x + w - 8, y + 57, "× 3")
JY = AY + AH + 30
JX, JW = C - 185, 370
box("box", X0, JY + 2, AW, 76, "Coarse categories", ["652 CPC subclasses", "250 OpenAlex subfields"])
right(X0 + AW, JX, JY + SH/2)
down(C, AY + AH, JY)
stage(JX, JW, JY, "LLM prompt: mark coarse categories", "Technology", "Whole / part / no")
step_label(JX, JY - 9, "Step 2")

# three answers
BY, BH = JY + SH + 34, 74
bw = 250; bxs = [X0, C - bw/2, R_ - bw]; bc = [x + bw/2 for x in bxs]
path(f"M{C},{JY+SH} V{BY-17}", False)
path(f"M{bc[0]},{BY-17} H{bc[2]}", False)
for x in bc: down(x, BY - 17, BY)
pl = lambda s: f"{A[(s,'cpc')]} CPC subclasses + {A[(s,'oa')]} subfields"
box("box", bxs[0], BY, bw, BH, "Whole", ["3 of 3 runs", pl("whole")])
box("chosen", bxs[1], BY, bw, BH, "Part", ["≥ 2 of 3 runs, not all whole", pl("part")])
box("pr", bxs[2], BY, bw, BH, "No", ["marked by 0 or 1 run", "dropped"])

# candidates -> Step 3 (one row)
PY = BY + BH + 30
K = Counter(r["kind"] for r in scB)
CX_, CW_ = X0 + 70, 366
box("box", CX_, PY, CW_, SH, f"{len(scB):,} candidates",
    [f"OpenAlex topics ({K['oa']:,}) + Patent CPC groups ({K['cpc']:,})",
     "(see what topics/groups, subfields/subclasses are below)"])
down(C, BY + BH, PY)
LX, LW = R_ - 366, 366
right(CX_ + CW_, LX, PY + SH/2)
stage(LX, LW, PY, "LLM judge: score the candidates", "Candidate", "Score 0–3")
step_label(LX, PY - 9, "Step 3")

# core profile, with the check against the v3.1 embeddings beside it
core = [r for r in prof if r["tier"] == "core"]
LC = Counter(r["level"] for r in core)
# main groups inside the whole subclasses, as in py/05v1a_level_files.py (without indexing groups 2000+ and 99/00)
import gzip, re
whole_sc = {r["item_id"] for r in core if r["level"] == "subclass"}
with gzip.open(ROOT / "data/reference/cpc_titles_202608.csv.gz", "rt", encoding="utf-8") as fh:
    inside = sum(1 for r in csv.DictReader(fh) if r["kind"] == "main_group" and r["code"][:4] in whole_sc
                 and int(re.match(r"[A-HY]\d\d[A-Z](\d+)/", r["code"]).group(1)) < 2000
                 and "/".join(r["code"][4:].split("/")[:1]) != "99")
tw = sum("whole subfield" in r["basis"] for r in core)
na = sum(r["basis"].startswith("added") for r in core)
RY, RH = PY + SH + 38, 106
EW = 262
OW = FW - EW - 34
WX = X0 + 36                                   # whole categories go straight down, left of the candidates
path(f"M{WX},{BY+BH} V{RY-1}"); down(LX + 40, PY + SH, RY)
rect("out1", X0, RY, OW, RH)
OC = X0 + OW/2
n_codes = len({r["item_id"] for r in core})   # a code of two technologies counts once
text("t", OC, RY + 26, f"Core: {n_codes} codes ({len(core)} code–technology pairs)")
text("s", OC, RY + 49, f"CPC: {LC['subclass']} whole subclasses ({inside} groups inside) + {LC['group']} groups")
text("s", OC, RY + 70, f"OpenAlex: {LC['topic']} topics = {tw} from {A[('whole','oa')]} whole subfields")
text("s", OC, RY + 88, f"+ {LC['topic']-tw-na} scored topics + {na} added after the check")
step_label(WX + 12, RY - 11, "Step 4")
chk = read("manual/tech_v4_embedding_check.csv")
EX = R_ - EW
path(f"M{EX},{RY+RH/2} H{X0+OW+2}")
box("v3", EX, RY, EW, RH, "Check with v3.1 embeddings",
    ["geometric closeness: what did v4 miss?", "top 100 per v3.1 technology and kind: 800", f"{len(chk)} not in the core; LLM check (Claude,",
     f"titles + sampled papers): {na} topics added"])

# classification trees: an indented outline, one line per level; the steps stand in a column on the right
def tree(y0, title, rows):
    text("bt", X0, y0, title)
    y, last = y0 + 34, {}
    for depth, code, label, mark, step in rows:
        x = X0 + 12 + depth*30
        if depth:
            px = X0 + 12 + (depth - 1)*30 + 8
            path(f"M{px},{last[depth-1]+8} V{y-4} H{x-6}", False)
        cls = {0: "q", 1: "v4", 2: "pr"}[mark]   # taken: filled, not taken: dashed
        w = 26 + 7.4*len(code) if code else 0
        if code:
            rect(cls, x, y - 18, w, 27); text("cd", x + w/2, y, code)
        else:
            w = 22 + 7.2*len(label); rect(cls, x, y - 18, w, 27); text("cd", x + w/2, y, label)
        if code: text("sl2", x + w + 12, y, label)
        if step: text("stp2", X0 + FW, y, step)
        last[depth] = y
        y += 36
    return y
T1 = RY + RH + 50
e1 = tree(T1, "CPC (patents)", [
    (0, "C", "Section: Chemistry; metallurgy", 0, ""),
    (1, "C22", "Class: Metallurgy", 0, ""),
    (2, "C22C", "SUBCLASS: Alloys", 1, "Step 2: whole (Metals)"),
    (3, "C22C38/00", "Group: Ferrous alloys", 0, "included with the subclass"),
    (4, "C22C38/18", "Subgroup: containing chromium", 0, "included with the subclass"),
    (1, "C23", "Class: Coating metallic material", 0, ""),
    (2, "C23C", "SUBCLASS: Coating metallic material", 0, "Step 2: part (Coatings)"),
    (3, "C23C2/00", "GROUP: Hot-dipping in molten material", 1, "Step 3: scores 3, 3, 3, taken"),
    (4, "C23C2/06", "Subgroup: Zinc or cadmium", 0, "included with the group")])
T2 = e1 + 36
e2 = tree(T2, "OpenAlex (papers)", [
    (0, "", "Domain: Physical Sciences", 0, ""),
    (1, "", "Field: Materials Science", 0, ""),
    (2, "", "SUBFIELD: Metals and Alloys", 1, "Step 2: whole (Metals)"),
    (3, "", "Topic: Iron and Steelmaking Processes", 0, "included with the subfield"),
    (2, "", "SUBFIELD: Surfaces, Coatings and Films", 0, "Step 2: part (Coatings)"),
    (3, "", "TOPIC: High-Temperature Coating Behaviors", 1, "Step 3: scores 3, 3, 3, taken"),
    (3, "", "TOPIC: Nanofabrication and Lithography Techniques", 2, "Step 3: scores 0, 0, 0, not taken")])
H = e2 + 6
style = '''<defs>
<marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#222"/></marker>
<style>
text { font-family: Helvetica, Arial, "DejaVu Sans", sans-serif; }
.v3 { fill: #c2e4f7; stroke: #0072b2; stroke-width: 2; }
.box { fill: #fff; stroke: #222; stroke-width: 1.5; }
.v4 { fill: #8fa8e0; stroke: #2f4b8f; stroke-width: 2; }
.v4t { fill: #8fa8e0; stroke: #2f4b8f; stroke-width: 1.2; }
.pr { fill: #fff; stroke: #999; stroke-width: 1.5; stroke-dasharray: 6 4; }
.unst { fill: #fff; stroke: #222; stroke-width: 1.5; stroke-dasharray: 6 4; }
.chosen { fill: #fff; stroke: #111; stroke-width: 3; }
.out1 { fill: #fff; stroke: #222; stroke-width: 2.5; }
.q { fill: #fff; stroke: #222; stroke-width: 1.2; }
.qs { font-size: 12.5px; fill: #222; text-anchor: middle; }
.qb { font-size: 12.5px; font-weight: 700; fill: #111; text-anchor: middle; }
.qss { font-size: 11.5px; fill: #555; text-anchor: middle; }
.stp { font-size: 15px; font-weight: 700; fill: #2f4b8f; }
.stp2 { font-size: 13px; font-weight: 700; fill: #2f4b8f; text-anchor: end; }
.cd { font-size: 12.5px; font-weight: 700; fill: #111; text-anchor: middle; }
.sl2 { font-size: 13px; fill: #222; }
.sm { font-size: 12.5px; fill: #555; text-anchor: middle; paint-order: stroke; stroke: #fff; stroke-width: 4px; }
.sl { font-size: 12px; fill: #555; }
.th { font-size: 16px; font-weight: 700; fill: #111; text-anchor: middle; }
.t { font-size: 15px; font-weight: 700; fill: #111; text-anchor: middle; }
.s { font-size: 12.5px; fill: #555; text-anchor: middle; }
.si { font-size: 12.5px; font-style: italic; fill: #555; text-anchor: middle; }
.bt { font-size: 15px; font-weight: 700; fill: #222; }
.tag { font-size: 12.5px; font-weight: 700; fill: #111; text-anchor: end; }
.ln { fill: none; stroke: #222; stroke-width: 1.5; }
</style></defs>'''
Y0 = 60 if PRES else 0
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(
    [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {Y0} {W} {H - Y0}" width="{W}" height="{H - Y0}">',
     "<title>Technology profile v4, NEO-SMART core, steps and trees</title>", style, '<rect width="100%" height="100%" fill="#fff"/>'] + o + ["</svg>"]))
print(W, H)
