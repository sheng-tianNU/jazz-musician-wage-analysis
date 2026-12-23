import json
import shutil
import sys
import urllib.request
import zipfile

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pdfplumber

sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from style import BLUE, GRAY, INK, MUTED, ROOT, save

DATA = ROOT / "data"
RAW = DATA / "raw_phase5"
RAW.mkdir(parents=True, exist_ok=True)
PORTFOLIO_JSON = ROOT / "data" / "raw_phase5" / "jazz_phase5.json"
UA = "Mozilla/5.0"
ACCESSED = "2026-12-22"
NESTATES_MIN = 50
Z90 = 1.645
CENSUS = "U.S. Census Bureau"
PUMS_URL = "https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pus.zip"
CODES_URL = "https://api.census.gov/data/2024/acs/acs1/pums/variables/"
SF_URL = "https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/acsdt1y2024-"
NES_URL = "https://www2.census.gov/programs-surveys/nonemployer-statistics/"
NES_DATA = NES_URL + "datasets/2024/historical-datasets/"
NES_DOC = NES_URL + "technical-documentation/"
NEA_URL = "https://www.arts.gov/sites/default/files/"
DICOLA_URL = "https://www.giarts.org/sites/default/files/Money-from-Music_Survey-Evidence-on-Musicians-Revenue.pdf"

SRC = {
    "pums": dict(publisher=CENSUS, title="American Community Survey 2024 1-Year Public Use Microdata Sample, person file (csv_pus.zip)", author="", pub="2025 (file last modified 2025-12-04)", url=PUMS_URL),
    "codes": dict(publisher=CENSUS, title="ACS 2024 1-Year PUMS variable definitions (OCCP, COW, ESR, HICOV, ADJINC, STATE)", author="", pub="2025", url=CODES_URL + "OCCP.json"),
    "b24114": dict(publisher=CENSUS, title="ACS 2024 1-Year Table-Based Summary File, table B24114 Detailed Occupation for the Civilian Employed Population 16 Years and Over", author="", pub="2025 (file last modified 2025-09-11)", url=SF_URL + "b24114.dat"),
    "b24121": dict(publisher=CENSUS, title="ACS 2024 1-Year Table-Based Summary File, table B24121 Detailed Occupation by Median Earnings in the Past 12 Months (in 2024 Inflation-Adjusted Dollars) for the Full-Time, Year-Round Civilian Employed Population 16 Years and Over", author="", pub="2025 (file last modified 2025-09-11)", url=SF_URL + "b24121.dat"),
    "b24124": dict(publisher=CENSUS, title="ACS 2024 1-Year Table-Based Summary File, table B24124 Detailed Occupation for the Full-Time, Year-Round Civilian Employed Population 16 Years and Over", author="", pub="2025 (file last modified 2025-09-11)", url=SF_URL + "b24124.dat"),
    "nes_us": dict(publisher=CENSUS, title="Nonemployer Statistics 2024, United States file (nonemp24us.zip)", author="", pub="2026 (file last modified 2026-09-29)", url=NES_DATA + "nonemp24us.zip"),
    "nes_st": dict(publisher=CENSUS, title="Nonemployer Statistics 2024, State file (nonemp24st.zip)", author="", pub="2026 (file last modified 2026-09-29)", url=NES_DATA + "nonemp24st.zip"),
    "nes_layout": dict(publisher=CENSUS, title="Nonemployer Statistics record layout for United States file", author="", pub="2020 (file last modified 2020-12-10)", url=NES_DOC + "record-layouts/us-record-layout/us_record_layout_2017.txt"),
    "nes_naics": dict(publisher=CENSUS, title="Nonemployer Statistics NAICS 2022 code list (nes_naics22.txt)", author="", pub="2024 (file last modified 2024-12-12)", url=NES_DOC + "code-lists/nes_naics22.txt"),
    "cpi": dict(publisher="U.S. Bureau of Labor Statistics", title="Consumer Price Index for All Urban Consumers (CPI-U), U.S. city average, all items, not seasonally adjusted, series CUUR0000SA0, annual average (period M13), via the BLS Public Data API v1", author="", pub="2026", url="https://api.bls.gov/publicAPI/v1/timeseries/data/"),
    "nea1": dict(publisher="National Endowment for the Arts (NEA Research Division Report #43)", title="Changing the Beat: A Study of the Worklife of Jazz Musicians, Volume I: Executive Summary", author="Joan Jeffri (Research Center for Arts and Culture, Teachers College, Columbia University)", pub="2003", url=NEA_URL + "JazzExecSummary.pdf"),
    "nea2": dict(publisher="National Endowment for the Arts (NEA Research Division Report #43)", title="Changing the Beat: A Study of the Worklife of Jazz Musicians, Volume II: American Federation of Musicians: Survey Results", author="Joan Jeffri", pub="2003", url=NEA_URL + "JazzII.pdf"),
    "nea3": dict(publisher="National Endowment for the Arts (NEA Research Division Report #43)", title="Changing the Beat: A Study of the Worklife of Jazz Musicians, Volume III: Respondent-Driven Sampling", author="Joan Jeffri", pub="2003", url=NEA_URL + "JazzIII.pdf"),
    "dicola": dict(publisher="Northwestern University School of Law, Law and Economics Series No. 13-01 (SSRN 2199058), forthcoming in Arizona Law Review; copy hosted by Grantmakers in the Arts", title="Money from Music: Survey Evidence on Musicians' Revenue and Lessons About Copyright Incentives", author="Peter DiCola (survey run with Future of Music Coalition: Jean Cook, Kristin Thomson)", pub="2012 or 2013 (not printed on the document; cover says forthcoming)", url=DICOLA_URL),
}

ROWS = []


def add(metric, value, unit, year, pop, src, page, text, origin, n=None, moe=None):
    s = SRC[src]
    ROWS.append(dict(metric=metric, value=value, unit=unit, year=year, population=pop, n_unweighted=n, moe_90=moe,
                     publisher=s["publisher"], document_title=s["title"], author=s["author"], publication_year=s["pub"],
                     url=s["url"], page_or_table=page, supporting_text=text, origin=origin, date_accessed=ACCESSED))


def fetch(url, name, body=None, headers=None):
    dest = RAW / name
    if not dest.exists():
        req = urllib.request.Request(url, data=body, headers={"User-Agent": UA, **(headers or {})})
        part = dest.with_suffix(dest.suffix + ".part")
        with urllib.request.urlopen(req, timeout=600) as r, open(part, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
        part.rename(dest)
    return dest


def code_list(var):
    d = json.loads(fetch(CODES_URL + var + ".json", f"var_{var}.json").read_text(encoding="utf8"))
    v = d["values"]
    return v.get("item", v)


def pdf_has(name, pdf_page, needles):
    with pdfplumber.open(RAW / name) as p:
        t = " ".join((p.pages[pdf_page - 1].extract_text() or "").split())
    for s in needles:
        assert s in t, (name, pdf_page, s)


assert "Musicians and Singers" in code_list("OCCP")["2752"]
cow = code_list("COW")
assert cow["6"].startswith("Self-employed in own not incorporated") and cow["7"].startswith("Self-employed in own incorporated")
assert all(cow[str(k)].lower().find("employee") >= 0 for k in range(1, 6))
esr = code_list("ESR")
assert esr["1"].startswith("Civilian employed, at work") and esr["2"].startswith("Civilian employed, with a job")
assert code_list("HICOV")["2"].startswith("No health insurance")
assert "1.015250" in code_list("ADJINC")["1015250"]
states = {k: v.split("/")[0] for k, v in code_list("STATE").items()}

pums_zip = fetch(PUMS_URL, "pums2024_1yr_csv_pus.zip")
cache = RAW / "pums2024_occp2752.csv"
if not cache.exists():
    use = ["SERIALNO", "SPORDER", "STATE", "ADJINC", "PWGTP", "AGEP", "COW", "ESR", "HICOV", "OCCP", "PERNP", "WKWN", "WKHP"] + [f"PWGTP{i}" for i in range(1, 81)]
    keep = []
    with zipfile.ZipFile(pums_zip) as z:
        for part in ("psam_pusa.csv", "psam_pusb.csv"):
            with z.open(part) as f:
                for ch in pd.read_csv(f, usecols=use, dtype={"OCCP": str, "STATE": str}, chunksize=300000):
                    keep.append(ch[ch.OCCP.str.strip() == "2752"])
    pd.concat(keep).to_csv(cache, index=False)

raw = pd.read_csv(cache, dtype={"STATE": str})
pop = raw[raw.ESR.isin([1, 2]) & (raw.STATE != "72")].reset_index(drop=True)
W = pop.PWGTP.to_numpy(float)
R = np.column_stack([pop[f"PWGTP{i}"].to_numpy(float) for i in range(1, 81)])
earn = (pop.PERNP * pop.ADJINC / 1e6).to_numpy(float)
age = pop.AGEP.to_numpy(float)
ftyr = ((pop.WKWN >= 50) & (pop.WKHP >= 35)).to_numpy()
unins = (pop.HICOV == 2).to_numpy()
cw = pop.COW.to_numpy(float)
GROUPS = {
    "all employed": np.ones(len(pop), bool),
    "employee": np.isin(cw, [1, 2, 3, 4, 5]),
    "self-employed": np.isin(cw, [6, 7]),
}
assert GROUPS["employee"].sum() + GROUPS["self-employed"].sum() + (cw == 8).sum() == len(pop)
posearn = earn > 0


def usd(v):
    return chr(92) + "$" + f"{v:,.0f}"


def wq(v, w, p):
    o = np.argsort(v, kind="stable")
    c = np.cumsum(w[o])
    return v[o][np.searchsorted(c, p * c[-1], side="left")]


def estimate(fn):
    est = fn(W)
    reps = np.array([fn(R[:, i]) for i in range(80)])
    return est, Z90 * np.sqrt(4 / 80 * ((reps - est) ** 2).sum())


def f_total(m):
    return lambda w: w[m].sum()


def f_ratio(num, den):
    return lambda w: w[num].sum() / w[den].sum()


def f_q(p, m, v):
    return lambda w: wq(v[m], w[m], p)


def twin(p, m, v):
    vals = np.repeat(v[m], W[m].astype(int))
    return np.percentile(vals, 100 * p, method="inverted_cdf")


def rec(group, metric, unit, fn, n):
    val, moe = estimate(fn)
    return dict(group=group, metric=metric, value=val, moe_90=moe, n_unweighted=int(n), unit=unit)


out = []
for g, m in GROUPS.items():
    me = m & posearn
    mf = m & ftyr & posearn
    out.append(rec(g, "weighted workers", "people", f_total(m), m.sum()))
    if g != "all employed":
        out.append(rec(g, "share of all employed musicians and singers", "share", f_ratio(m, GROUPS["all employed"]), m.sum()))
    for p, lab in ((0.25, "earnings 25th percentile"), (0.5, "earnings median"), (0.75, "earnings 75th percentile")):
        out.append(rec(g, lab, "2024 USD per year", f_q(p, me, earn), me.sum()))
    out.append(rec(g, "share with zero or negative earnings", "share", f_ratio(m & ~posearn, m), m.sum()))
    out.append(rec(g, "share full time year round", "share", f_ratio(m & ftyr, m), m.sum()))
    out.append(rec(g, "earnings median, full time year round only", "2024 USD per year", f_q(0.5, mf, earn), mf.sum()))
    out.append(rec(g, "weighted workers full time year round", "people", f_total(m & ftyr), (m & ftyr).sum()))
    out.append(rec(g, "share without health insurance", "share", f_ratio(m & unins, m), m.sum()))
    out.append(rec(g, "age median", "years", f_q(0.5, m, age), m.sum()))
acs = pd.DataFrame(out)
acs.to_csv(DATA / "phase5_acs_musicians.csv", index=False, float_format="%.4f")


def pick(g, metric):
    return acs[(acs.group == g) & (acs.metric == metric)].iloc[0]


for g, m in GROUPS.items():
    me = m & posearn
    mf = m & ftyr & posearn
    assert twin(0.5, me, earn) == pick(g, "earnings median").value
    assert twin(0.25, me, earn) == pick(g, "earnings 25th percentile").value
    assert twin(0.75, me, earn) == pick(g, "earnings 75th percentile").value
    assert twin(0.5, mf, earn) == pick(g, "earnings median, full time year round only").value

srows = []
for code, d in pop.groupby("STATE"):
    idx = d.index.to_numpy()
    m = np.zeros(len(pop), bool)
    m[idx] = True
    me = m & posearn
    if me.sum() < NESTATES_MIN:
        continue
    med, med_moe = estimate(f_q(0.5, me, earn))
    se_share, se_moe = estimate(f_ratio(m & GROUPS["self-employed"], m))
    assert twin(0.5, me, earn) == med
    srows.append(dict(state=states[code], state_fips=code, n_with_earnings=int(me.sum()), n_all=int(m.sum()),
                      earnings_median_2024usd=med, earnings_median_moe90=med_moe, share_self_employed=se_share, share_self_employed_moe90=se_moe))
st_acs = pd.DataFrame(srows).sort_values("earnings_median_2024usd", ascending=False)
st_acs.to_csv(DATA / "phase5_acs_states.csv", index=False, float_format="%.4f")

pub = {}
for t in ("b24114", "b24121", "b24124"):
    path = fetch(SF_URL + t + ".dat", f"acsdt1y2024-{t}.dat")
    df = pd.read_csv(path, sep="|", encoding="latin1")
    r = df[df.GEO_ID == "0100000US"].iloc[0]
    pub[t] = (float(r[f"{t.upper()}_E182"]), float(r[f"{t.upper()}_M182"]))
tot_all, tot_ftyr = pick("all employed", "weighted workers").value, pick("all employed", "weighted workers full time year round").value
med_ftyr = pick("all employed", "earnings median, full time year round only").value
check_pub = pd.DataFrame([
    dict(measure="employed musicians and singers", ours=tot_all, published=pub["b24114"][0], published_moe90=pub["b24114"][1]),
    dict(measure="full time year round musicians and singers", ours=tot_ftyr, published=pub["b24124"][0], published_moe90=pub["b24124"][1]),
    dict(measure="median earnings, full time year round (2024 USD)", ours=med_ftyr, published=pub["b24121"][0], published_moe90=pub["b24121"][1]),
])
check_pub["ratio_ours_to_published"] = check_pub.ours / check_pub.published
check_pub.to_csv(DATA / "phase5_acs_vs_published.csv", index=False, float_format="%.4f")

nes_us = pd.read_csv(fetch(NES_DATA + "nonemp24us.zip", "nonemp24us.zip"), dtype=str, keep_default_na=False)
nes_st = pd.read_csv(fetch(NES_DATA + "nonemp24st.zip", "nonemp24st.zip"), dtype=str, keep_default_na=False)
naics_txt = fetch(NES_DOC + "code-lists/nes_naics22.txt", "nes_naics22.txt").read_text(encoding="latin1")
fetch(NES_DOC + "record-layouts/us-record-layout/us_record_layout_2017.txt", "us_record_layout_2017.txt")
labels = dict(line.split("\t", 1) for line in naics_txt.splitlines()[1:] if "\t" in line)
assert labels["7111"].startswith("Performing Arts Companies") and labels["71151"].startswith("Independent Artists")
assert max(len(c) for c in nes_us.NAICS.unique() if c.startswith("711")) == 5
for c in ("ESTAB", "RCPTOT"):
    nes_us[c] = pd.to_numeric(nes_us[c], errors="coerce")
    nes_st[c] = pd.to_numeric(nes_st[c], errors="coerce")

CODES_NES = {"7111": "Performing Arts Companies (includes musical groups and artists, theater, dance and others)",
             "71151": "Independent Artists, Writers, and Performers (includes independent musicians, writers, visual artists)"}
CLASSES = [("111", "under $5k"), ("118", "$5k to $10k"), ("119", "$10k to $25k"), ("121", "$25k to $50k"), ("122", "$50k to $100k"),
           ("123", "$100k to $250k"), ("125", "$250k to $500k"), ("131", "$500k to $1M"), ("133", "$1M to $2.5M"),
           ("141", "$2.5M to $5M"), ("1411", "over $5M")]
nes_rows, size_rows = [], []
for code in CODES_NES:
    a = nes_us[(nes_us.NAICS == code) & (nes_us.ST == "00")]
    allr = a[(a.LFO == "-") & (a.RCPTOT_SIZE == "001")].iloc[0]
    estab, rcpt = float(allr.ESTAB), float(allr.RCPTOT)
    assert allr.ESTAB_F == "" and allr.RCPTOT_F == ""
    nes_rows.append(dict(naics=code, industry=CODES_NES[code], businesses=estab, receipts_thousand_usd=rcpt,
                         avg_receipts_usd=rcpt * 1000 / estab, noise_flag=allr.RCPTOT_N_F,
                         sole_proprietor_share=float(a[(a.LFO == "S") & (a.RCPTOT_SIZE == "001")].ESTAB.iloc[0]) / estab))
    sz = a[(a.LFO == "-") & a.RCPTOT_SIZE.isin([c for c, _ in CLASSES])].set_index("RCPTOT_SIZE").ESTAB
    assert sz.sum() == estab
    for c, lab in CLASSES:
        size_rows.append(dict(naics=code, receipts_class=lab, businesses=float(sz.get(c, 0.0)), share=float(sz.get(c, 0.0)) / estab))
nes_us_t = pd.DataFrame(nes_rows)
nes_sz = pd.DataFrame(size_rows)
nes_us_t.to_csv(DATA / "phase5_nonemployer_us.csv", index=False, float_format="%.4f")
nes_sz.to_csv(DATA / "phase5_nonemployer_size_classes.csv", index=False, float_format="%.4f")

stn = {k: v for k, v in states.items() if k != "72"}
ns = []
for code in CODES_NES:
    a = nes_st[(nes_st.NAICS == code) & (nes_st.LFO == "-") & (nes_st.ST != "00")]
    for _, r in a.iterrows():
        ok = r.ESTAB_F == "" and r.RCPTOT_F == "" and not np.isnan(r.RCPTOT)
        ns.append(dict(naics=code, state=stn.get(r.ST, r.ST), state_fips=r.ST, businesses=r.ESTAB if r.ESTAB_F == "" else np.nan,
                       receipts_thousand_usd=r.RCPTOT if ok else np.nan, avg_receipts_usd=r.RCPTOT * 1000 / r.ESTAB if ok else np.nan))
nes_state = pd.DataFrame(ns)
nes_state.to_csv(DATA / "phase5_nonemployer_state.csv", index=False, float_format="%.4f")
us_total_states = nes_state[nes_state.naics == "71151"].businesses.sum()
us71151 = nes_us_t[nes_us_t.naics == "71151"].iloc[0]
assert abs(us_total_states / us71151.businesses - 1) < 0.02

cpi_raw = json.loads(fetch("https://api.bls.gov/publicAPI/v1/timeseries/data/", "bls_cpi_2000_2024.json",
                           body=json.dumps({"seriesid": ["CUUR0000SA0"], "startyear": "2000", "endyear": "2000", "annualaverage": True}).encode(),
                           headers={"Content-Type": "application/json"}).read_text(encoding="utf8"))
cpi_raw24 = json.loads(fetch("https://api.bls.gov/publicAPI/v1/timeseries/data/", "bls_cpi_2020_2025.json",
                             body=json.dumps({"seriesid": ["CUUR0000SA0"], "startyear": "2020", "endyear": "2025", "annualaverage": True}).encode(),
                             headers={"Content-Type": "application/json"}).read_text(encoding="utf8"))


def cpi_year(d, y):
    return float([x for x in d["Results"]["series"][0]["data"] if x["year"] == str(y) and x["period"] == "M13"][0]["value"])


CPI2000, CPI2024 = cpi_year(cpi_raw, 2000), cpi_year(cpi_raw24, 2024)
INFL = CPI2024 / CPI2000
assert abs(INFL - 313.689 / 172.2) < 1e-9

for n in ("JazzExecSummary", "JazzII", "JazzIII"):
    fetch(NEA_URL + n + ".pdf", f"nea_{n}.pdf")
fetch(DICOLA_URL, "dicola_money_from_music.pdf")

NEA = []


def nea(metric, value, unit, vol, pdf_page, printed, pop, n, text, needles, adjust=False, year="2000"):
    pdf_has({"nea1": "nea_JazzExecSummary.pdf", "nea2": "nea_JazzII.pdf", "nea3": "nea_JazzIII.pdf", "dicola": "dicola_money_from_music.pdf"}[vol], pdf_page, needles)
    add(metric, value, unit, year, pop, vol, f"printed p. {printed} (PDF p. {pdf_page})", text, "published figure", n=n)
    if adjust:
        add(metric + " (inflation-adjusted to 2024 dollars)", round(value * INFL, 0), "2024 USD per year", year, pop, "cpi",
            "annual average CPI-U, 2000 and 2024", f"computed: {value} x {CPI2024} / {CPI2000} = x{INFL:.4f}", "computed from published figure", n=n)


nea("NEA AFM jazz musicians: mean income from work as a musician", 33487, "2000 USD per year", "nea2", 11, 7,
    "Union (AFM) members who play or sing jazz, New Orleans, Detroit, New York, San Francisco; self-reported total income from work as a musician in 2000 before taxes", 1395,
    "Table 'total income from work as a musician from all sources for 2000 before taxes', Total, Jazz column: mean Dollars 33,487; total # of respondents who answered this question 1395",
    ["33,487", "1395", "before taxes"], adjust=True)
nea("NEA AFM jazz musicians: median income class midpoint", 30000, "2000 USD per year", "nea2", 11, 7,
    "Same population as the AFM jazz mean; the published median is the midpoint of the $20,001-$40,000 income class, not an exact median", 1395,
    "Same table, Total, Jazz column: median Dollars 30,000", ["30,000", "$20,001-"], adjust=True)
nea("NEA RDS jazz musicians: mean income from work as a musician", 15560, "2000 USD per year", "nea3", 19, 15,
    "Jazz musicians reached by respondent-driven sampling (includes non-union players), New Orleans, New York, San Francisco; income from work as a musician in 2000 before taxes", 617,
    "Table 'total income from work as a musician from all sources for 2000 before taxes', Total column: Mean $15,560; total # of respondents who answered this question 617",
    ["$15,560", "617"], adjust=True)
nea("NEA RDS jazz musicians: median income class midpoint", 9501, "2000 USD per year", "nea3", 19, 15,
    "Same population as the RDS jazz mean; the published median is a point inside the $7,001-$12,000 class, not an exact median", 617,
    "Same table, Total column: Median $9,501", ["$9,501"], adjust=True)
nea("NEA AFM study: telephone interviews completed", 1963, "people", "nea2", 7, 3,
    "Random sample of about 15 percent of AFM locals in four metro areas; 2,500 sampled, 78.5 percent response; includes jazz and non-jazz members", 1963,
    "'administered a 68-question telephone questionnaire on a total of 2,500 musicians and received a 78.5 percent response (1,963)'", ["2,500", "78.5 percent", "1,963"], year="fieldwork date not stated; income year 2000")
nea("NEA AFM study: respondents who consider themselves professional jazz musicians", 969, "people", "nea2", 85, 81,
    "63.3 percent of the 1,532 AFM respondents who play or sing jazz (Volume II, PDF p. 18); includes a New York jazz oversample (Appendix E)", 969,
    "Appendix E, Jazz Musician row: 181 175 135 202 276 969", ["969"], year="fieldwork date not stated; income year 2000")
nea("NEA RDS study: respondents on the largest-n question", 674, "people", "nea3", 17, 13,
    "Respondent-driven sample of jazz musicians in New Orleans (110), New York (264) and San Francisco (300); Detroit excluded as below standards", 674,
    "'total # of respondents who answered this question 674 110 264 300'", ["674 110 264 300"], year="fieldwork date not stated; income year 2000")
nea("NEA RDS San Francisco jazz musicians: share earning $7,000 or less as musicians", 0.659, "share", "nea1", 7, 5,
    "RDS jazz musicians in the San Francisco area; the Volume III table covers income from all work as a musician in 2000 and its classes run up to $7,000 inclusive", 261,
    "'almost 66 percent earned less than $7,000 in 2000 for their work as jazz musicians in the San Francisco area'; table sums 24.1+23.8+18.0 = 65.9 percent (Vol III printed p. 14, n 261)",
    ["66 percent", "$7,000"])
nea("NEA AFM jazz musicians: share with health coverage", 0.89, "share", "nea2", 20, 16,
    "AFM jazz musicians, four metro areas", 1529,
    "Table 'Do you have health or medical coverage?', Total, Jazz column: yes 89.0% (1364), no 10.8% (165). Volume I printed p. 10 rounds this to 88 percent", ["89.0%", "1364"])
nea("NEA RDS jazz musicians: share with health coverage", 0.633, "share", "nea3", 40, 36,
    "RDS jazz musicians in the three metro areas", 629,
    "Table 'Do you have health or medical coverage?', Total: yes 63.3% (398), no 36.7%. Volume I printed p. 10 prints 43.1 percent, which in Volume III is the share whose coverage is an HMO, so the table is used", ["63.3%", "398", "43.1%"])
nea("NEA RDS jazz musicians: share with no retirement plan", 0.57, "share", "nea1", 12, 10,
    "RDS jazz musicians in the three metro areas", None,
    "'Among RDS respondents, 57 percent, more than half, did not have a retirement plan'; sample size for this question is not given on that page", ["57 percent"])

nea("NEA AFM jazz musicians: share employed full-time, as payroll employees or freelancers", 0.85, "share", "nea1", 10, 8,
    "AFM jazz musicians surveyed in New Orleans, New York and San Francisco; full-time counts freelancers as well as payroll employees", None,
    "'not one said he or she was unemployed, and 85 percent reported being employed full-time as either employees (i.e., on a payroll) or as freelancers' (sentence runs from printed p. 8 to p. 9); sample size for this question is not given on that page", ["85 per"])
nea("NEA RDS jazz musicians: share working full-time in the music business, as employees or self-employed", 0.553, "share", "nea1", 11, 9,
    "RDS jazz musicians in the three metro areas", None,
    "'only 55.3 percent of the RDS-identified jazz musicians reported working full-time in the music business, either as employees or self-employed (i.e., freelancers)'; sample size for this question is not given on that page", ["55.3"])

JAZZ_T5 = [3, 33, 26, 134, 226, 225, 134, 31]
assert sum(JAZZ_T5) == 812 and round(812 / 5013, 3) == 0.162
nea("DiCola survey: respondents completing the survey, music-related income estimable", 5013, "people", "dicola", 56, 55,
    "Self-identified US musicians of all genres who earned money from music, online survey Sept 6 to Oct 28, 2011, open to the public, not a random sample", 5013,
    "Table 5 total 5,013; text: 'a total of 5,013 respondents gave us enough information to estimate their income from music-related sources'", ["5,013"], year="2011")
nea("DiCola survey: respondents whose primary genre is jazz", 872, "people", "dicola", 54, 53,
    "Respondents who listed jazz as primary genre (of 5,371 who completed the revenue question)", 872,
    "Table 4: 'Jazz 872 16.2%' primary", ["872", "16.2%"], year="2011")
nea("DiCola survey: jazz respondents in the music-income analysis (genre group jazz)", 812, "people", "dicola", 56, 55,
    "Jazz genre group in Table 5, of 5,013 with estimable music income", 812,
    "Table 5 All Income Groups, Jazz column: 812 (16.2%)", ["812"], year="2011")
low = sum(JAZZ_T5[5:])
top = sum(JAZZ_T5[:3])
nea("DiCola survey: share of jazz respondents in the three lowest music-income groups (estimated music income $17,500 or less)", round(low / 812, 4), "share", "dicola", 56, 55,
    "Jazz genre group, estimated annual music-related income (total income x share from music), 2011 dollars not adjusted", 812,
    "computed from Table 5 jazz cells 225 + 134 + 31 = 390 of 812; groups are the 51st-75th, 76th-93rd and 94th-100th percentiles of all respondents", ["225", "134", "31"], year="2011")
nea("DiCola survey: share of jazz respondents in the top three music-income groups (estimated music income $85,500 or more)", round(top / 812, 4), "share", "dicola", 56, 55,
    "Jazz genre group, estimated annual music-related income, 2011 dollars not adjusted", 812,
    "computed from Table 5 jazz cells 3 + 33 + 26 = 62 of 812; groups are the 1st, 2nd-5th and 6th-10th percentiles of all respondents", ["33", "26"], year="2011")
for lab, v, word in (("live performance", 0.37, "37 percent of their revenue from live"), ("teaching", 0.24, "24 percent of their revenue"),
                     ("salary", 0.15, "15 percent from salary income"), ("sound recordings", 0.04, "4 percent from sound recordings"), ("compositions", 0.03, "3 percent from compositions")):
    nea(f"DiCola survey: jazz musicians' average revenue share from {lab}", v, "share", "dicola", 36, 35,
        "Jazz genre group, average share of musician-based revenue in the past 12 months (survey fielded Sept to Oct 2011); the paper prints no sample size for this figure", None,
        {"live performance": "'Jazz musicians earn 37 percent of their revenue from live performances, and 15 percent from salary income'",
         "teaching": "'Jazz musicians also earn 24 percent of their revenue from teaching, on average'",
         "salary": "'Jazz musicians earn 37 percent of their revenue from live performances, and 15 percent from salary income'",
         "sound recordings": "'the average share of revenue for jazz musicians is still only 3 percent from compositions and 4 percent from sound recordings'",
         "compositions": "'the average share of revenue for jazz musicians is still only 3 percent from compositions and 4 percent from sound recordings'"}[lab],
        [word], year="2011")

ACS_POP = "Civilian employed people 16+ in the 50 states and DC whose occupation is Musicians and Singers (OCCP 2752), ACS 2024 1-year PUMS, all genres; occupation of current or most recent job"
ACS_TXT = "Computed by this script from person records with OCCP=2752, ESR 1 or 2, STATE not 72, PWGTP weights; MOE = 1.645 x standard error from replicate weights PWGTP1-PWGTP80 (successive difference replication); earnings = PERNP x ADJINC/1,000,000, all jobs, wages plus self-employment income, people with earnings above zero"
for _, r in acs.iterrows():
    add(f"ACS 2024 {r.group}: {r.metric}", round(r.value, 4 if r.unit == "share" else 0 if r.unit != "years" else 1), r.unit, "2024", ACS_POP + f"; group: {r.group}", "pums",
        "person file psam_pusa.csv and psam_pusb.csv", ACS_TXT, "computed by phase5_self_employed.py", n=r.n_unweighted,
        moe=round(r.moe_90, 4 if r.unit == "share" else 0 if r.unit != "years" else 1))
for _, r in st_acs.iterrows():
    add(f"ACS 2024 {r.state}: earnings median", round(r.earnings_median_2024usd, 0), "2024 USD per year", "2024", ACS_POP + f"; state: {r.state}", "pums",
        "person file psam_pusa.csv and psam_pusb.csv", ACS_TXT + f"; state kept because at least {NESTATES_MIN} unweighted records with earnings", "computed by phase5_self_employed.py",
        n=r.n_with_earnings, moe=round(r.earnings_median_moe90, 0))
for t, name in (("b24114", "employed musicians and singers"), ("b24124", "full time year round musicians and singers"), ("b24121", "median earnings, full time year round (2024 USD)")):
    v, m = pub[t]
    add(f"Census published ACS 2024: {name}", v, "2024 USD per year" if t == "b24121" else "people", "2024",
        "United States, civilian employed 16+" + (", full time year round" if t != "b24114" else ""), t, f"{t.upper()}_E182 and {t.upper()}_M182, row Musicians and singers, GEO_ID 0100000US",
        f"{t.upper()}_E182 = {v:.0f}, margin of error {m:.0f}", "published figure", moe=m)
for _, r in nes_us_t.iterrows():
    pop_t = f"Nonemployer businesses (no paid employees, receipts of $1,000 or more, subject to federal income tax), United States, all legal forms; NAICS {r.naics} {r.industry}"
    txt = f"United States file, ST 00, NAICS {r.naics}, LFO '-', RCPTOT_SIZE 001; receipts in thousands of dollars before expenses, not income; noise flag {r.noise_flag} (changed by under 2 percent)"
    add(f"Nonemployer 2024 NAICS {r.naics}: businesses", r.businesses, "businesses", "2024", pop_t, "nes_us", "nonemp24us.txt", txt, "published figure")
    add(f"Nonemployer 2024 NAICS {r.naics}: total receipts", r.receipts_thousand_usd, "thousand USD", "2024", pop_t, "nes_us", "nonemp24us.txt", txt, "published figure")
    add(f"Nonemployer 2024 NAICS {r.naics}: average receipts per business", round(r.avg_receipts_usd, 0), "USD per business per year", "2024", pop_t, "nes_us", "nonemp24us.txt",
        "computed: RCPTOT x 1,000 / ESTAB; receipts are before expenses and are not income", "computed from published figures")
    add(f"Nonemployer 2024 NAICS {r.naics}: sole proprietorship share of businesses", round(r.sole_proprietor_share, 4), "share", "2024", pop_t, "nes_us", "nonemp24us.txt",
        "computed: ESTAB with LFO S / ESTAB with LFO '-'", "computed from published figures")
for _, r in nes_sz.iterrows():
    add(f"Nonemployer 2024 NAICS {r.naics}: share of businesses with receipts {r.receipts_class}", round(r.share, 4), "share", "2024",
        f"Nonemployer businesses, United States, NAICS {r.naics}", "nes_us", "nonemp24us.txt, RCPTOT_SIZE classes (record layout page for class definitions)",
        f"computed: ESTAB in size class / total ESTAB; business count {int(r.businesses)}", "computed from published figures")
add("Nonemployer 2024 state file: list of states with NAICS 71151 businesses and receipts", len(nes_state[nes_state.naics == "71151"]), "states", "2024",
    "Nonemployer businesses by state, NAICS 71151 and 7111", "nes_st", "nonemp24st.txt", "full table saved as data/phase5_nonemployer_state.csv", "published figure")
add("CPI-U annual average 2000", CPI2000, "index 1982-84=100", "2000", "U.S. city average, all urban consumers, all items", "cpi", "series CUUR0000SA0, period M13, year 2000", f"value {CPI2000}", "published figure")
add("CPI-U annual average 2024", CPI2024, "index 1982-84=100", "2024", "U.S. city average, all urban consumers, all items", "cpi", "series CUUR0000SA0, period M13, year 2024", f"value {CPI2024}", "published figure")

metrics = pd.DataFrame(ROWS)
assert metrics.metric.is_unique
metrics.to_csv(DATA / "phase5_sources.csv", index=False)
back = pd.read_csv(DATA / "phase5_sources.csv")

rows11 = [("Employees, all with earnings", "employee", False), ("Employees, full time year round", "employee", True),
          ("Self-employed, all with earnings", "self-employed", False), ("Self-employed, full time year round", "self-employed", True)]
fig, ax = plt.subplots(figsize=(10, 4.4))
xmax = 0
bars = []
for i, (lab, g, ft) in enumerate(rows11):
    m = GROUPS[g] & posearn & (ftyr if ft else True)
    q1, md, q3 = (wq(earn[m], W[m], p) for p in (0.25, 0.5, 0.75))
    _, moe = estimate(f_q(0.5, m, earn))
    bars.append((lab, g, q1, md, q3, moe, int(m.sum())))
    xmax = max(xmax, q3)
for i, (lab, g, q1, md, q3, moe, n) in enumerate(bars):
    y = len(bars) - 1 - i
    ax.barh(y, q3 - q1, left=q1, height=0.45, color=BLUE if g == "self-employed" else GRAY)
    ax.plot(md, y, "o", color=INK, markersize=7, zorder=3)
    ax.text(xmax * 1.04, y, f"median {usd(md)} (+/- {usd(moe)})   n = {n:,}", va="center", fontsize=10, color=INK)
ax.set_yticks(range(len(bars)))
ax.set_yticklabels([b[0] for b in bars][::-1])
ax.set_xlim(0, xmax * 1.75)
ax.xaxis.set_major_formatter(lambda v, _: f"${v / 1000:,.0f}k")
ax.set_xlabel("Annual earnings, 2024 dollars. Bar = 25th to 75th percentile, dot = median")
ax.set_title("Self-employed musicians trail employees only among full time year round workers", loc="left", fontsize=12, color=INK)
save(fig, "11_acs_earnings_by_class.png", "Source: Census ACS 2024 1-year PUMS, occupation Musicians and Singers, all genres. Earnings from all jobs, people with earnings above zero. MOE = 90 percent, replicate weights.")

fig, ax = plt.subplots(figsize=(10, 6.4))
labs = [lab for _, lab in CLASSES]
plabs = [lab.replace("$", chr(92) + "$") for lab in labs]
for k, (code, color, off) in enumerate((("71151", BLUE, -0.2), ("7111", GRAY, 0.2))):
    s = nes_sz[nes_sz.naics == code].set_index("receipts_class").share.reindex(labs)
    y = np.arange(len(labs))[::-1]
    ax.barh(y + off, s.to_numpy() * 100, height=0.38, color=color, label=f"NAICS {code}: " + ("independent artists, writers, performers" if code == "71151" else "performing arts companies"))
    for yy, v in zip(y + off, s.to_numpy() * 100):
        ax.text(v + 0.6, yy, f"{v:.1f}%", va="center", fontsize=8.5, color=INK)
ax.set_yticks(np.arange(len(labs))[::-1])
ax.set_yticklabels(plabs)
ax.set_xlim(0, 45)
ax.set_xlabel("Share of nonemployer businesses (percent)")
ax.legend(loc="lower right", frameon=False)
ax.set_title("Most nonemployer arts businesses take in under $25,000 a year, before expenses", loc="left", fontsize=12, color=INK)
save(fig, "12_nonemployer_receipts_classes.png", "Source: Census Nonemployer Statistics 2024, United States file. Receipts are before expenses and are not income. Not specific to jazz.")

emp_med, se_med = pick("employee", "earnings median"), pick("self-employed", "earnings median")
items = [
    ("ACS 2024: employees\n(all genres, earnings from all jobs)", emp_med.value, emp_med.value, f"median {usd(emp_med.value)} +/- {usd(emp_med.moe_90)}", BLUE, 1.0),
    ("ACS 2024: self-employed\n(all genres, earnings from all jobs)", se_med.value, se_med.value, f"median {usd(se_med.value)} +/- {usd(se_med.moe_90)}", BLUE, 1.0),
    ("NEA 2000: union members who play\njazz (music income only, 4 metros)", 30000 * INFL, 30000, f"median class {usd(30000 * INFL)} in 2024 dollars (published {usd(30000)} in 2000 dollars)", GRAY, 1.0),
    ("NEA 2000: jazz musicians, respondent-\ndriven sample (music income, 3 metros)", 9501 * INFL, 9501, f"median class {usd(9501 * INFL)} in 2024 dollars (published {usd(9501)} in 2000 dollars)", GRAY, 1.0),
]
fig, ax = plt.subplots(figsize=(10.5, 4.8))
for i, (lab, v, orig, txt, color, a) in enumerate(items):
    y = len(items) - 1 - i
    ax.barh(y, v, height=0.5, color=color)
    ax.text(v + 1200, y, txt, va="center", fontsize=9.5, color=INK)
ax.set_yticks(range(len(items)))
ax.set_yticklabels([i[0] for i in items][::-1], fontsize=9.5)
ax.set_xlim(0, 150000)
ax.xaxis.set_major_formatter(lambda v, _: f"${v / 1000:,.0f}k")
ax.set_xlabel("Typical annual income, 2024 dollars. Different surveys, years and income definitions: read side by side, do not subtract")
ax.set_title("Different measures of typical musician pay: do not compare bars one for one", loc="left", fontsize=12, color=INK)
save(fig, "13_jazz_studies_vs_acs.png", "Sources: Census ACS 2024 PUMS (median earnings); NEA Changing the Beat Vols II and III (median income class, 2000, CPI-U 2000 to 2024 x%.4f). NEA medians are class midpoints." % INFL)

assert (acs[acs.unit == "share"].value.between(0, 1)).all()
assert st_acs.share_self_employed.between(0, 1).all() and nes_sz.share.between(0, 1).all() and nes_us_t.sole_proprietor_share.between(0, 1).all()
assert back[back.unit == "share"].value.between(0, 1).all()
assert abs(nes_sz.groupby("naics").share.sum() - 1).max() < 1e-9
assert (st_acs.n_with_earnings >= NESTATES_MIN).all()
for _, r in check_pub.iterrows():
    assert abs(r.ratio_ours_to_published - 1) < 0.10, r.to_dict()
assert abs(pick("all employed", "weighted workers").value / pub["b24114"][0] - 1) < 0.10
assert abs(pick("employee", "share of all employed musicians and singers").value + pick("self-employed", "share of all employed musicians and singers").value - 1) < 0.06

state_records = st_acs.round(4).to_dict("records")
payload = {
    "title": "Phase 5: musicians and singers including the self-employed",
    "generated": ACCESSED,
    "notes": [
        "ACS earnings cover all jobs in the year for people whose current or most recent job is Musicians and Singers; genre is not recorded, so nothing here is specific to jazz.",
        "Nonemployer receipts are before expenses and are not income.",
        "BLS OEWS wages (Phase 1) are hourly and cover employees only; they are not mixed with the figures here.",
        "NEA figures are 2000 dollars; 2024-dollar values use CPI-U annual averages 2000 and 2024.",
    ],
    "cpi": {"cpi_2000": CPI2000, "cpi_2024": CPI2024, "factor": round(INFL, 4)},
    "metrics": back.where(back.notna(), None).to_dict("records"),
    "tables": {
        "acs_musicians": acs.round(4).to_dict("records"),
        "acs_states": state_records,
        "acs_vs_published": check_pub.round(4).to_dict("records"),
        "nonemployer_us": nes_us_t.round(4).to_dict("records"),
        "nonemployer_size_classes": nes_sz.round(4).to_dict("records"),
        "nonemployer_state": nes_state.round(4).where(nes_state.notna(), None).to_dict("records"),
        "dicola_jazz_income_groups": dict(zip(["1st", "2nd-5th", "6th-10th", "11th-25th", "26th-50th", "51st-75th", "76th-93rd", "94th-100th"], JAZZ_T5)),
    },
}


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return None if o != o else float(o)
    return o


PORTFOLIO_JSON.write_text(json.dumps(clean(payload), indent=1), encoding="utf8")

loaded = json.loads(PORTFOLIO_JSON.read_text(encoding="utf8"))
for a, b in zip(back.to_dict("records"), loaded["metrics"]):
    for k in ("metric", "value", "unit", "url", "page_or_table", "date_accessed"):
        assert a[k] == b[k] or (isinstance(a[k], float) and abs(a[k] - b[k]) < 1e-9), (k, a[k], b[k])
assert len(loaded["metrics"]) == len(back)
csv_vals = {round(float(v), 4) for v in back.value}
for t, f in (("acs_musicians", "phase5_acs_musicians.csv"), ("acs_states", "phase5_acs_states.csv"), ("nonemployer_us", "phase5_nonemployer_us.csv"),
             ("nonemployer_size_classes", "phase5_nonemployer_size_classes.csv"), ("acs_vs_published", "phase5_acs_vs_published.csv")):
    disk = pd.read_csv(DATA / f)
    mem = pd.DataFrame(loaded["tables"][t])
    assert list(disk.columns) == list(mem.columns) and len(disk) == len(mem), t
    for c in disk.columns:
        if disk[c].dtype.kind in "fi":
            assert np.allclose(disk[c].to_numpy(float), mem[c].to_numpy(float), atol=1e-3, equal_nan=True), (t, c)
acs_in_sources = {(r.group, r.metric) for _, r in acs.iterrows()}
assert all(f"ACS 2024 {g}: {m}" in set(back.metric) for g, m in acs_in_sources)
assert loaded["cpi"]["cpi_2000"] in set(back.value) and loaded["cpi"]["cpi_2024"] in set(back.value)

print("ACS records in occupation (employed, 50 states + DC):", len(pop), " weighted:", round(W.sum()))
print(acs.round(3).to_string(index=False))
print(st_acs.round(3).to_string(index=False))
print(check_pub.round(3).to_string(index=False))
print(nes_us_t.round(3).to_string(index=False))
print("CPI factor 2000->2024:", round(INFL, 4))
print("sources rows:", len(back), " metrics in JSON:", len(loaded["metrics"]))
print("ALL ASSERTS PASSED")
