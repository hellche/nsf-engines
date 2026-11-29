# Simplified diagram of technology profile v4 (NEO-SMART); the full one is tech_profile_v4_diagram.py. Not on the site.
# Run: python3 reports/drafts/tech_profile_v4_simple.py reports/drafts/tech_profile_v4_simple.svg
import csv, html, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
prof = list(csv.DictReader(open(ROOT / "data/processed/tech_profile_v4.csv", encoding="utf-8")))
core = sum(r["tier"] == "core" for r in prof)
TECH = ["Metals", "Polymers", "Chemicals", "Coatings", "Life cycle", "AI/ML"]
W, X0, o = 720, 30, []
FW, C = W - 2*X0, W/2
def rect(c, x, y, w, h): o.append(f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}"/>')
def text(c, x, y, t): o.append(f'<text class="{c}" x="{x}" y="{y}">{html.escape(t)}</text>')
def path(d, arrow=True): o.append(f'<path class="ln" d="{d}"' + (' marker-end="url(#a)"' if arrow else '') + '/>')
def down(x, y1, y2): path(f"M{x},{y1} V{y2-1}")
def box(c, x, y, w, h, t, sub=None):
    rect(c, x, y, w, h); text("t", x + w/2, y + (h/2 - 4 if sub else h/2 + 5), t)
    if sub: text("s", x + w/2, y + h/2 + 16, sub)
def judge(y, t):
    box("v4", C - 170, y, 340, 50, t); text("tag", C + 156, y + 30, "× 3")

box("box", C - 170, 20, 340, 50, "NEO-SMART grant text")
down(C, 70, 98)
rect("box", X0, 98, FW, 92); text("t", C, 122, "6 technologies")
w = 98; gap = (FW - 24 - 6*w)/5
for i, t in enumerate(TECH):
    x = X0 + 12 + i*(w + gap); rect("q", x, 138, w, 36); text("qs", x + w/2, 160, t)
down(C, 190, 218); judge(218, "LLM: coarse categories")
bw = 190; xs = [X0, C - bw/2, X0 + FW - bw]; cs = [x + bw/2 for x in xs]
path(f"M{C},268 V286", False); path(f"M{cs[0]},286 H{cs[2]}", False)
for x in cs: down(x, 286, 312)
box("box", xs[0], 312, bw, 50, "Whole"); box("box", xs[1], 312, bw, 50, "Part"); box("pr", xs[2], 312, bw, 50, "No")
down(C, 362, 390); judge(390, "LLM: score codes inside, 0–3")
# the whole categories join the profile directly, left of the judge
path(f"M{xs[0]+40},362 V467"); down(C, 440, 468)
rect("out", X0, 468, FW, 120); text("t", C, 494, f"Profile v4: {len(prof)} codes")
pw = 290
box("v4", C - pw - 10, 510, pw, 60, f"Core: {core}", "all 3 runs agree")
box("box", C + 10, 510, pw, 60, f"Broad: {len(prof)}", f"core + {len(prof)-core} less certain")
H = 608
style = '''<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#222"/></marker>
<style>
text { font-family: Helvetica, Arial, "DejaVu Sans", sans-serif; }
.box { fill: #fff; stroke: #222; stroke-width: 1.5; }
.v4 { fill: #8fa8e0; stroke: #2f4b8f; stroke-width: 2; }
.pr { fill: #fff; stroke: #999; stroke-width: 1.5; stroke-dasharray: 6 4; }
.out { fill: #fff; stroke: #222; stroke-width: 2.5; }
.q { fill: #fff; stroke: #222; stroke-width: 1.2; }
.qs { font-size: 12.5px; fill: #222; text-anchor: middle; }
.t { font-size: 15px; font-weight: 700; fill: #111; text-anchor: middle; }
.s { font-size: 12.5px; fill: #333; text-anchor: middle; }
.tag { font-size: 13px; font-weight: 700; fill: #111; text-anchor: end; }
.ln { fill: none; stroke: #222; stroke-width: 1.5; }
</style></defs>'''
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(
    [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
     "<title>Technology profile v4, NEO-SMART (simplified)</title>", style, '<rect width="100%" height="100%" fill="#fff"/>'] + o + ["</svg>"]))
