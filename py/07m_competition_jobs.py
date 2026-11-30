"""Step 7m. Competition check for NEO-SMART: relative share of JOBS by state in the five NAICS industries of the
clusters (325, 3255, 326, 331, 332; data/manual/engine_naics.csv), County Business Patterns 2023 (data/raw/cbp/).
Relative share = (state's jobs in the industries / all its jobs) / (U.S. jobs in the industries / all U.S. jobs);
"all four" = 325 + 326 + 331 + 332 (3255 is part of 325). Region row from data/processed/economy_engine.csv.
Output: data/processed/core_base/competition/emp_states.csv
"""
import csv, os
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F={"01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT","10":"DE","11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL","18":"IN","19":"IA","20":"KS","21":"KY","22":"LA","23":"ME","24":"MD","25":"MA","26":"MI","27":"MN","28":"MS","29":"MO","30":"MT","31":"NE","32":"NV","33":"NH","34":"NJ","35":"NM","36":"NY","37":"NC","38":"ND","39":"OH","40":"OK","41":"OR","42":"PA","44":"RI","45":"SC","46":"SD","47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA","54":"WV","55":"WI","56":"WY"}
IND={"325":"Chemicals","3255":"Paints and coatings","326":"Plastics and rubber","331":"Primary metals","332":"Fabricated metals"}
d={}
for r in csv.DictReader(open(f"{PROJ}/data/raw/cbp/cbp23st.txt")):
    if r["lfo"]!="-": continue
    n=r["naics"].strip("-/")
    if r["naics"]=="------": n="TOTAL"
    if n in IND or n=="TOTAL": d.setdefault(r["fipstate"],{})[n]=int(r["emp"] or 0)
us={}
for r in csv.DictReader(open(f"{PROJ}/data/raw/cbp/cbp23us.txt")):
    if r["lfo"]!="-": continue
    n="TOTAL" if r["naics"]=="------" else r["naics"].strip("-/")
    if n in IND or n=="TOTAL": us[n]=int(r["emp"])
comb=lambda x: sum(x.get(k,0) for k in ("325","326","331","332"))
us_c=comb(us); us_t=us["TOTAL"]
rows=[]
for f,x in d.items():
    if f not in F or "TOTAL" not in x: continue
    row={"state":F[f],"emp_4ind":comb(x),"total":x["TOTAL"]}
    row["rel_all"]=round((comb(x)/x["TOTAL"])/(us_c/us_t),2)
    for k,lab in IND.items(): row[lab]=round((x.get(k,0)/x["TOTAL"])/(us[k]/us_t),2) if x.get(k,0) else None
    rows.append(row)
# region from the project's economy file (18 counties, CBP 2023)
reg={}
for r in csv.DictReader(open(f"{PROJ}/data/processed/economy_engine.csv")):
    if r["engine_name"]=="NEO-SMART": reg[r["naics"]]=int(r["region_emp"]); rt=int(r["region_total_emp"])
rr={"state":"NE OHIO (18 counties)","emp_4ind":comb(reg),"total":rt,"rel_all":round((comb(reg)/rt)/(us_c/us_t),2)}
for k,lab in IND.items(): rr[lab]=round((reg[k]/rt)/(us[k]/us_t),2)
rows.append(rr)
rows.sort(key=lambda r:-r["rel_all"])
w=csv.DictWriter(open(f"{PROJ}/data/processed/core_base/competition/emp_states.csv","w",newline=""),fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("US 4 industries:",us_c,"of",us_t)
for r in rows[:15]: print(r)
for s in ("OH","PA","MI","TX","CA","DE","WV","SC","GA"):
    r=[x for x in rows if x["state"]==s][0]; print("rank",rows.index(r)+1,r)
zeros=[(r["state"],k) for r in rows for k in IND.values() if r[k] is None]; print("missing:",zeros[:20])
