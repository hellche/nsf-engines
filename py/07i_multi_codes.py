"""Step 7i. How many works of the core base carry more than one core code, and what technology the main code hides.

A work's technology is that of its main code only (primary topic of a paper, first CPC code of a patent). Here all its core codes
are read. A code in a whole subclass and in a group of another technology belongs to both.
Output: data/processed/core_base/multi_codes.csv     measure, papers, patents
        data/processed/core_base/hidden_ai.csv       technology of the main topic of papers whose AI/ML topic is secondary
        data/processed/core_base/ai_patents.csv      US patents with the AI/ML core codes
Run:    PATENT_DIR=... python3 py/07i_multi_codes.py
"""
import csv, json, os, subprocess, tempfile
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[1]; O = R / "data/processed/core_base"
Z = os.environ.get("PATENT_DIR", "/Users/elenachechik/Desktop/india/data") + "/raw/g_cpc_current.tsv.zip"
rd = lambda p: list(csv.DictReader(open(R / "data/processed" / p, encoding="utf-8")))
core = [p for p in rd("tech_profile_v4.csv") if p["tier"] == "core"]
G, S = defaultdict(set), defaultdict(set)
for p in core: (S if p["level"] == "subclass" else G)[p["item_id"].split("/")[0]].add(p["tech_label"])
tech = lambda g: S.get(g[:4], set()) | G.get(g, set())
AI = "AI/ML for materials design"
def tally(rows):   # rows: (number of core codes, technologies of the main code, technologies of all core codes)
    return [len(rows), sum(n == 1 for n, _, _ in rows), sum(n > 1 for n, _, _ in rows), sum(len(m) > 1 for _, m, _ in rows),
            sum(bool(a - m) for _, m, a in rows)]
J = {w["id"].split("/")[-1]: w for w in json.load(open(R / "data/raw/openalex_works/inst_neo-smart__v4_core.json", encoding="utf-8"))}
P, hidden, shown = [], Counter(), 0
for x in rd("core_base/papers.csv"):
    ids = [i for i in (t["id"].split("/")[-1] for t in J[x["work_id"]]["topics"]) if i in G]
    m, a = G[x["topic_id"]], set().union(*(G[i] for i in ids)); P.append((len(ids), m, a)); shown += AI in m
    if AI in a - m: hidden["; ".join(sorted(m))] += 1
B = {x["patent_id"]: x for x in rd("core_base/patents.csv") if x["in_base"] == "TRUE"}
with tempfile.NamedTemporaryFile("w", delete=False) as f: f.write("\n".join(B) + "\n")
run = lambda c: subprocess.run(c, shell=True, capture_output=True, text=True, check=True).stdout.replace('"', "").splitlines()
codes = defaultdict(set)
for l in run(f"unzip -p '{Z}' | awk -F'\\t' 'NR==FNR{{a[$1];next}}{{p=$1;gsub(/\"/,\"\",p); if(p in a) print p\"\\t\"$6}}' {f.name} -"):
    p, g = l.split("\t"); codes[p].add(g.split("/")[0])
T = []
for i, x in B.items():
    h = {g for g in codes[i] if tech(g)}
    T.append((len({g[:4] if g[:4] in S else g for g in h}), tech(x["first_code"].split("/")[0]), set().union(*(tech(g) for g in h))))
names = ["Works in the base", "One core code", "Two or more core codes", "Main code belongs to two technologies",
         "All core codes together would add a technology"]
with open(O / "multi_codes.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["measure", "papers", "patents"]); w.writerows(zip(names, tally(P), tally(T)))
with open(O / "hidden_ai.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["main_technology", "papers"]); w.writerow(["AI/ML itself", shown]); w.writerows(hidden.most_common())
ai = {c.split("/")[0] for c in (p["item_id"] for p in core if p["tech_label"] == AI and p["kind"] == "cpc")}
pos = {}
for l in run(f"unzip -p '{Z}' | awk -F'\\t' '{{g=$6;gsub(/\"/,\"\",g);sub(/\\/.*/,\"\",g); if(g ~ /^({'|'.join(sorted(ai))})$/){{p=$1;gsub(/\"/,\"\",p); print p\"\\t\"$2}}}}'"):
    p, s = l.split("\t")
    if p.isdigit() and 10881042 <= int(p) <= 12514138: pos[p] = min(int(s), pos.get(p, 999))     # grants of 2021-2025
with open(O / "ai_patents.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["measure", "patents"])
    w.writerows([["codes: " + ", ".join(sorted(ai)), ""], ["all US patents 2021-2025 with these codes", len(pos)], ["of them as the first code", sum(v == 0 for v in pos.values())],
                 ["patents of the base with these codes", len(set(pos) & set(B))]])
print(*zip(names, tally(P), tally(T)), sep="\n"); print("AI papers", shown, "hidden", sum(hidden.values()), hidden); print(len(pos), sum(v == 0 for v in pos.values()), len(set(pos) & set(B)))
