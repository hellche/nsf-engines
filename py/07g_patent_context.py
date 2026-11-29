"""Step 7g. Patents beside the core base of NEO-SMART: one of its two conditions fails. Context, not the base.

All have the first CPC code in the core (profile v4) and are not welding (code B23K, or owner Lincoln Electric).
  partner_outside_region   owned by a partner, no inventor in the Engine's counties
  partner_region_unknown   owned by a partner, the patent has no inventor location
  region_not_partner       an inventor in the counties, no partner among the owners
Aliases (data/manual/assignee_aliases.csv) are known only for patents with an inventor in the counties or a partner name, so
partner_outside_region is a lower bound. NAMESAKES: partners whose patents belong to another firm with the same name.
Also: data/processed/core_base/patents_missed_b60c1.csv   patents of partners with an inventor in the counties whose first code is B60C1
(tyres characterised by the chemical composition), a code outside the core; has_c08 = a polymer code (C08) is among the others
Input:  profile_v4_core/patents_engine.csv, tech_profile_v4.csv, assignee_aliases.csv, PATENT_DIR/raw/g_cpc_current.tsv.zip
Output: data/processed/core_base/patents_context.csv
        data/processed/core_base/partner_patents.csv   partner: found (any topic, any place), in_base, outside_region, region_unknown, other
Run:    PATENT_DIR=... python3 py/07g_patent_context.py
"""
import csv, os, re, subprocess, tempfile, unicodedata
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[1]; N = "NEO-SMART"; NAMESAKES = {"ASM International"}
PD = os.environ.get("PATENT_DIR", "/Users/elenachechik/Desktop/india/data")
rd = lambda p: list(csv.DictReader(open(R / "data" / p, encoding="utf-8")))
def norm(x):   # as in R/06b_patents.R
    x = unicodedata.normalize("NFKD", x or "").encode("ascii", "ignore").decode().lower().replace("&", " and ")
    x = re.sub("[^a-z0-9 ]", " ", x)
    return " ".join(re.sub(r"\b(the|inc|incorporated|corp|corporation|company|co|llc|l l c|ltd|limited|lp|plc|llp)\b", "", x).split())
alias = {norm(a["assignee_key"]): a["partner"] for a in rd("manual/assignee_aliases.csv") if a["engine_name"] == N}
pe = [x for x in rd("processed/profile_v4_core/patents_engine.csv") if x["engine_name"] == N]
for x in pe:
    s = {y for y in (x["partner_matched"] or "").split("; ") if y and y != "NA"}
    s |= {alias[norm(a)] for a in (x["assignees"] or "").split(";") if norm(a) in alias}
    x["P"] = {"Lubrizol Corporation" if y == "The Lubrizol Corporation" else y for y in s} - {N} - NAMESAKES
with tempfile.NamedTemporaryFile("w", delete=False) as f: f.write("\n".join({x["patent_id"] for x in pe}) + "\n")
cmd = (f"unzip -p '{PD}/raw/g_cpc_current.tsv.zip' | awk -F'\\t' 'NR==FNR{{a[$1];next}}{{p=$1;gsub(/\"/,\"\",p);"
       f" if(p in a && ($2+0==0 || $5 ~ /B23K|C08/)) print p\"\\t\"$2\"\\t\"$5\"\\t\"$6}}' {f.name} -")
first, weld, c08 = {}, set(), set()
for l in subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True).stdout.replace('"', "").splitlines():
    p, s, c, g = l.split("\t")
    if c == "B23K": weld.add(p)
    if c.startswith("C08"): c08.add(p)
    if s == "0": first.setdefault(p, (c, g))
C = [p for p in rd("processed/tech_profile_v4.csv") if p["tier"] == "core" and p["kind"] == "cpc"]
sub = {p["item_id"] for p in C if p["level"] == "subclass"}; grp = {p["item_id"].split("/")[0] for p in C if p["level"] == "group"}
out, inside = [], set()
for x in pe:
    c = first.get(x["patent_id"])
    if not c or not (c[0] in sub or c[1].split("/")[0] in grp) or x["patent_id"] in weld or "Lincoln Electric" in x["P"]: continue
    r = x["invented_in_region"]
    if x["P"] and r == "TRUE": inside.add(x["patent_id"]); continue
    g = ("partner_region_unknown" if r not in ("TRUE", "FALSE") else "partner_outside_region") if x["P"] else \
        "region_not_partner" if r == "TRUE" else None
    if g: out.append([g, x["patent_id"], x["grant_year"], x["assignees"], "; ".join(sorted(x["P"])), c[1]])
base = {x["patent_id"] for x in rd("processed/core_base/patents.csv") if x["in_base"] == "TRUE"}
assert inside == base, (len(inside), len(base), len(inside ^ base))
with open(R / "data/processed/core_base/patents_context.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["group", "patent_id", "grant_year", "assignees", "partners", "first_code"]); w.writerows(sorted(out))
miss = [[x["patent_id"], x["grant_year"], x["assignees"], "; ".join(sorted(x["P"])), first[x["patent_id"]][1], x["patent_id"] in c08]
        for x in pe if x["P"] and x["invented_in_region"] == "TRUE" and first.get(x["patent_id"], ("", ""))[1].startswith("B60C1/") and x["patent_id"] not in weld]
with open(R / "data/processed/core_base/patents_missed_b60c1.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["patent_id", "grant_year", "assignees", "partners", "first_code", "has_c08"]); w.writerows(sorted(miss))
print("B60C1", len(miss), "with C08", sum(m[5] for m in miss), Counter(m[3] for m in miss))
cnt = {}
grp_of = {o[1]: o[0] for o in out}
for x in pe:
    for p in x["P"]:
        c = cnt.setdefault(p, Counter()); c["found"] += 1
        c["in_base" if x["patent_id"] in base else grp_of.get(x["patent_id"], "other")] += 1
with open(R / "data/processed/core_base/partner_patents.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["partner", "org_class", "found", "in_base", "outside_region", "region_unknown", "other"])
    cls = {p["partner"]: p["org_class"] for p in rd("processed/partners.csv") if p["engine_name"] == N}
    for p, c in sorted(cnt.items(), key=lambda q: (-q[1]["in_base"], -q[1]["found"])):
        w.writerow([p, cls.get(p, ""), c["found"], c["in_base"], c["partner_outside_region"], c["partner_region_unknown"], c["other"]])
print("base", len(base), Counter(o[0] for o in out), "unique", len({o[1] for o in out}))
