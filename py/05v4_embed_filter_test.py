"""Profile v4: could embeddings filter the stage B candidates before the judge? A test, not a step of the profile.

For each v4 technology, every stage B candidate (data/processed/tech_v4_b_candidates.csv) is ranked by cosine
between the technology text and the item text (the method of v3.1 simple, py/05v3_1s_simple.py: SPECTER2 for
OpenAlex topics, PatentSBERTa for CPC main groups, mean-centred over the whole classification). The ranking is
then checked against the judge scores of stage B that exist: which share of the items the judge kept
(score >= 2) would survive a cut at the top N candidates of the technology and kind.

Two texts per technology are tried: "short" = label + grant phrases (as in v3.1 simple);
"long" = label + phrases + the full grant sentences.

Input:  data/processed/tech_v4_b_candidates.csv, data/manual/tech_v4_technologies.csv,
        data/manual/tech_v4_b_run*_part*.csv (whatever runs exist), data/reference/
Output: data/processed/tech_v4_embed_rank.csv   (rank of every candidate within its technology and kind)
        printed recall table
Cache:  data/raw/tech_items_embeddings_fix.npz  (shared with 05v2a / 05v3_1s; not tracked)
Run:    .venv/bin/python py/05v4_embed_filter_test.py
"""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROC, MAN, RAW = ROOT / "data" / "processed", ROOT / "data" / "manual", ROOT / "data" / "raw"
RAW.mkdir(exist_ok=True)

# Reuse the item texts, models and cache of v3.1 simple without running its ranking part: load the module
# source up to the line where it embeds the technologies.
src = (ROOT / "py" / "05v3_1s_simple.py").read_text()
src = src.split("tech_sp = specter_embed(")[0]
ns = {"__file__": str(ROOT / "py" / "05v3_1s_simple.py"), "__name__": "v31s"}
exec(compile(src, "05v3_1s_simple.py", "exec"), ns)
topics, cpc, emb_topics, emb_cpc = ns["topics"], ns["cpc"], ns["emb_topics"], ns["emb_cpc"]
specter_embed, patent_encode, centre, mask, tokens = (ns["specter_embed"], ns["patent_encode"], ns["centre"],
                                                       ns["mask"], ns["tokens"])

tech = pd.read_csv(MAN / "tech_v4_technologies.csv", dtype={"tech_id": int})
texts = {
    "short": [mask(f"{r.tech_label}. {r.fragments.replace(' | ', '; ')}", tokens[r.engine_name]) for r in tech.itertuples()],
    "long": [mask(f"{r.tech_label}. {r.fragments.replace(' | ', '; ')}. {r.sentences}", tokens[r.engine_name])
             for r in tech.itertuples()],
}
ct, cc = centre(emb_topics), centre(emb_cpc)
pos_t = dict(zip(topics.topic_id, range(len(topics))))
pos_c = dict(zip(cpc.cpc, range(len(cpc))))

cand = pd.read_csv(PROC / "tech_v4_b_candidates.csv", dtype={"tech_id": int})
out = []
for variant, tx in texts.items():
    # centre the technology vectors with the item mean (as in v3.1 simple: each set centred on its own mean;
    # with 6 technologies their own mean is unstable, so the item mean is used)
    vt = specter_embed(tx, "adhoc_query")
    vp = patent_encode(tx)
    vt = vt - emb_topics.mean(axis=0); vt /= np.linalg.norm(vt, axis=1, keepdims=True)
    vp = vp - emb_cpc.mean(axis=0); vp /= np.linalg.norm(vp, axis=1, keepdims=True)
    for k, r in enumerate(tech.itertuples()):
        for kind in ("cpc", "oa"):
            c = cand[(cand.engine_name == r.engine_name) & (cand.tech_id == r.tech_id) & (cand.kind == kind)].copy()
            if c.empty:
                continue
            if kind == "oa":
                c["sim"] = [float(ct[pos_t[i]] @ vt[k]) for i in c.item_id]
            else:
                c["sim"] = [float(cc[pos_c[i]] @ vp[k]) if i in pos_c else np.nan for i in c.item_id]
            c["rank"] = c.sim.rank(ascending=False, method="first")
            out.append(c.assign(variant=variant))
rk = pd.concat(out, ignore_index=True)
rk.to_csv(PROC / "tech_v4_embed_rank.csv", index=False)

# judge scores that exist
runs = []
for f in sorted(MAN.glob("tech_v4_b_run*_part*.csv")):
    d = pd.read_csv(f, dtype={"tech_id": int})
    runs.append(d.assign(run=f.stem.split("_")[3]))
if not runs:
    sys.exit("no stage B runs yet")
j = pd.concat(runs)
key = ["engine_name", "tech_id", "kind", "item_id"]
m = rk.merge(j[key + ["score", "run"]], on=key)
rows = []
for (v, t, kind, run), g in m.groupby(["variant", "tech_id", "kind", "run"]):
    pos = g[g.score >= 2]
    row = {"variant": v, "tech_id": t, "kind": kind, "run": run, "candidates": len(g), "judge_kept": len(pos)}
    for n in (50, 100, 150, 200, 300):
        row[f"top{n}"] = f"{(pos['rank'] <= n).mean():.0%}" if len(pos) else "-"
    row["worst_rank_of_kept"] = int(pos["rank"].max()) if len(pos) else None
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
