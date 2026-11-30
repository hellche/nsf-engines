"""Step 7l. Competition for NEO-SMART, papers, by the knowledge-base rule (user, 2026-11-29):
an OpenAlex work published 2021-2025 counts if its PRIMARY topic is in the v4 core (core_base/codes_openalex.csv).
A work counts for every country of its authors' institutions (overlapping counts).
U.S. states: all U.S. works are paged, each counts for every state of its U.S. institutions (OpenAlex geo.region).
The 18 counties: OpenAlex has no county, so a work counts for the region if one of its Ohio institutions is in a city
of the 18 counties (NEO_CITIES below; cities found in the 2026-11-29 run).

Steps (python3 py/07l_competition_papers.py <step>):
  countries   API group_by: pap_countries.csv, pap_countries_by_technology.csv
  us_works    API, ~11 min: data/raw/openalex_works/competition_us_works.json (cache)
  inst_geo    API: data/raw/openalex_works/competition_inst_geo.json (cache)
  states      offline from the two caches: pap_states.csv, pap_region_by_technology.csv
Output: data/processed/core_base/competition/. Key: OPENALEX_API_KEY in ~/.Renviron.
"""
import csv, json, os, sys, time, urllib.parse, urllib.request, collections

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{PROJ}/data/processed/core_base/competition"
RAW = f"{PROJ}/data/raw/openalex_works"
os.makedirs(OUT, exist_ok=True)
key = ""
for line in open(os.path.expanduser("~/.Renviron")):
    if line.startswith("OPENALEX_API_KEY"):
        key = line.split("=", 1)[1].strip().strip('"')
rows_codes = list(csv.DictReader(open(f"{PROJ}/data/processed/core_base/codes_openalex.csv")))
topics = sorted({r["code"] for r in rows_codes})
tech_of = {}
for r in rows_codes:
    tech_of.setdefault(r["code"], set()).add(r["technology"])
TECHS = sorted({t for s in tech_of.values() for t in s})
BASE = f"primary_topic.id:{'|'.join(topics)},publication_year:2021-2025"
NEO_CITIES = {"Cleveland", "Akron", "Kent", "Wickliffe", "North Canton", "Youngstown", "Independence", "Middlefield",
              "Mayfield Heights", "Chardon", "Orrville", "Berea", "Oberlin", "Parma", "Ashland"}
STATES = {"Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO",
          "Connecticut": "CT", "Delaware": "DE", "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA",
          "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
          "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA",
          "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO", "Montana": "MT",
          "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
          "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
          "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
          "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
          "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY"}


def get(path, params):
    params = dict(params)
    if key:
        params["api_key"] = key
    url = f"https://api.openalex.org/{path}?" + urllib.parse.urlencode(params, safe=":|,")
    for attempt in range(8):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(path)


def write(name, rows):
    with open(f"{OUT}/{name}", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


step = sys.argv[1] if len(sys.argv) > 1 else "countries"

if step == "countries":
    total = get("works", {"filter": BASE, "per-page": 1})["meta"]["count"]
    g = get("works", {"filter": BASE, "group_by": "authorships.countries"})["group_by"]
    write("pap_countries.csv", [{"country": x["key"].rsplit("/", 1)[-1], "name": x["key_display_name"], "papers": x["count"],
                                 "world_total": total, "share": round(x["count"] / total, 4)} for x in g])
    out = []
    for t in TECHS:
        f = f"primary_topic.id:{'|'.join(c for c in topics if t in tech_of[c])},publication_year:2021-2025"
        tot = get("works", {"filter": f, "per-page": 1})["meta"]["count"]
        for x in get("works", {"filter": f, "group_by": "authorships.countries"})["group_by"][:10]:
            out.append({"technology": t, "country": x["key"].rsplit("/", 1)[-1], "papers": x["count"], "world_total": tot,
                        "share": round(x["count"] / tot, 4)})
    write("pap_countries_by_technology.csv", out)
    print("world", total)

if step == "us_works":
    f = BASE + ",authorships.countries:countries/us"
    cursor, works = "*", []
    while cursor:
        d = get("works", {"filter": f, "select": "id,authorships,primary_topic", "per-page": 200, "cursor": cursor})
        if not d["results"]:
            break
        for w in d["results"]:
            ids = {i["id"].rsplit("/", 1)[-1] for a in w.get("authorships", []) for i in a.get("institutions", [])
                   if i.get("country_code") == "US" and i.get("id")}
            works.append({"id": w["id"].rsplit("/", 1)[-1], "topic": (w.get("primary_topic") or {}).get("id", "").rsplit("/", 1)[-1],
                          "inst": sorted(ids)})
        cursor = d["meta"].get("next_cursor")
    json.dump(works, open(f"{RAW}/competition_us_works.json", "w"))
    print("us works", len(works))

if step == "inst_geo":
    works = json.load(open(f"{RAW}/competition_us_works.json"))
    ids = sorted({i for w in works for i in w["inst"]})
    geo = {}
    for k in range(0, len(ids), 50):
        d = get("institutions", {"filter": "openalex:" + "|".join(ids[k:k + 50]), "select": "id,display_name,geo", "per-page": 50})
        for r in d["results"]:
            g = r.get("geo") or {}
            geo[r["id"].rsplit("/", 1)[-1]] = {"name": r["display_name"], "region": g.get("region"), "city": g.get("city")}
    json.dump(geo, open(f"{RAW}/competition_inst_geo.json", "w"))
    print("institutions", len(geo))

if step == "states":
    works = json.load(open(f"{RAW}/competition_us_works.json"))
    geo = json.load(open(f"{RAW}/competition_inst_geo.json"))
    by_state, us_t, reg_t, reg_n = collections.Counter(), collections.Counter(), collections.Counter(), 0
    for w in works:
        gs = [geo.get(i) or {} for i in w["inst"]]
        for s in {STATES.get(g.get("region")) for g in gs} - {None}:
            by_state[s] += 1
        in_reg = any(g.get("region") == "Ohio" and g.get("city") in NEO_CITIES for g in gs)
        reg_n += in_reg
        for t in tech_of.get(w["topic"], ()):
            us_t[t] += 1
            reg_t[t] += in_reg
    n = len(works)
    rows = [{"state": s, "papers": c, "share_us": round(c / n, 4)} for s, c in by_state.most_common()]
    rows.append({"state": "NE OHIO (18 counties)", "papers": reg_n, "share_us": round(reg_n / n, 4)})
    write("pap_states.csv", rows)
    write("pap_region_by_technology.csv", [{"technology": t, "us_papers": us_t[t], "region_papers": reg_t[t],
                                            "region_share_us": round(reg_t[t] / us_t[t], 4)} for t in TECHS])
    print("us", n, "region", reg_n)
