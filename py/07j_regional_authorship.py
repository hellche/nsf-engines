# Step 7j. How strong is the regional link of each paper in the NEO-SMART core base?
#
# A paper enters the base if at least one of its authors lists a regional research partner (one of 7 OpenAlex institution
# IDs) among the affiliations given on that paper, at any author position. This script counts, for each paper, how many
# authors are regional and whether one of them is first, last or corresponding author.
#
# Input:  data/processed/core_base/papers.csv (in_base rows)
#         OpenAlex /works (id, authorships), cached in data/raw/openalex_works/core_authorships_neo-smart.json
# Output: data/processed/core_base/regional_authorship.csv          one row per paper
#         data/processed/core_base/regional_authorship_summary.csv  counts used on the Known noise page
# Run:    python3 py/07j_regional_authorship.py   (about 20 OpenAlex list requests on the first run)
import json
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
CB = ROOT / "data" / "processed" / "core_base"
CACHE = ROOT / "data" / "raw" / "openalex_works" / "core_authorships_neo-smart.json"
REGIONAL = {"I58956616", "I149910238", "I110152177", "I102607778", "I2799786008", "I161203489", "I180539885"}
short = lambda x: (x or "").rsplit("/", 1)[-1]

papers = pd.read_csv(CB / "papers.csv")
papers = papers[papers.in_base]
if CACHE.exists():
    works = json.loads(CACHE.read_text())
else:
    ids, works = list(papers.work_id), []
    for i in range(0, len(ids), 50):
        r = requests.get("https://api.openalex.org/works", timeout=60, params={
            "filter": "openalex_id:" + "|".join(ids[i:i + 50]), "per-page": 50, "select": "id,authorships"})
        r.raise_for_status()
        works += r.json()["results"]
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(works))

rows = []
for w in works:
    au = w["authorships"]
    n = len(au)
    pos = [i for i, a in enumerate(au) if REGIONAL & {short(x["id"]) for x in a["institutions"]}]
    rows.append(dict(work_id=short(w["id"]), n_authors=n, n_regional=len(pos),
                     regional_first=0 in pos, regional_last=(n - 1) in pos,
                     regional_corresponding=any(au[i].get("is_corresponding") for i in pos)))
d = pd.DataFrame(rows).merge(papers[["work_id", "leading_researcher"]], on="work_id", how="right")
assert d.n_authors.notna().all(), "a paper of the base is missing in OpenAlex"
d["key_role"] = d.regional_first | d.regional_last | d.regional_corresponding
d["weak"] = (d.n_regional == 1) & ~d.key_role
d.to_csv(CB / "regional_authorship.csv", index=False)

one = d.n_regional == 1
summary = {
    "papers": len(d), "median_authors": int(d.n_authors.median()), "authors_20_plus": int((d.n_authors >= 20).sum()),
    "no_regional_author": int((d.n_regional == 0).sum()),
    "regional_1": int(one.sum()), "regional_2": int((d.n_regional == 2).sum()), "regional_3_plus": int((d.n_regional >= 3).sum()),
    "regional_first": int(d.regional_first.sum()), "regional_last": int(d.regional_last.sum()),
    "regional_first_or_last": int((d.regional_first | d.regional_last).sum()),
    "regional_corresponding": int(d.regional_corresponding.sum()), "key_role": int(d.key_role.sum()),
    "two_plus_or_key_role": int(((d.n_regional >= 2) | d.key_role).sum()),
    "weak": int(d.weak.sum()), "weak_with_leading_researcher": int((d.weak & d.leading_researcher).sum()),
    "weak_10_plus_authors": int((d.weak & (d.n_authors >= 10)).sum()),
}
pd.DataFrame(summary.items(), columns=["measure", "value"]).to_csv(CB / "regional_authorship_summary.csv", index=False)
for k, v in summary.items():
    print(f"{k:32s} {v}")
