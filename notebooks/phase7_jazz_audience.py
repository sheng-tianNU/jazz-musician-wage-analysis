import json
import re
import statistics
import sys
from html import unescape
from pathlib import Path

import openpyxl
import pandas as pd
import pdfplumber
import pypdfium2
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from style import BLUE, FIG, GRAY, INK, MUTED, ROOT, plt, save

RAW = ROOT / "data" / "raw_phase7_audience"
CSV = ROOT / "data" / "phase7_jazz_audience.csv"
WEB = ROOT / "data" / "raw_phase7_audience" / "jazz_audience.json"
ACCESSED = "2026-12-22"
NEA = "National Endowment for the Arts"
ARTS = "https://www.arts.gov/sites/default/files/"
LUM = "https://luminatedata.com/wp-content/uploads/"
CENSUS = "https://www2.census.gov/"
ORIGINAL = "original report"

SOURCES = {
    "rr27": ("nea_research_report_27.pdf", ARTS + "NEA-Research-Report-27.pdf", NEA,
             "Arts Participation in America: 1982-1992 (Research Division Report #27)",
             "John P. Robinson; Jack Faucett Associates", 1993, ORIGINAL),
    "sppa2002": ("nea_sppa_2002.pdf", ARTS + "NEASurvey2004.pdf", NEA,
                 "2002 Survey of Public Participation in the Arts (Research Division Report #45)",
                 "BBC Research & Consulting", 2004, ORIGINAL),
    "sppa2008": ("nea_sppa_2008.pdf", ARTS + "2008-SPPA.pdf", NEA,
                 "2008 Survey of Public Participation in the Arts (Research Report #49)",
                 "Kevin Williams and David Keen, BBC Research & Consulting", 2009, ORIGINAL),
    "high2012": ("nea_sppa_2012_highlights.pdf", ARTS + "highlights-from-2012-sppa-revised-oct-2015.pdf", NEA,
                 "How a Nation Engages with Art: Highlights from the 2012 Survey of Public Participation in the Arts "
                 "(Research Report #57, revised October 2015)", "NEA Office of Research & Analysis", 2013, ORIGINAL),
    "decade2012": ("nea_sppa_2012_decade.pdf", ARTS + "2012-sppa-feb2015.pdf", NEA,
                   "A Decade of Arts Engagement: Findings from the Survey of Public Participation in the Arts, "
                   "2002-2012 (Research Report #58)", "Bohne Silber and Tim Triplett", 2015, ORIGINAL),
    "trends2017": ("nea_sppa_2017_preview.pdf", ARTS + "2017-sppapreviewREV-sept2018.pdf", NEA,
                   "U.S. Trends in Arts Attendance and Literary Reading: 2002-2017",
                   "NEA Office of Research & Analysis", 2018, ORIGINAL),
    "facts2017": ("nea_sppa_2017_fact_sheet.pdf", ARTS + "SPPA2018_fact_sheet.pdf", NEA,
                  "Arts Attendance and National Endowment for the Arts Grantmaking in 2017 (fact sheet)",
                  "", 2018, ORIGINAL),
    "high2022": ("nea_sppa_2022_highlights.pdf", ARTS + "2022-SPPA-final.pdf", NEA,
                 "Arts Participation Patterns in 2022: Highlights from the Survey of Public Participation in the Arts",
                 "NEA Office of Research & Analysis", 2023, ORIGINAL),
    "full2022": ("nea_sppa_2022_comprehensive.pdf", ARTS + "SPPA_Comprehensive_Report_FINAL.pdf", NEA,
                 "By All Means, the Arts: A Full Report of the 2022 Survey of Public Participation in the Arts",
                 "Mikael Pelz, Meng Tian, James Murdoch and Dennis Okyere, 2M Research", 2025, ORIGINAL),
    "tables2022": ("nea_sppa_2022_demographic_tables_core.xlsx", ARTS + "DemographicTables-2022-Core.xlsx", NEA,
                   "Percent of U.S. adults attending performing arts events, by demographic subgroup: 2017, 2022 "
                   "(data tables for Arts Participation Patterns in 2022)", "", 2023, ORIGINAL),
    "doc2017": ("census_cps_techdoc_sppa_2017.pdf", CENSUS + "programs-surveys/cps/techdocs/cpsjul17.pdf",
                "U.S. Census Bureau", "Current Population Survey, July 2017: technical documentation, "
                "Survey of Public Participation in the Arts Supplement", "", 2017, ORIGINAL),
    "doc2022": ("census_cps_techdoc_sppa_2022.pdf", CENSUS + "programs-surveys/cps/techdocs/cpsjul22.pdf",
                "U.S. Census Bureau", "Current Population Survey, July 2022: technical documentation, "
                "Public Participation in the Arts Supplement", "", 2022, ORIGINAL),
    "statab": ("census_statab_2009_t1103.pdf",
               CENSUS + "library/publications/2008/compendia/statab/128ed/tables/09s1103.pdf", "U.S. Census Bureau",
               "Statistical Abstract of the United States: 2009, Table 1103, Profile of Consumer Expenditures for "
               "Sound Recordings", "", 2008, "secondary: Census Bureau quoting the RIAA Consumer Profile"),
    "n2014": ("nielsen_2014_year_end.pdf",
              "https://develop.nielsen.com/wp-content/uploads/sites/2/2019/04/201420Nielsen20Music20US20Report.pdf",
              "Nielsen", "2014 Nielsen Music U.S. Report", "", 2015, ORIGINAL),
    "n2015": ("nielsen_2015_jazz_insight.html",
              "https://www.nielsen.com/insights/2016/brands-that-engage-with-jazz-fans-wont-be-left-singing-the-blues/",
              "Nielsen", "Brands That Engage with Jazz Fans Won't Be Left Singing the Blues", "", 2016,
              "secondary: Nielsen article quoting its own 2015 U.S. Music Report"),
    "n2016": ("nielsen_2016_year_end.pdf",
              "https://develop.nielsen.com/wp-content/uploads/sites/2/2019/04/2016-year-end-music-report-us.pdf",
              "Nielsen", "Nielsen Music Year-End Report U.S. 2016", "", 2017, ORIGINAL),
    "n2017": ("nielsen_2017_year_end.pdf",
              "https://www.nielsen.com/wp-content/uploads/sites/2/2019/04/2017-year-end-music-report-us.pdf",
              "Nielsen", "Nielsen Music 2017 Year-End Music Report U.S.", "", 2017, ORIGINAL),
    "n2019": ("nielsen_2019_year_end.pdf",
              "https://cnm.fr/wp-content/uploads/2021/08/NIELSEN_2019_YEARENDreportUS.pdf",
              "Nielsen", "Nielsen Music Year-End Music Report U.S. 2019", "", 2020,
              "original report, copy hosted by the Centre national de la musique (France)"),
    "m2021": ("mrc_2021_year_end.pdf", LUM + "2022/01/MRC_YEAREND_2021_US_FNL-1.pdf",
              "MRC Data (now Luminate)", "Year-End Report U.S. 2021", "", 2022, ORIGINAL),
    "l2022": ("luminate_2022_year_end.pdf", LUM + "2023/01/Luminate_US-YearEndReport_2022_FINAL.pdf",
              "Luminate", "United States 2022 Luminate Year-End Music Report", "", 2023, ORIGINAL),
    "mbw2023": ("mbw_2023_jazz_classical.html",
                "https://www.musicbusinessworldwide.com/taylor-swifts-music-is-streamed-more-in-the-us-than-the-"
                "entire-jazz-and-classical-genres/", "Music Business Worldwide",
                "Taylor Swift's music is streamed more in the US than the entire Jazz and Classical genres",
                "Murray Stassen", 2024, "secondary: Music Business Worldwide quoting Luminate's 2023 report"),
    "l2024": ("luminate_2024_year_end.pdf", LUM + "2025/01/Luminate_Year-End_Report_2024.pdf",
              "Luminate", "2024 Year-End Music Report", "", 2025, ORIGINAL),
    "l2025": ("luminate_2025_year_end.pdf", LUM + "2026/01/2025-Year-End-Music-Report-1.2026.pdf",
              "Luminate", "2025 Year-End Music Report", "", 2026, ORIGINAL),
}

NCS = "A: National Crime Survey supplement"
CPS = "B: Current Population Survey supplement"
CPS22 = "C: Current Population Survey supplement, reworded in 2022"
RATIO_OLD = "1,500 streams = 1 album"
RATIO_NEW = "1,250 paid or 3,750 ad-supported streams = 1 album"


def fetch(key):
    name, url = SOURCES[key][:2]
    path = RAW / name
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        reply = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=300)
        reply.raise_for_status()
        path.write_bytes(reply.content)
    return path


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def page_text(key, page):
    doc = pypdfium2.PdfDocument(fetch(key))
    text = doc[page - 1].get_textpage().get_text_bounded()
    doc.close()
    return squash(text.replace("\ufffe", "-"))


def html_text(key):
    text = fetch(key).read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", text)
    return squash(unescape(re.sub(r"<[^>]+>", " ", text)))


def quote(text, pattern):
    found = re.search(pattern, text)
    assert found, f"wording not found: {pattern}"
    return found.group().strip()


def numbers(text):
    return [float(n) for n in re.findall(r"\d+(?:\.\d+)?", text)]


def layout_rows(key, page):
    with pdfplumber.open(fetch(key)) as pdf:
        words = pdf.pages[page - 1].extract_words()
    middle = lambda w: (w["top"] + w["bottom"]) / 2
    rows = []
    for head in words:
        if head["text"].lower().startswith("jazz"):
            row = sorted((w for w in words if abs(middle(w) - middle(head)) < 4 and w["x0"] > head["x0"]),
                         key=lambda w: w["x0"])
            rows.append([float(w["text"].rstrip("%")) for w in row if re.fullmatch(r"\d+(\.\d+)?%?", w["text"])])
    return rows


rows, seen = [], {}


def add(series, year, value, unit, key, where, pdf_page, wording, group, note=""):
    name, url, publisher, title, author, published, kind = SOURCES[key] if key else ("",) * 7
    rows.append(dict(series=series, survey_year=year, value=value, unit=unit, comparable_group=group,
                     publisher=publisher, report_title=title, author=author, publication_year=published,
                     table_or_page=where, pdf_page=pdf_page, url=url, access_date=ACCESSED if key else "",
                     exact_wording=wording, source_type=kind, note=note, raw_file=name))
    seen[series, year] = value


fig37 = quote(page_text("sppa2008", 26), r"Jazz\*(?: [\d.]+ %){4}(?: [\d.]+){4}")
values37 = numbers(fig37)
header37 = quote(page_text("sppa2008", 26), r"1982 1992 2002 2008 1982 1992 2002 2008")
years37 = [int(y) for y in numbers(header37)]
rate = dict(zip(years37[:4], values37[:4]))
count = dict(zip(years37[4:], values37[4:]))

table13 = layout_rows("rr27", 30)[0]
assert table13[-1] == rate[1992]
rate[1985] = table13[-2]

text58 = page_text("decade2012", 22)
fig18 = quote(text58, r"Jazz(?: [\d.]+%){3}")
text57 = page_text("high2012", 13)
bullet57 = quote(text57, r"Jazz \([\d.]+ percent, or [\d.]+ million adults\)")
rate[2012], count[2012] = numbers(bullet57)

table2017 = quote(page_text("trends2017", 10), r"Jazz music(?: [\d.]+%){4}")
facts = page_text("facts2017", 2)
fact2017 = quote(facts, r"In 2017, [\d.]+% of U\.S\. adults \([\d.]+ million people\) attended a jazz concert")
rate[2017] = numbers(table2017)[3]
count[2017] = numbers(fact2017)[2]

fig3 = quote(page_text("high2022", 9), r"Jazz music(?: [\d.]+%){2}")
rate[2022] = numbers(fig3)[1]
sheet = openpyxl.load_workbook(fetch("tables2022"), data_only=True)["Performing-arts"]
assert sheet["C3"].value == "Jazz music" and sheet["A5"].value == "All adults"

first = quote(page_text("sppa2002", 17), r"Jazz\*(?: [\d.]+ %){3}(?: [\d.]+){3}")
assert numbers(first) == values37[:3] + values37[4:7]
assert numbers(fig18) == [rate[2002], rate[2008], rate[2012]]
assert numbers(table2017) == [rate[2002], rate[2008], rate[2012], rate[2017]]
assert numbers(fig3)[0] == numbers(fact2017)[1] == rate[2017]
assert round(sheet["C5"].value * 100, 1) == rate[2017] and round(sheet["D5"].value * 100, 1) == rate[2022]
print("Cross-check: 2002, 2008, 2012, 2017 and 2022 rates agree between separate NEA publications")
table1 = quote(page_text("full2022", 8), r"Jazz(?: [\d.]+%){5}")
other = numbers(table1)
assert [other[i] for i in (0, 1, 3, 4)] == [rate[y] for y in (2002, 2008, 2017, 2022)]
print(f"Disagreement: 2012 is {rate[2012]}% in three NEA reports but {other[2]}% in the 2025 full report; "
      f"{rate[2012]}% is charted")

ATTEND = "adults who attended a jazz performance in the past 12 months"
notes = {1985: "NEA leaves 1985 out of its later trend tables",
         2012: f"The 2025 NEA full report (Table on p. 4) prints {other[2]}% for 2012 without explaining the change",
         2022: "Question now says not to include online or virtual performances; 12 months covered run "
               "July 2021 to July 2022"}
where = {1985: ("rr27", "Table I.3, p. 5", 30, "Jazz (B) 9.6 9.5 10.6 (columns 1982, 1985, 1992)", NCS),
         2012: ("high2012", "p. 12", 13, bullet57, CPS),
         2017: ("trends2017", "table on p. 8", 10, table2017, CPS),
         2022: ("high2022", "Figure 3, p. 6", 9, fig3, CPS22)}
for year in (1982, 1992, 2002, 2008):
    where[year] = ("sppa2008", "Figure 3-7, p. 18", 26, fig37, NCS if year < 2000 else CPS)
assert numbers(where[1985][3])[:3] == [rate[1982], rate[1985], rate[1992]]
for year in sorted(rate):
    key, spot, pdf_page, wording, group = where[year]
    add("attendance_rate", year, rate[year], f"percent of {ATTEND}".replace("of adults", "of U.S. adults"),
        key, spot, pdf_page, wording, group, notes.get(year, ""))

text1997 = quote(page_text("sppa2008", 19), r"The 1997 SPPA was a stand-alone telephone survey.*?to other SPPAs\.")
add("attendance_rate", 1997, None, "percent of U.S. adults", "sppa2008", "Chapter 2, note 2, p. 11", 19, text1997,
    "not comparable", "Left blank: NEA says this wave cannot be compared with the others")

where[2017] = ("facts2017", "Music section, p. 2", 2, fact2017, CPS)
for year in sorted(count):
    key, spot, pdf_page, wording, group = where[year]
    add("attendance_count", year, count[year], f"million {ATTEND}", key, spot, pdf_page, wording, group,
        "NEA warns that counts across years use different Census population controls")
for year, why in ((1985, "No jazz head count found in the NEA reports opened"),
                  (2022, "No jazz head count found in the NEA reports opened")):
    add("attendance_count", year, None, f"million {ATTEND}", None, "", "", "", "", why)

both = quote(page_text("rr27", 32), r"The adult population increased from \d+ million in 1982 to [\d.]+ million in 1992")
population = dict(zip((1982, 1992), (numbers(both)[0], numbers(both)[2])))
spots = {1982: ("rr27", "Table I.4 note, p. 7", 32, both), 1992: ("rr27", "Table I.4 note, p. 7", 32, both)}
for year, key, page, pattern, spot in (
        (2002, "sppa2002", 19, r"Total [\d.]+ 100\.0", "Table 8, p. 14, U.S. population column"),
        (2008, "sppa2008", 22, r"All adults [\d.]+", "Figure 3-2, p. 14"),
        (2012, "decade2012", 19, r"(?i)all adults [\d.]+ 100\.0%", "table on p. 4")):
    wording = quote(page_text(key, page), pattern)
    population[year] = numbers(wording)[0]
    spots[year] = (key, spot, page, wording)
population[2022] = sheet["B5"].value
spots[2022] = ("tables2022", "sheet Performing-arts, cell B5", "",
               f"{sheet['B4'].value}: {sheet['A5'].value} {sheet['B5'].value}")
for year in sorted(population):
    key, spot, pdf_page, wording = spots[year]
    add("adult_population", year, population[year], "million U.S. adults", key, spot, pdf_page, wording, "")

print("\nPercent x adult population against the published head count (millions)")
for year in sorted(count):
    if year in population:
        size, basis = population[year], "population printed by NEA"
        slack = 0.0005 * size + rate[year] / 100 * (0.5 if size == int(size) and year == 1982 else 0.05) + 0.05
    else:
        pairs = re.findall(r"In 2017, ([\d.]+)% of U\.S\. adults \(([\d.]+) million people\) (?:attended|visited)(?! a jazz)", facts)
        size = statistics.median(float(n) / float(p) * 100 for p, n in pairs)
        basis, slack = f"population implied by the {len(pairs)} other attendance items in the same fact sheet", 0.02 * count[year]
    product = rate[year] / 100 * size
    assert abs(product - count[year]) <= slack, (year, product, count[year])
    print(f"  {year}: {rate[year]}% x {size:.1f} = {product:.2f}, published {count[year]}, allowed gap {slack:.2f} ({basis})")

old = quote(page_text("doc2017", 163), r"With the exception of elementary or high school performances, did \(you/name\) "
            r"go to a live jazz performance during the last 12 months\?")
new = quote(page_text("doc2022", 149), r"With the exception of elementary, middle, or high school performances, did "
            r"\(you/name\) go to a live jazz performance during the last 12 months\? "
            r"Do not include online or virtual performances\.")
assert old != new
print("\n2017 question:", old, "\n2022 question:", new)

page = page_text("statab", 1)
years = [int(y) for y in quote(page, r"Item(?: (?:19|20)\d\d)+").split()[1:]]
jazz = quote(page, r"Jazz[ .]*(?:\d+\.\d ?)+")
spend = dict(zip(years, [float(n) for n in re.findall(r"\d+\.\d", jazz)], strict=True))
for year, value in spend.items():
    add("spending_share", year, value, "percent of consumer spending on sound recordings", "statab",
        "Table 1103", 1, re.sub(r"(?: \.)+", "", jazz), "RIAA telephone survey, genre named by buyer",
        "Spending, not listening")

REPORTS = [(2014, "n2014", 2, 4, 0, None, RATIO_OLD), (2016, "n2016", 10, 5, 0, 4, RATIO_OLD),
           (2017, "n2017", 31, 8, 0, 6, RATIO_OLD), (2019, "n2019", 35, 7, 0, 5, RATIO_NEW),
           (2021, "m2021", 50, 8, 0, 6, RATIO_NEW), (2022, "l2022", 49, 8, 0, 2, RATIO_NEW),
           (2024, "l2024", 86, 8, 0, 2, RATIO_NEW), (2025, "l2025", 77, 8, 0, 2, RATIO_NEW)]
TOTAL = "percent of total U.S. music consumption (albums plus track and streaming equivalents)"
AUDIO = "percent of U.S. on-demand audio streams"
listen = {}
for year, key, pdf_page, width, total, audio, group in REPORTS:
    found = [m.group() for m in re.finditer(r"(?i)\bJazz(?: [\d.]+%)+", page_text(key, pdf_page))]
    wording = next(w for w in found if len(numbers(w)) == width)
    listen[year] = numbers(wording)[total]
    note = "Report rounds to whole percents" if year == 2016 else ""
    add("consumption_share", year, listen[year], TOTAL, key, f"genre table, p. {pdf_page}", pdf_page, wording, group, note)
    if audio is not None:
        add("audio_stream_share", year, numbers(wording)[audio], AUDIO, key, f"genre table, p. {pdf_page}", pdf_page,
            wording, "", note)
line2015 = quote(html_text("n2015"), r"found that jazz accounted for just [\d.]+% of total music consumption \([^)]*\)")
listen[2015] = numbers(line2015)[0]
add("consumption_share", 2015, listen[2015], TOTAL, "n2015", "article text", "", line2015, RATIO_OLD)
article = html_text("mbw2023")
line2023 = quote(article, r"The Jazz genre, meanwhile, had a [\d.]+% share")
listen[2023] = numbers(line2023)[0]
add("consumption_share", 2023, listen[2023], TOTAL, "mbw2023", "article text", "", line2023, RATIO_NEW,
    "Rounded to a whole percent; original report not opened")
audio2023 = quote(article, r"bigger audio streaming market share than both the entire Jazz \( ?[\d.]+% ?\)")
add("audio_stream_share", 2023, numbers(audio2023)[0], AUDIO, "mbw2023", "article text", "", audio2023, "",
    "Original report not opened")
for year in (2018, 2020):
    add("consumption_share", year, None, TOTAL, None, "", "", "", "", "Year-end report not found in a form that could be opened")

data = pd.DataFrame(rows)
data["value"] = pd.to_numeric(data["value"])
data = data.sort_values(["series", "survey_year"], kind="stable")
data.to_csv(CSV, index=False, encoding="utf-8")
saved = pd.read_csv(CSV)
assert saved.loc[saved.value.notna(), ["publisher", "report_title", "table_or_page", "url", "access_date",
                                      "exact_wording"]].notna().all().all()
print(f"\nwrote {CSV} ({len(saved)} rows, {saved.value.notna().sum()} with a value)")


def series(name):
    part = saved[(saved.series == name) & saved.value.notna()]
    return part.set_index("survey_year")


attend, heads = series("attendance_rate"), series("attendance_count").value
plt.rcParams.update({"axes.grid.axis": "y"})
fig, ax = plt.subplots(figsize=(9, 5.2))
drawn = {}
for group, part in attend.groupby("comparable_group"):
    line, = ax.plot(part.index, part.value, color=BLUE, lw=2, marker="o", ms=8)
    drawn.update(zip(map(int, line.get_xdata()), map(float, line.get_ydata())))
for year, value in attend.value.items():
    label = f"{value:.1f}%" + (f"\n{heads[year]:.1f}M" if year in heads else "")
    below = year == 2008
    ax.annotate(label, (year, value), xytext=(0, -10 if below else 10), textcoords="offset points", ha="center",
                va="top" if below else "bottom",
                fontsize=10, color=INK, linespacing=1.25)
for x, text in ((1997, "New survey vehicle\n(1997 phone survey left out)"), (2019.5, "Question\nreworded")):
    ax.axvline(x, color=GRAY, lw=1.2, ls=(0, (4, 3)))
    ax.text(x, 0.35, text, ha="center", va="bottom", fontsize=8.5, color=MUTED,
            bbox=dict(facecolor="#fcfcfb", edgecolor="none", pad=2))
ax.set(ylim=(0, 13.5), xlim=(1979.5, 2024.5), xticks=list(attend.index), ylabel="Percent of U.S. adults")
ax.tick_params(axis="y", colors=MUTED, length=0)
ax.set_title("1 in 9 U.S. adults went to live jazz in 2002, and 1 in 16 in 2022", loc="left",
             fontsize=13, color=INK, pad=14)
save(fig, "16_jazz_attendance.png",
     "Adults who went to at least one live jazz performance in the past 12 months; M = million adults where NEA printed a count.\n"
     "Lines join only waves run on the same survey with no wording change found. Source: National Endowment for the Arts, Survey of Public Participation "
     "in the Arts (1982-2022).")

spent, heard = series("spending_share"), series("consumption_share")
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8), sharey=True)
shares = {}
for ax, part, title in ((axes[0], spent, "Share of money spent on recordings\n(RIAA buyer survey)"),
                        (axes[1], heard, "Share of all music consumption\n(sales plus streams, Nielsen/Luminate)")):
    exact = ~part.note.fillna("").str.contains("whole percent")
    for keep, fill in ((exact, BLUE), (~exact, "#fcfcfb")):
        line, = ax.plot(part.index[keep], part.value[keep], ls="", marker="o", ms=9, mfc=fill, mec=BLUE, mew=1.8)
        shares.update(zip(map(int, line.get_xdata()), map(float, line.get_ydata())))
    for year, value in part.value.items():
        label = f"{value:.1f}" if exact[year] else f"{value:.0f}"
        ax.annotate(label, (year, value), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9.5, color=INK)
    ax.set_title(title, loc="left", fontsize=11, color=INK)
    ax.tick_params(axis="y", colors=MUTED, length=0)
axes[0].set(ylim=(0, 5.6), ylabel="Jazz, percent of total", xlim=(1988.5, 2008.5), xticks=[1990, 1995, 2000, 2005])
axes[1].set(xlim=(2013.3, 2025.7), xticks=range(2014, 2026, 2))
axes[1].axvline(2018, color=GRAY, lw=1.2, ls=(0, (4, 3)))
axes[1].text(2018, 2.4, "Streams converted to\nalbums differently", ha="center", fontsize=8.5, color=MUTED,
             bbox=dict(facecolor="#fcfcfb", edgecolor="none", pad=2))
fig.suptitle("Jazz is about 1% of recorded music in the U.S.", x=0.01, ha="left", fontsize=13, color=INK)
save(fig, "17_jazz_share.png",
     "The two panels measure different things and should not be joined. Hollow dots were published as whole percents; years "
     "without a dot were not found.\nSources: RIAA Consumer Profile via Census Bureau, Statistical Abstract 2009, Table 1103; "
     "Nielsen, MRC Data and Luminate year-end reports; 2023 via Music Business Worldwide.")

fresh = {}
row37 = next(r for r in layout_rows("sppa2008", 26) if len(r) == 8)
fresh.update(zip((1982, 1992, 2002, 2008), row37[:4]))
fresh[1985] = layout_rows("rr27", 30)[0][-2]
fresh[2012] = next(r for r in layout_rows("decade2012", 22) if len(r) == 3)[2]
fresh[2017] = next(r for r in layout_rows("trends2017", 10) if len(r) >= 4)[3]
fresh[2022] = next(r for r in layout_rows("high2022", 9) if len(r) >= 2)[1]
assert drawn == fresh, (drawn, fresh)
print("\nCharted attendance rates re-read from the source PDFs with a second PDF reader")
for year in sorted(drawn):
    print(f"  {year}: charted {drawn[year]}, source {fresh[year]}")

check = dict(zip(years, next(r for r in layout_rows("statab", 1) if len(r) == len(years))))
for year, key, pdf_page, width, total, _, _ in REPORTS:
    cells = [r for r in layout_rows(key, pdf_page) if r and (len(r) >= width or key == "l2022")]
    check[year] = cells[-1][total]
check[2015], check[2023] = listen[2015], listen[2023]
assert shares == check, (shares, check)
print(f"Charted shares re-read the same way: {len(check) - 2} points match (2015 and 2023 come from web pages)")


def points(name):
    part = saved[(saved.series == name)]
    return [{"year": int(r.survey_year), "value": None if pd.isna(r.value) else r.value,
             "group": None if pd.isna(r.comparable_group) else str(r.comparable_group)[:1]}
            for r in part.itertuples()]


def cited(name):
    part = saved[(saved.series == name) & saved.value.notna()]
    return [{"years": [int(y) for y in chunk.survey_year], "publisher": k[0], "title": k[1], "where": k[2], "url": k[3],
             "type": k[4]} for k, chunk in part.groupby(["publisher", "report_title", "table_or_page", "url", "source_type"])]


head = {int(y): float(v) for y, v in heads.items()}
web = {
    "accessed": ACCESSED,
    "attendance": {
        "unit": "percent of U.S. adults who went to a live jazz performance in the past 12 months",
        "points": [{**p, "adults_millions": head.get(p["year"])} for p in points("attendance_rate")],
        "breaks": [{"between": [1992, 2002], "why": "Moved from the National Crime Survey to the Current Population Survey"},
                   {"between": [2017, 2022], "why": "Question reworded to exclude online or virtual performances"}],
        "sources": cited("attendance_rate"), "count_sources": cited("attendance_count")},
    "consumption_share": {
        "unit": TOTAL,
        "points": [{"year": p["year"], "value": p["value"]} for p in points("consumption_share")],
        "whole_percent_only": [2016, 2023],
        "breaks": [{"between": [2017, 2019], "why": f"{RATIO_OLD}; later {RATIO_NEW}"}],
        "sources": cited("consumption_share")},
    "spending_share": {
        "unit": "percent of consumer spending on sound recordings",
        "points": [{"year": p["year"], "value": p["value"]} for p in points("spending_share")],
        "sources": cited("spending_share")},
}
WEB.write_text(json.dumps(web, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
assert WEB.stat().st_size < 10_000
print(f"wrote {WEB} ({WEB.stat().st_size:,} bytes)")
