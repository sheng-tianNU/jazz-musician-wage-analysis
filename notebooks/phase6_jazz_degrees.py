import json
import sys
import urllib.request
import zipfile
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from lxml import html

sys.path.insert(0, str(Path(__file__).resolve().parent))
from style import BLUE, GRAY, INK, MUTED, ROOT, save

DATA = ROOT / "data"
RAW = DATA / "raw_phase6_degrees"
WEB = ROOT / "data" / "raw_phase6_degrees" / "jazz_degrees.json"
ACCESSED = "2026-12-22"
YEARS = range(2015, 2025)
JAZZ = "50.0910"
JAZZ_TITLE = "Jazz/Jazz Studies."
NOT_STATES = ["AS", "FM", "GU", "MH", "MP", "PR", "PW", "VI"]
LEVELS = {
    1: "Certificate, under 1 year", 20: "Certificate, under 12 weeks",
    21: "Certificate, 12 weeks to 1 year", 2: "Certificate, 1 to 2 years",
    4: "Certificate, 2 to 4 years", 6: "Postbaccalaureate certificate",
    8: "Post-master's certificate", 3: "Associate's degree", 5: "Bachelor's degree",
    7: "Master's degree", 17: "Doctor's degree - research/scholarship",
    18: "Doctor's degree - professional practice", 19: "Doctor's degree - other",
}
DEGREES = {"associate": [3], "bachelor": [5], "master": [7], "doctor": [17, 18, 19]}
DEGREE_CODES = sum(DEGREES.values(), [])
SCOPE = "50 states and DC, Title IV institutions"
DIGEST = {2015: "16", 2016: "17", 2017: "18", 2018: "19", 2019: "20", 2020: "21", 2021: "22", 2022: "23"}

IPEDS = "https://nces.ed.gov/ipeds/datacenter/data/"
CIP_URL = "https://nces.ed.gov/ipeds/cipcode/Files/CIPCode2020.csv"
PC_URL = "https://public.projectionscentral.org/Projections/LongTerm?page=5"
ONET_URL = "https://www.onetonline.org/link/summary/27-2042.00"
OEWS_URL = "https://www.bls.gov/oes/special-requests/oesm25all.zip"


def digest_url(edition):
    return f"https://nces.ed.gov/programs/digest/d{edition}/tables/dt{edition}_318.30.asp"


def fetch(url, name):
    path = RAW / name
    if not path.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "research-script"})
        path.write_bytes(urllib.request.urlopen(request, timeout=60).read())
    return path


def academic(year):
    return f"{year - 1}-{year % 100:02d}"


def read_csv_in_zip(path, wanted, release=-1):
    with zipfile.ZipFile(path) as archive:
        names = sorted(archive.namelist(), key=lambda n: "_rv" in n.lower())
        with archive.open(names[release]) as handle:
            frame = pd.read_csv(handle, encoding="latin-1", dtype=str,
                                usecols=lambda c: c.strip().lstrip("\ufeffï»¿") in wanted)
    return names[release], frame.rename(columns=lambda c: c.strip().lstrip("\ufeffï»¿"))


def completions(year, release=-1):
    member, awards = read_csv_in_zip(
        fetch(f"{IPEDS}C{year}_A.zip", f"C{year}_A.zip"),
        {"UNITID", "CIPCODE", "MAJORNUM", "AWLEVEL", "CTOTALT", "CTOTALM", "CTOTALW"}, release)
    _, schools = read_csv_in_zip(fetch(f"{IPEDS}HD{year}.zip", f"HD{year}.zip"), {"UNITID", "STABBR", "PSET4FLG"})
    awards["CIPCODE"] = awards["CIPCODE"].str.strip()
    awards = awards[awards["CIPCODE"].str.match(r"50\.09\d\d$")]
    numeric = awards.columns.drop("CIPCODE")
    awards[numeric] = awards[numeric].astype(int)
    schools["UNITID"] = schools["UNITID"].astype(int)
    merged = awards.merge(schools, on="UNITID", how="left", validate="many_to_one")
    assert merged["STABBR"].notna().all(), f"{year}: school without a state"
    assert set(merged["AWLEVEL"]) <= set(LEVELS), f"{year}: unknown or total award level"
    key = ["UNITID", "CIPCODE", "MAJORNUM", "AWLEVEL"]
    assert not merged.duplicated(key).any(), f"{year}: duplicate rows"
    assert (merged["CTOTALT"] == merged["CTOTALM"] + merged["CTOTALW"]).all(), f"{year}: men + women"
    in_scope = ~merged["STABBR"].isin(NOT_STATES) & (merged["PSET4FLG"].str.strip() == "1")
    return member, merged.assign(year=year, in_scope=in_scope)


def digest_rows(year):
    edition = DIGEST[year]
    tree = html.parse(str(fetch(digest_url(edition), f"dt{edition}_318.30.html"))).getroot()
    assert academic(year) in " ".join(tree.text_content().split())
    rows = []
    for tr in tree.iter("tr"):
        cells = [" ".join(c.text_content().split()) for c in tr]
        if len(cells) == 10:
            rows.append([cells[0]] + cells[1:])
    names = [r[0].lower() for r in rows]

    def counts(row):
        return [int(row[i].replace(",", "")) for i in (1, 4, 7)]

    jazz = counts(rows[names.index("jazz/jazz studies")])
    block = rows[names.index("music, general"):names.index("music, other") + 1]
    music = [sum(col) for col in zip(*map(counts, block))]
    return jazz, music


cip = pd.read_csv(fetch(CIP_URL, "CIPCode2020.csv"), encoding="latin-1", dtype=str)
cip["code"] = cip["CIPCode"].str.strip('="')
assert cip.loc[cip["code"] == JAZZ, "CIPTitle"].item() == JAZZ_TITLE
print(f"CIP {JAZZ}: {JAZZ_TITLE!r} confirmed in the NCES CIP 2020 file")

members, frames = {}, []
for year in YEARS:
    members[year], frame = completions(year)
    frames.append(frame)
music = pd.concat(frames, ignore_index=True)
scope = music[music["in_scope"]]
jazz = scope[scope["CIPCODE"] == JAZZ]
first = jazz[jazz["MAJORNUM"] == 1]


def degree_table(frame):
    by_level = frame.pivot_table(index="year", columns="AWLEVEL", values="CTOTALT",
                                 aggfunc="sum", fill_value=0).reindex(YEARS, fill_value=0)
    return pd.DataFrame({name: by_level.reindex(columns=codes, fill_value=0).sum(axis=1)
                         for name, codes in DEGREES.items()})


table = degree_table(first)
table["degrees"] = first[first["AWLEVEL"].isin(DEGREE_CODES)].groupby("year")["CTOTALT"].sum()
table["certificates"] = first[~first["AWLEVEL"].isin(DEGREE_CODES)].groupby("year")["CTOTALT"].sum()
table["all_awards"] = first.groupby("year")["CTOTALT"].sum()
second = jazz[(jazz["MAJORNUM"] == 2) & jazz["AWLEVEL"].isin(DEGREE_CODES)]
table["second_major_degrees"] = second.groupby("year")["CTOTALT"].sum()
outside = music[~music["in_scope"] & (music["CIPCODE"] == JAZZ) & (music["MAJORNUM"] == 1)
                & music["AWLEVEL"].isin(DEGREE_CODES)]
table["outside_scope_degrees"] = outside.groupby("year")["CTOTALT"].sum()
table = table.fillna(0).astype(int)
all_music = degree_table(scope[scope["MAJORNUM"] == 1])
table["all_music_degrees"] = all_music.sum(axis=1)

assert (table["degrees"] == table[list(DEGREES)].sum(axis=1)).all()
assert (table["all_awards"] == table["degrees"] + table["certificates"]).all()
print("PASS: every yearly total equals the sum by award level")

for year in DIGEST:
    jazz_nces, music_nces = digest_rows(year)
    _, early = completions(year, release=0)
    early = early[early["in_scope"] & (early["MAJORNUM"] == 1)]
    columns = ["bachelor", "master", "doctor"]
    ours = degree_table(early[early["CIPCODE"] == JAZZ]).loc[year, columns].tolist()
    ours_music = degree_table(early).loc[year, columns].tolist()
    assert table.loc[year, columns].tolist() == jazz_nces, year
    assert ours == jazz_nces, (year, ours, jazz_nces)
    assert ours_music == music_nces, (year, ours_music, music_nces)
    print(f"PASS: {academic(year)} jazz bachelor's/master's/doctor's {ours} and all music {ours_music} "
          f"match NCES Digest table 318.30 (d{DIGEST[year]})")

projection = next(r for r in json.loads(fetch(PC_URL, "projections_central_longterm_page5.json").read_text())["rows"]
                  if r["OccCode"] == "27-2042" and r["Area"].strip() == "United States")
assert (projection["BaseYear"], projection["ProjYear"]) == ("2024", "2034")
openings = int(projection["AvgAnnualOpenings"])
jobs_2024 = int(projection["Base"])

onet = html.parse(str(fetch(ONET_URL, "onet_27-2042.html"))).getroot()
for node in onet.xpath("//script|//style|//select"):
    node.drop_tree()
onet_text = " ".join(onet.text_content().split())
onet_openings = int(onet_text.split("Projected job openings (2025-2035) ")[1].split()[0].replace(",", ""))
onet_jobs = int(onet_text.split("Employment (2025) ")[1].split()[0].replace(",", ""))

wages = pd.read_csv(DATA / "creative_occ_2025.csv", dtype=str)
payroll = int(wages[(wages["AREA"] == "99") & (wages["OCC_CODE"] == "27-2042")
                    & (wages["I_GROUP"] == "cross-industry") & (wages["OWN_CODE"] == "1235")]["TOT_EMP"].item())

latest = max(YEARS)
now = table.loc[latest]
per_100 = 100 * now["degrees"] / openings
music_per_100 = 100 * now["all_music_degrees"] / openings
print()
print(table.rename(index=academic).to_string())
print()
print(f"{academic(latest)}: {now['degrees']} jazz degrees, {now['all_music_degrees']:,} music degrees of all kinds")
print(f"10-year average: {table['degrees'].mean():.1f} jazz degrees; range {table['degrees'].min()} to {table['degrees'].max()}")
print(f"Openings a year, 2024-34: {openings:,}; jobs in 2024: {jobs_2024:,}; payroll jobs May 2025: {payroll:,}")
print(f"O*NET 2025-35: {onet_openings:,} openings, {onet_jobs:,} jobs in 2025")
print(f"Per 100 yearly openings: {per_100:.1f} jazz degrees, {music_per_100:.1f} music degrees")
print(f"With {onet_openings:,} openings instead: {100 * now['degrees'] / onet_openings:.1f} and "
      f"{100 * now['all_music_degrees'] / onet_openings:.1f}")
print(f"Jazz share of music degrees: {100 * now['degrees'] / now['all_music_degrees']:.1f}%")

rows = []


def add(period, measure, level, major, geography, value, publisher, dataset, locator, url, accessed=ACCESSED):
    rows.append([period, measure, level, major, geography, value, publisher, dataset, locator, url, accessed])


NCES = "U.S. Department of Education, National Center for Education Statistics (NCES)"
for year in YEARS:
    release = "provisional" if year == latest else "final/revised"
    source = (NCES, f"IPEDS Completions Data File, {academic(year)} (C{year}_A, {release})")
    where = f"{members[year]}, CIPCODE {JAZZ}; STABBR and PSET4FLG from HD{year}"
    link = f"{IPEDS}C{year}_A.zip"
    counts = first[first["year"] == year].groupby("AWLEVEL")["CTOTALT"].sum()
    for code, value in counts.items():
        add(academic(year), "jazz awards", LEVELS[code], "first", SCOPE, value,
            *source, f"{where}, MAJORNUM 1, AWLEVEL {code}", link)
    line = table.loc[year]
    add(academic(year), "jazz degrees, total", "associate's to doctor's", "first", SCOPE,
        line["degrees"], *source, f"{where}, MAJORNUM 1, AWLEVEL 3+5+7+17+18+19", link)
    add(academic(year), "jazz degrees, second major", "associate's to doctor's", "second", SCOPE,
        line["second_major_degrees"], *source, f"{where}, MAJORNUM 2, same levels", link)
    add(academic(year), "jazz degrees, outside NCES table scope", "associate's to doctor's", "first", "US territories or non-Title IV",
        line["outside_scope_degrees"], *source, f"{where}, MAJORNUM 1, same levels", link)
    add(academic(year), "all music degrees, total", "associate's to doctor's", "first", SCOPE,
        line["all_music_degrees"], *source,
        f"{members[year]}, CIPCODE 50.0901 to 50.0999, MAJORNUM 1, same levels; STABBR and PSET4FLG from HD{year}", link)
for year, edition in DIGEST.items():
    for level, value in zip(("Bachelor's degree", "Master's degree", "Doctor's degree"), digest_rows(year)[0]):
        add(academic(year), "jazz degrees, published check", level, "as published", SCOPE, value, NCES,
            f"Digest of Education Statistics 20{edition}", "Table 318.30, row 'Jazz/jazz studies'", digest_url(edition))
PMP = "Projections Management Partnership, Projections Central (secondary: national row links to BLS Employment Projections)"
for measure, field in (("musician openings, annual average", "AvgAnnualOpenings"), ("musician jobs in 2024", "Base")):
    add("2024-2034" if field != "Base" else "2024", measure, "", "", "United States", int(projection[field]), PMP,
        "Long-Term Projections, 2024-2034, United States row", f"OccCode 27-2042, field {field}", PC_URL)
ONET = "O*NET OnLine (secondary: quotes BLS 2025-2035 employment projections)"
add("2025-2035", "musician openings, period basis not stated on page", "", "", "United States", onet_openings, ONET,
    "Summary Report 27-2042.00, Musicians and Singers", "Wages & Employment Trends, 'Projected job openings (2025-2035)'", ONET_URL)
add("2025", "musician jobs in 2025", "", "", "United States", onet_jobs, ONET,
    "Summary Report 27-2042.00, Musicians and Singers", "Wages & Employment Trends, 'Employment (2025)'", ONET_URL)
add("May 2025", "payroll musicians", "", "", "United States", payroll, "U.S. Bureau of Labor Statistics",
    "Occupational Employment and Wage Statistics, May 2025, all data",
    "all_data_M_2025.xlsx, sheet 'All May 2025 data', row 476, TOT_EMP", OEWS_URL, "2026-10-03 to 2026-10-04")
out = pd.DataFrame(rows, columns=["period", "measure", "award_level", "major", "geography", "value", "publisher",
                                  "dataset", "table_or_file", "url", "accessed"])
out.to_csv(DATA / "phase6_jazz_degrees.csv", index=False)
print("wrote", DATA / "phase6_jazz_degrees.csv", len(out), "rows")

labels = [academic(y) for y in YEARS]
parts = [("Bachelor's", table["bachelor"], BLUE), ("Master's", table["master"], "#86b6ef"),
         ("Associate's and doctor's", table["associate"] + table["doctor"], GRAY)]
fig, ax = plt.subplots(figsize=(9, 4.8))
base = pd.Series(0, index=table.index)
for name, values, color in parts:
    ax.bar(labels, values, bottom=base, color=color, width=0.62, label=name, edgecolor="#fcfcfb", linewidth=1.2)
    base = base + values
for x, total in enumerate(table["degrees"]):
    ax.text(x, total + 8, str(total), ha="center", color=INK, fontsize=10)
ax.grid(axis="y", color="#e6e5e0")
ax.grid(axis="x", visible=False)
ax.set_ylim(0, table["degrees"].max() * 1.2)
ax.tick_params(length=0)
ax.set_ylabel("Degrees awarded")
ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=9.5, labelcolor=MUTED)
ax.set_title(f"US colleges award about {round(table['degrees'].mean(), -1):.0f} jazz degrees a year",
             loc="left", color=INK, fontsize=13, fontweight="bold")
save(fig, "14_jazz_degrees_by_year.png",
     "Source: NCES IPEDS Completions, CIP 50.0910, first majors, Title IV colleges in 50 states and DC. 2023-24 is provisional. Certificates not shown.")

bars = [(f"Jazz degrees, {academic(latest)}", now["degrees"], BLUE),
        (f"All music degrees, {academic(latest)}", now["all_music_degrees"], GRAY),
        ("Musician and singer openings\na year, 2024-34, all genres", openings, GRAY)]
fig, ax = plt.subplots(figsize=(9, 3.4))
ax.barh([b[0] for b in bars], [b[1] for b in bars], color=[b[2] for b in bars], height=0.5)
for y, (_, value, _) in enumerate(bars):
    ax.text(value + openings * 0.01, y, f"{value:,}", va="center", color=INK, fontsize=10)
ax.invert_yaxis()
ax.set_xlim(0, max(b[1] for b in bars) * 1.12)
ax.tick_params(length=0)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
ax.set_title(f"Music degrees outnumber musician openings; {100 * now['degrees'] / now['all_music_degrees']:.0f}% are in jazz",
             loc="left", color=INK, fontsize=13, fontweight="bold")
save(fig, "15_degrees_vs_openings.png",
     "Source: NCES IPEDS Completions (first majors, Title IV colleges in 50 states and DC); Projections Central, republishing BLS projections, SOC 27-2042.\n"
     "This compares sizes. It is not a placement rate: these sources do not link graduates to openings.")

web = {
    "title": "Jazz degrees awarded in the US each year",
    "cip": {"code": JAZZ, "title": JAZZ_TITLE, "url": CIP_URL},
    "scope": "First majors, Title IV colleges in 50 states and DC, associate's to doctor's degrees; certificates excluded",
    "years": [{"year": academic(y), **{k: int(table.loc[y, k]) for k in [*DEGREES, "degrees", "all_music_degrees"]},
               "provisional": y == latest, "url": f"{IPEDS}C{y}_A.zip"} for y in YEARS],
    "jobs": [
        {"label": "Musician and singer openings a year, 2024-34", "value": openings, "url": PC_URL,
         "source": "Projections Central, republishing BLS"},
        {"label": "Payroll musicians, May 2025", "value": payroll, "url": OEWS_URL, "source": "BLS OEWS"}],
    "source": "NCES, IPEDS Completions Data Files", "accessed": ACCESSED,
}
WEB.write_text(json.dumps(web, indent=1), encoding="utf-8")
assert WEB.stat().st_size < 10_000
print("wrote", WEB, WEB.stat().st_size, "bytes")
