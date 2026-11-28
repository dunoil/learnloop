"""Fetch World Bank education indicators for LearnLoop (Team 343, 10Alytics 2026).
Source: World Bank API v2, no key. Retrieval date: 28 Nov 2026.
Writes raw JSON per indicator to data/raw/, then builds long/wide/model CSVs.
No em dash or en dash characters are used in any output of this project.
"""
import csv, json, os, time, urllib.request, urllib.error
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "data", "raw")
PROC = os.path.join(BASE, "data", "processed")
os.makedirs(RAW, exist_ok=True)
os.makedirs(PROC, exist_ok=True)

COUNTRIES = ["NGA","GHA","SSF","KEN","ETH","SEN","CIV","TZA","UGA","RWA","ZAF","BEN","TGO"]
COUNTRY_PARAM = ";".join(COUNTRIES)
YEARS = "2010:2024"
RETRIEVAL_DATE = "28 Nov 2026"

# code -> short column name for wide / model files
INDICATORS = [
    ("SE.PRM.ENRR", "enroll_primary_gross"),
    ("SE.SEC.ENRR", "enroll_secondary_gross"),
    ("SE.PRM.NENR", "enroll_primary_net"),
    ("SE.SEC.NENR", "enroll_secondary_net"),
    ("SE.PRM.UNER.ZS", "out_of_school_primary_pct"),
    ("SE.SEC.UNER.LO.ZS", "out_of_school_lower_secondary_pct"),
    ("SE.SEC.UNER.ZS", "out_of_school_secondary_pct"),
    ("SE.PRM.CMPT.ZS", "completion_primary_pct"),
    ("SE.SEC.CMPT.LO.ZS", "target_completion_lower_secondary"),
    ("SE.PRM.ENRL.TC.ZS", "pupil_teacher_primary"),
    ("SE.SEC.ENRL.TC.ZS", "pupil_teacher_secondary"),
    ("SE.XPD.TOTL.GD.ZS", "gov_exp_education_pct_gdp"),
    ("SE.XPD.TOTL.GB.ZS", "gov_exp_education_pct_gov_exp"),
    ("SE.XPD.PRIM.PC.ZS", "exp_per_student_primary_pct_gdp_pc"),
    ("SE.XPD.SECO.PC.ZS", "exp_per_student_secondary_pct_gdp_pc"),
    ("SE.PRM.TCAQ.ZS", "trained_teachers_primary_pct"),
    ("SE.SEC.TCAQ.ZS", "trained_teachers_secondary_pct"),
    ("SE.ADT.LITR.ZS", "literacy_adult_pct"),
    ("SE.ADT.1524.LT.ZS", "literacy_youth_pct"),
    ("SE.PRM.ENRL", "pupils_primary"),
    ("SE.SEC.ENRL", "pupils_secondary"),
    ("SP.POP.0014.TO", "population_ages_0_14"),
    ("SP.POP.TOTL", "population_total"),
    ("NY.GDP.PCAP.CD", "gdp_per_capita_usd"),
]
TARGET_CODE = "SE.SEC.CMPT.LO.ZS"

def fetch_json(url, retries=1):
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LearnLoop-Team343/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:
            print(f"  attempt {attempt+1} failed for {url[:120]}: {e}")
            if attempt == retries:
                raise
            time.sleep(3)

meta = {}   # code -> {name, source}
long_rows = []  # dicts
failures = []

for code, short in INDICATORS:
    print(f"Fetching {code} ...", flush=True)
    # metadata
    try:
        m = fetch_json(f"https://api.worldbank.org/v2/indicator/{code}?format=json")
        info = m[1][0]
        meta[code] = {"name": info.get("name", code),
                      "source": (info.get("source") or {}).get("value", "World Development Indicators"),
                      "short": short}
        with open(os.path.join(RAW, f"{code}_metadata.json"), "w") as f:
            json.dump(m, f, indent=2)
    except Exception as e:
        print(f"  metadata failed for {code}: {e}")
        meta[code] = {"name": code, "source": "World Development Indicators", "short": short}
        failures.append((code, "metadata", str(e)))
    # data
    url = (f"https://api.worldbank.org/v2/country/{COUNTRY_PARAM}/indicator/{code}"
           f"?format=json&date={YEARS}&per_page=20000")
    try:
        data = fetch_json(url)
    except Exception as e:
        print(f"  DATA FAILED for {code}: {e}")
        failures.append((code, "data", str(e)))
        continue
    with open(os.path.join(RAW, f"{code}.json"), "w") as f:
        json.dump(data, f, indent=2)
    if not (isinstance(data, list) and len(data) > 1 and data[1]):
        print(f"  WARNING: no records for {code}: {str(data)[:200]}")
        failures.append((code, "data", "empty response"))
        continue
    n_nonnull = 0
    for rec in data[1]:
        if rec is None:
            continue
        val = rec.get("value")
        if val is not None:
            n_nonnull += 1
        long_rows.append({
            "country": (rec.get("country") or {}).get("value", ""),
            "iso3": rec.get("countryiso3code", ""),
            "year": int(rec.get("date")),
            "indicator_code": code,
            "indicator_name": meta[code]["name"],
            "value": "" if val is None else val,
            "source": meta[code]["source"],
        })
    print(f"  {code}: {len(data[1])} records, {n_nonnull} non-null", flush=True)
    time.sleep(0.3)

# Save metadata registry for the docs step
with open(os.path.join(PROC, "_indicator_meta.json"), "w") as f:
    json.dump({"meta": meta, "failures": failures, "countries": COUNTRIES,
               "retrieval_date": RETRIEVAL_DATE}, f, indent=2)

# Long format
long_rows.sort(key=lambda r: (r["iso3"], r["year"], r["indicator_code"]))
long_path = os.path.join(PROC, "education_indicators_long.csv")
with open(long_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["country","iso3","year","indicator_code","indicator_name","value","source"])
    w.writeheader()
    for r in long_rows:
        w.writerow(r)
print(f"Long CSV: {len(long_rows)} rows -> {long_path}")

# Wide format
short_of = {c: s for c, s in INDICATORS}
name_of = {c: meta[c]["name"] for c, s in INDICATORS}
grid = {}  # (iso3, country, year) -> {short: value}
for r in long_rows:
    key = (r["iso3"], r["country"], r["year"])
    grid.setdefault(key, {})[short_of[r["indicator_code"]]] = r["value"]
cols = ["iso3","country","year"] + [s for _, s in INDICATORS]
wide_path = os.path.join(PROC, "education_indicators_wide.csv")
with open(wide_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for key in sorted(grid.keys(), key=lambda k: (k[0], k[2])):
        row = {"iso3": key[0], "country": key[1], "year": key[2]}
        row.update(grid[key])
        w.writerow(row)
print(f"Wide CSV: {len(grid)} rows -> {wide_path}")

# Model dataset: drop rows where target is missing
model_cols = ["iso3","country","year"] + [s for _, s in INDICATORS if s != "target_completion_lower_secondary"] + ["target_completion_lower_secondary"]
model_rows = []
for key in sorted(grid.keys(), key=lambda k: (k[0], k[2])):
    vals = grid[key]
    tgt = vals.get("target_completion_lower_secondary", "")
    if tgt == "" or tgt is None:
        continue
    row = {"iso3": key[0], "country": key[1], "year": key[2]}
    for _, s in INDICATORS:
        if s == "target_completion_lower_secondary":
            continue
        row[s] = vals.get(s, "")
    row["target_completion_lower_secondary"] = tgt
    model_rows.append(row)
model_path = os.path.join(BASE, "data", "model_dataset.csv")
with open(model_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=model_cols)
    w.writeheader()
    for r in model_rows:
        w.writerow(r)
print(f"Model CSV: {len(model_rows)} rows -> {model_path}")

# Coverage / missingness report (printed, also saved for docs step)
from collections import Counter
surv = Counter(r["iso3"] for r in model_rows)
years_surv = {}
for r in model_rows:
    years_surv.setdefault(r["iso3"], []).append(r["year"])
print("Model rows by country:", dict(surv))
for iso in sorted(years_surv):
    ys = sorted(years_surv[iso])
    print(f"  {iso}: {len(ys)} rows, years {ys[0]}-{ys[-1]}: {ys}")
print("Missingness in model dataset (of %d rows):" % len(model_rows))
miss = {}
for c in model_cols:
    m = sum(1 for r in model_rows if r.get(c, "") == "" or r.get(c) is None)
    miss[c] = m
    print(f"  {c}: {m} missing ({100.0*m/max(len(model_rows),1):.1f}%)")
print("Failures:", failures if failures else "none")
with open(os.path.join(PROC, "_build_report.json"), "w") as f:
    json.dump({"long_rows": len(long_rows), "wide_rows": len(grid),
               "model_rows": len(model_rows), "model_by_country": dict(surv),
               "model_years": {k: sorted(v) for k, v in years_surv.items()},
               "missingness_model": miss, "failures": failures}, f, indent=2)
