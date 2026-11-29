# Two tables of the profile v4 core (NEO-SMART): OpenAlex topics and CPC codes, one row per technology x code.
# Output: data/processed/core_base/codes_openalex.csv, codes_cpc.csv and reports/drafts/core_codes_tables.html
# Run: python3 reports/drafts/core_codes_tables.py
import csv, html, re
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; D = R / "data/processed"
rd = lambda p: list(csv.DictReader(open(D / p, encoding="utf-8")))
prof = [r for r in rd("tech_profile_v4.csv") if r["tier"] == "core"]
order = {"1": "Metals", "2": "Polymers", "3": "Chemicals", "4": "Coatings", "5": "Life cycle", "6": "AI/ML"}
why = lambda r: r["basis"] if r["basis"].startswith("added") else "whole section" if "stage A" in r["basis"] else "score " + "/".join(r[f"score{k}"][:1] for k in (1, 2, 3))
def rows(kind):
    out = []
    for r in prof:
        if r["kind"] != kind: continue
        out.append([order[r["tech_id"]], r["item_id"], r["item_title"], "whole subclass" if r["level"] == "subclass" else r["level"], why(r), r["tech_id"]])
    return sorted(out, key=lambda x: (x[5], x[3] != "whole subclass", re.sub(r"\d+", lambda m: m.group().zfill(6), x[1])))
def save(name, rs):
    with open(D / "core_base" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["technology", "code", "title", "level", "basis"]); w.writerows(r[:5] for r in rs)
oa, cpc = rows("oa"), rows("cpc")
save("codes_openalex.csv", oa); save("codes_cpc.csv", cpc)
def table(i, rs):
    b = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in r[:5]) + "</tr>" for r in rs)
    return f'<section id="{i}"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in ("Technology", "Code", "Title", "Level", "Basis")) + f"</tr></thead><tbody>{b}</tbody></table></section>"
u = lambda rs: len({r[1] for r in rs})
page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NEO-SMART core codes</title>
<style>body{{font:14px/1.45 Helvetica,Arial,sans-serif;margin:24px;color:#111;background:#fff}}h1{{font-size:20px}}
table{{border-collapse:collapse;width:100%}}th,td{{border-bottom:1px solid #ccc;padding:6px 8px;text-align:left;vertical-align:top}}
th{{position:sticky;top:0;background:#8fa8e0}}td:nth-child(2){{white-space:nowrap;font-weight:700}}
nav button,select,input{{font:inherit;padding:6px 12px;border:1px solid #2f4b8f;background:#fff;margin:0 8px 12px 0}}button.on{{background:#8fa8e0}}section{{display:none}}section.on{{display:block}}</style>
<h1>NEO-SMART, profile v4 core: {len(oa)+len(cpc)} codes</h1>
<nav><button data-t="oa">OpenAlex topics ({len(oa)})</button><button data-t="cpc">CPC patent codes ({len(cpc)})</button>
<select id="f" aria-label="Technology"><option value="">All technologies</option>{"".join(f"<option>{t}</option>" for t in order.values())}</select><input id="q" placeholder="Search" aria-label="Search"><span id="n"></span></nav>
{table("oa", oa)}{table("cpc", cpc)}
<p>One row per technology and code: {u(oa)} different topics and {u(cpc)} different CPC codes. Basis: whole section in all 3 runs, or the scores of the 3 runs. A code shared by technologies repeats.</p>
<script>let t="oa";const $=s=>document.querySelectorAll(s);function go(){{$("section").forEach(s=>s.classList.toggle("on",s.id==t));$("button").forEach(b=>b.classList.toggle("on",b.dataset.t==t));let k=0;$("#"+t+" tbody tr").forEach(r=>{{const ok=(!f.value||r.cells[0].textContent==f.value)&&r.textContent.toLowerCase().includes(q.value.toLowerCase());r.hidden=!ok;k+=ok}});n.textContent=k+" rows"}}
const f=document.getElementById("f"),q=document.getElementById("q"),n=document.getElementById("n");$("button").forEach(b=>b.onclick=()=>{{t=b.dataset.t;go()}});f.onchange=q.oninput=go;go()</script></html>'''
(R / "reports/drafts/core_codes_tables.html").write_text(page, encoding="utf-8")
print(len(oa), u(oa), len(cpc), u(cpc), Counter(r[0] for r in oa), Counter(r[0] for r in cpc))
