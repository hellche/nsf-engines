"""Step 7f. Two flags for the papers of the core base (they mark, they remove nothing), for the page "Known noise".

topic_score  OpenAlex's score of the primary topic (0-1)
weak_link    exactly one author is at a regional partner, that author also lists another institution, and there are
             other authors, none of them at a regional partner
Input:  data/raw/openalex_works/inst_neo-smart__v4_core.json, data/processed/core_base/papers.csv
Output: data/processed/core_base/paper_flags.csv, paper_flags_effect.csv (papers left if a flag were used as a filter
        before the rule "at least 5 papers per leading researcher")
Run:    python3 py/07f_paper_flags.py
"""
import csv, json
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[1]; C = R / "data/processed/core_base"
REG = set("I58956616 I149910238 I110152177 I102607778 I2799786008 I161203489 I180539885".split())   # as in R/07e_core_base.R
last = lambda v: v.split("/")[-1] if isinstance(v, str) else ""
J = {last(w["id"]): w for w in json.load(open(R / "data/raw/openalex_works/inst_neo-smart__v4_core.json", encoding="utf-8"))}
P = list(csv.DictReader(open(C / "papers.csv", encoding="utf-8")))
authors = lambda w: [(last(a["author"].get("id")), {last(i.get("id")) for i in (a["institutions"] or [])}) for a in w["authorships"]]
F = {}
for x in P:
    w = J[x["work_id"]]; A = authors(w); pa = [a for a in A if a[1] & REG]
    sc = w["primary_topic"].get("score")
    if not isinstance(sc, (int, float)):
        sc = next(t["score"] for t in w["topics"] if last(t["id"]) == x["topic_id"])
    F[x["work_id"]] = (round(sc, 4), len(pa) == 1 and bool(pa[0][1] - REG) and len(A) > 1)
def left(bad):
    W = defaultdict(set)
    for x in P:
        if x["work_id"] in bad: continue
        for k, i in authors(J[x["work_id"]]):
            if k and i & REG: W[k].add(x["work_id"])
    L = [k for k in W if len(W[k]) >= 5]
    return len(set().union(*(W[k] for k in L)))
base = {x["work_id"] for x in P if x["in_base"] == "TRUE"}
with open(C / "paper_flags.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["work_id", "in_base", "topic_score", "weak_link"])
    w.writerows([x["work_id"], x["in_base"], *F[x["work_id"]]] for x in P)
tests = [("Topic score below 0.3", lambda v: v[0] < .3), ("Topic score below 0.5", lambda v: v[0] < .5),
         ("Weak link to the partner", lambda v: v[1]), ("Score below 0.3 or weak link", lambda v: v[0] < .3 or v[1])]
assert left(set()) == len(base)
with open(C / "paper_flags_effect.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["flag", "papers_flagged", "papers_left"])
    for n, t in tests:
        bad = {k for k, v in F.items() if t(v)}; w.writerow([n, len(bad & base), left(bad)]); print(n, len(bad & base), left(bad))
