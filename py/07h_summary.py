"""Step 7h. NEO-SMART technology in numbers: every number of the summary and rule tables, counted from the data files.

Output: data/processed/core_base/summary.csv            measure, value
        reports/drafts/neo_smart_technology_tables.md   summary, full rule, short rule (appendix slide)
        reports/drafts/neo_smart_technology_tables.html the same, to copy into slides
Precision: one judgement by a language model, not blind. Intervals: Wilson (patents); stratified normal (papers: with and
without a leading researcher, weighted by the size of the two groups).
Run:    python3 py/07h_summary.py
"""
import csv, html, math
from pathlib import Path
R = Path(__file__).resolve().parents[1]
rd = lambda p: list(csv.DictReader(open(R / "data" / p, encoding="utf-8")))
core = [r for r in rd("processed/tech_profile_v4.csv") if r["tier"] == "core"]
papers = rd("processed/core_base/papers.csv"); patents = [r for r in rd("processed/core_base/patents.csv") if r["in_base"] == "TRUE"]
ctx = rd("processed/core_base/patents_context.csv"); V = "about_the_grant_technologies"
assert all(r["in_base"] == "TRUE" for r in papers) and len({r["work_id"] for r in papers}) == len(papers)
n = {"technologies": len({r["tech_id"] for r in core}), "codes": len(core),
     "cpc_subclasses": sum(r["level"] == "subclass" for r in core), "cpc_groups": sum(r["level"] == "group" for r in core),
     "openalex_topics": sum(r["kind"] == "oa" for r in core), "papers": len(papers),
     "papers_with_leading_researcher": sum(r["leading_researcher"] == "TRUE" for r in papers),
     "leading_researchers": len(rd("processed/core_base/researchers.csv")), "patents": len(patents),
     "patents_without_tyres": sum(r["flag_tyres"] != "TRUE" for r in patents), "patents_c10m": len(rd("processed/core_base/patents_c10m.csv"))}
for g in ("partner_outside_region", "partner_region_unknown", "region_not_partner"): n["context_" + g] = sum(r["group"] == g for r in ctx)
def wilson(k, m, z=1.96):
    p = k/m; d = 1 + z*z/m; c = p + z*z/2/m; h = z*math.sqrt(p*(1-p)/m + z*z/4/m/m); return p, (c-h)/d, (c+h)/d
P1 = [r for r in rd("manual/core_base_precision_check.csv") if r["kind"] == "paper"]; P2 = rd("manual/core_base_precision_check_papers2.csv")
T = {r["id"]: r[V] for r in rd("manual/core_base_precision_check.csv") if r["kind"] == "patent" and r["flag_welding"] != "TRUE"}
T.update({r["patent_id"]: r[V] for r in rd("manual/core_base_precision_check_patents2.csv")})
w1 = n["papers_with_leading_researcher"] / n["papers"]; w2 = 1 - w1
p1, p2 = (sum(r[V] == "yes" for r in s)/len(s) for s in (P1, P2))
pp = w1*p1 + w2*p2; h = 1.96*math.sqrt(w1*w1*p1*(1-p1)/len(P1) + w2*w2*p2*(1-p2)/len(P2))
tk = sum(v == "yes" for v in T.values()); tp = wilson(tk, len(T))
n.update({"precision_papers": round(pp, 4), "precision_papers_low": round(pp-h, 4), "precision_papers_high": round(pp+h, 4),
          "precision_papers_checked": len(P1) + len(P2), "precision_patents": round(tp[0], 4), "precision_patents_low": round(tp[1], 4),
          "precision_patents_high": round(tp[2], 4), "precision_patents_checked": len(T), "precision_patents_on_topic": tk})
with open(R / "data/processed/core_base/summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["measure", "value"]); w.writerows(n.items())
ut = len({r['item_id'] for r in core if r['kind'] == 'oa'}); ug = len({r['item_id'] for r in core if r['level'] == 'group'})
pc = lambda x: f"{100*x:.0f}%"
codes = f"{n['cpc_subclasses']} whole CPC subclasses, {n['cpc_groups']} CPC groups, {n['openalex_topics']} OpenAlex topics"
summary = (["", "NEO-SMART"], [
    ["Technologies", n["technologies"]], ["Codes in the core", f"{n['codes']} ({codes})"],
    ["Papers in the base", f"{n['papers']}, of which {n['papers_with_leading_researcher']} have a leading researcher among the authors "
     f"({n['leading_researchers']} leading researchers: authors at a partner in the region with at least 5 of these papers)"],
    ["Patents in the base", f"{n['patents']} ({n['patents_without_tyres']} without tyres; welding removed)"],
    ["C10M lubricants, reported separately", f"{n['patents_c10m']} patents"],
    ["Precision, papers", f"{pc(pp)} ({len(P1)+len(P2)} checked, weighted; 95% interval {pc(pp-h)} to {pc(pp+h)})"],
    ["Precision, patents", f"{pc(tp[0])} ({tk} of {len(T)}; 95% interval {pc(tp[1])} to {pc(tp[2])})"]])
H = ["", "Papers", "Patents"]
full = (H, [
    ["Source", "OpenAlex", "PatentsView (inventors, places, CPC codes; owners 2021–23) and USPTO files (owners 2024–25)"],
    ["Document", "article, review, conference paper, book chapter", "granted US patent"],
    ["Years", "published August 2021 (five years before the award) to December 2025", "granted January 2021 to December 2025"],
    ["Code", f"primary topic is in the core ({ut} different topics; {n['openalex_topics']} counting a shared topic once per technology)",
     f"first CPC code is in the core ({n['cpc_subclasses']} whole subclasses; {ug} different groups, {n['cpc_groups']} counting a shared group once per technology)"],
    ["Other topics or codes", "do not matter", "do not matter, except welding: any code in B23K, or owner Lincoln Electric, is removed"],
    ["Link to the Engine", "at least one author gives a partner as affiliation on the paper", "at least one owner is a partner"],
    ["Partners searched", "7 research partners in the region: University of Akron, Case Western Reserve, NASA Glenn, Cleveland State, Kent State, Youngstown State, Walsh",
     "all 74 partners, including companies"],
    ["How a partner is found", "OpenAlex institution ID", "by name: exact after normalization; as a prefix if the name has 10 or more characters; plus a manual list of aliases"],
    ["Place", "by organization: the partner is in the region", "by person: at least one inventor lives in one of the 18 counties of Northeast Ohio"],
    ["Number and order of authors or inventors", "does not matter", "does not matter"],
    ["Mark, not a condition", f"leading researcher among the authors: {n['papers_with_leading_researcher']} of {n['papers']}",
     f"tyres (code B60C, or owner Bridgestone or Goodyear): {n['patents'] - n['patents_without_tyres']} of {n['patents']}"],
    ["Not included", "partners outside the region (Argonne, RTI, ReMADE); papers of companies (not searched)",
     f"partner, no inventor in the region ({n['context_partner_outside_region']}); partner, place unknown ({n['context_partner_region_unknown']}); "
     f"region, owner not a partner ({n['context_region_not_partner']})"],
    ["Counted", "each paper once", "each patent once"], ["Total", n["papers"], n["patents"]]])
short = (H, [
    ["Topic", "primary topic is in the core", "first CPC code is in the core"],
    ["Link to the Engine", "an author at a research partner", "owned by a partner"],
    ["Region", "the partner is in Northeast Ohio", "at least one inventor lives in Northeast Ohio (18 counties)"],
    ["Years", "Aug 2021 to 2025", "2021 to 2025"], ["Excluded", "", "welding"], ["Total", n["papers"], n["patents"]]])
NOTE = "Precision was judged once by a language model (Claude), not blind."
SEC = [("NEO-SMART technology: summary", summary, NOTE), ("Selection rule: full", full, ""), ("Selection rule: short (appendix slide)", short, "")]
md = lambda t: "\n".join(["| " + " | ".join(map(str, r)) + " |" for r in [t[0], ["---"]*len(t[0])] + t[1]])
(R / "reports/drafts/neo_smart_technology_tables.md").write_text("<!-- Made by py/07h_summary.py; do not edit by hand -->\n\n" +
    "\n\n".join(f"## {a}\n\n{md(t)}" + (f"\n\n{c}" if c else "") for a, t, c in SEC) + "\n", encoding="utf-8")
e = lambda v: html.escape(str(v))
tab = lambda t: "<table><thead><tr>" + "".join(f"<th>{e(c)}</th>" for c in t[0]) + "</tr></thead><tbody>" + "".join(
    "<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in t[1]) + "</tbody></table>"
(R / "reports/drafts/neo_smart_technology_tables.html").write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>NEO-SMART technology tables</title>'
    "<style>body{font:15px/1.4 Helvetica,Arial,sans-serif;margin:28px;max-width:980px;color:#111}table{border-collapse:collapse;width:100%}"
    "th,td{border:1px solid #999;padding:7px 10px;text-align:left;vertical-align:top}th{background:#8fa8e0}td:first-child{font-weight:700;width:20%}</style>" +
    "".join(f"<h2>{e(a)}</h2>{tab(t)}" + (f"<p>{e(c)}</p>" if c else "") for a, t, c in SEC) + "</html>", encoding="utf-8")
print(md(summary)); print(n)
