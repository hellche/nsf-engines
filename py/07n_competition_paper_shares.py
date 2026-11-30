"""Step 7n. Competition for NEO-SMART, papers: each state's share of its own physical-science papers that are in the
Engine's technologies (the paper version of Figures 8 and 9B).
Numerator: U.S. works from the 07l cache (primary topic in the v4 core, 2021-2025), kept only if the topic is in the
OpenAlex domain Physical Sciences. Denominator: all works of the same institutions, same years, same domain (API count;
exact union for places with more than 100 institutions, by inclusion-exclusion). All papers are not used as the
denominator: medicine dominates it, and OpenAlex counts for some states (WA, MI) are inflated by data repositories.
Place = institutions in 07l's inst_geo cache (those with at least one core paper); region = Ohio institutions in NEO_CITIES.
Output: data/processed/core_base/competition/pap_places_by_technology.csv (technology "All" = any technology).
Run: python3 py/07n_competition_paper_shares.py   (~2 min; key OPENALEX_API_KEY in ~/.Renviron)
"""
import collections, csv, itertools, json, os, re, time, urllib.parse, urllib.request
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, RAW = f"{PROJ}/data/processed/core_base/competition", f"{PROJ}/data/raw/openalex_works"
src = open(f"{PROJ}/py/07l_competition_papers.py").read()
ns = {}
exec(src[src.index("NEO_CITIES ="):src.index("def get(")], ns)      # same city and state lists as 07l
NEO_CITIES, STATES = ns["NEO_CITIES"], ns["STATES"]
REG = "NE OHIO (18 counties)"
key = ""
for line in open(os.path.expanduser("~/.Renviron")):
    if line.startswith("OPENALEX_API_KEY"):
        key = line.split("=", 1)[1].strip().strip('"')


def get(path, params):
    url = f"https://api.openalex.org/{path}?" + urllib.parse.urlencode({**params, **({"api_key": key} if key else {})}, safe=":|,")
    for k in range(6):
        try:
            return json.load(urllib.request.urlopen(url, timeout=60))
        except Exception as e:
            err = str(e)
            time.sleep(3 * (k + 1))
    raise RuntimeError(f"{path}: {err}")


tech = collections.defaultdict(set)
for r in csv.DictReader(open(f"{PROJ}/data/processed/core_base/codes_openalex.csv")):
    tech[r["code"]].add(r["technology"])
TECHS = sorted({t for s in tech.values() for t in s})
dom = {}
codes = sorted(tech)
for k in range(0, len(codes), 50):
    for r in get("topics", {"filter": "id:" + "|".join(codes[k:k + 50]), "select": "id,display_name,domain", "per-page": 50})["results"]:
        dom[r["id"].rsplit("/", 1)[-1]] = (r["domain"]["display_name"], r["display_name"])
out_dom = [(c, *dom[c]) for c in codes if dom[c][0] != "Physical Sciences"]
print("core topics", len(codes), "outside Physical Sciences:", out_dom)

works = json.load(open(f"{RAW}/competition_us_works.json"))
geo = json.load(open(f"{RAW}/competition_inst_geo.json"))
works = [w for w in works if dom[w["topic"]][0] == "Physical Sciences"]
place_inst = collections.defaultdict(set)
for w in works:
    for i in w["inst"]:
        g = geo.get(i) or {}
        s = STATES.get(g.get("region"))
        if s:
            place_inst[s].add(i)
        if s == "OH" and g.get("city") in NEO_CITIES:
            place_inst[REG].add(i)
FIL = "publication_year:2021-2025,primary_topic.domain.id:domains/3"
count = lambda extra: get("works", {"filter": FIL + extra, "per-page": 1})["meta"]["count"]


def union(ids):
    ids = sorted(ids)
    ch = [ids[k:k + 100] for k in range(0, len(ids), 100)]
    n = 0
    for r in range(1, len(ch) + 1):
        for c in itertools.combinations(ch, r):
            n += (-1) ** (r + 1) * count("".join(",authorships.institutions.id:" + "|".join(x) for x in c))
    return n


rows = []
def add(place, hit, total, n_inst):
    c = collections.Counter(t for w in hit for t in tech[w["topic"]])
    c["All"] = len(hit)
    for t in ["All"] + TECHS:
        rows.append({"technology": t, "state": place, "papers": c[t], "all": total, "share": c[t] / total, "institutions": n_inst})


add("US", works, count(",authorships.countries:countries/us"), "")
for p, ids in sorted(place_inst.items()):
    add(p, [w for w in works if ids & set(w["inst"])], union(ids), len(ids))
us = {r["technology"]: r["share"] for r in rows if r["state"] == "US"}
for r in rows:
    r["rel_share"] = r["share"] / us[r["technology"]]
with open(f"{OUT}/pap_places_by_technology.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for r in sorted((r for r in rows if r["technology"] == "All"), key=lambda r: -r["share"])[:9]:
    print(r)
for r in rows:
    if r["state"] in (REG, "US"):
        print(r["state"], r["technology"], r["papers"], r["all"], round(100 * r["share"], 2), round(r["rel_share"], 2))
# robustness: region without NASA Glenn-type single institutions is not computed; list the region's institutions for a check
cnt = collections.Counter(i for w in works for i in w["inst"] if i in place_inst[REG])
print([(geo[i]["name"], n) for i, n in cnt.most_common(12)])
mi = collections.Counter((geo[i]["city"]) for i in {i for w in works for i in w["inst"]} if (geo.get(i) or {}).get("region") == "Ohio" and geo[i]["city"] not in NEO_CITIES)
print("Ohio cities not in region:", mi)
