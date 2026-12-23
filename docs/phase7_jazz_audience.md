# Phase 7: how big is the audience for jazz?

Run it: `python notebooks/phase7_jazz_audience.py`. It downloads the source reports into `data/raw_phase7_audience/` on the first run (214MB, not for git), reads every number out of those files, writes `data/phase7_jazz_audience.csv`, draws two charts, and stops with an error if a charted value doesn't match its source.

The earlier phases look at what musicians get paid. This one looks at the other side: how many people go to hear jazz, and how much of recorded music it makes up.

## Findings

**1. In 2022, 6.3% of U.S. adults went to a live jazz performance, about 1 in 16.** In 2002 it was 10.8%, or 1 in 9. The National Endowment for the Arts (NEA) has asked this in its Survey of Public Participation in the Arts since 1982. The rate was 7.8% in 2008, 8.1% in 2012 and 8.6% in 2017, and the NEA says the changes from 2008 to 2012 and from 2012 to 2017 were too small to be statistically significant. It marks the drop from 2017 to 2022 as significant.

![Jazz attendance](../figures/16_jazz_attendance.png)

**2. In people, that was 21.1 million adults in 2017, against 22.2 million in 2002.** The adult population grew over those years, so a smaller share still came to a similar number of people. We found no NEA head count for 2022, so it is blank here.

**3. Jazz is about 1% of recorded music consumption in the U.S.** Nielsen put it at 1.4% in 2014. Luminate, the later publisher of these reports, put it at 0.9% in 2024 and 1.0% in 2025. That measure adds up album sales, song sales and streams. Counting only on-demand audio streams, jazz was 0.8% in 2025.

![Jazz share](../figures/17_jazz_share.png)

**4. An older survey of music buyers had jazz at 4.8% of spending in 1990 and 2.6% in 2007.** This is a phone survey by the Recording Industry Association of America (RIAA), and it measures dollars spent. The Nielsen and Luminate numbers measure consumption, so the two can't be joined into one trend.

**What this means for pay.** The attendance numbers show a smaller share of adults going to hear jazz live than 20 years earlier, and the streaming numbers show a small slice of a large market. Neither one measures ticket prices, gig counts or musician income, so this is background for the pay findings. It doesn't explain them.

## Which survey years can be compared

| Years | Survey | Compare with each other? |
|---|---|---|
| 1982, 1985, 1992 | Attached to the National Crime Survey | Yes. The NEA prints all three side by side, but leaves 1985 out of its later trend tables |
| 1997 | Separate phone survey by a private firm | No. The NEA says its results "are not directly comparable to other SPPAs", so it is left blank |
| 2002, 2008, 2012, 2017 | Attached to the Current Population Survey | Yes. Same jazz question in all four. The month changed (August, May, then July) |
| 2022 | Attached to the Current Population Survey | With care. The question was reworded, and the 12 months ran from July 2021 to July 2022 |

- **1992 to 2002:** the NEA says comparisons "should be made cautiously because of the change of sponsoring survey" and the season. The chart breaks the line here.
- **2017 to 2022:** the 2017 question was "did (you/name) go to a live jazz performance during the last 12 months?" In 2022 the Census Bureau added "Do not include online or virtual performances" and widened the school exclusion to middle schools. The NEA still compares the two years directly. The chart breaks the line anyway.
- **Head counts:** the NEA warns that counts in millions used different Census population controls from year to year, and that percentages are "the most accurate comparison".
- **Recorded music:** reports up to 2017 count 1,500 streams as one album. Reports from 2019 count 1,250 paid or 3,750 ad-supported streams as one album.

## Limits

- **The NEA gives two numbers for 2012.** Three reports (2013, 2015 and 2018) say 8.1%. The 2025 full report says 8.5% and doesn't explain why. We use 8.1%, the one that comes with a head count.
- **These are self-reports.** One adult who went ten times counts once.
- **Blank years:** 1985 and 2022 head counts, and the 2018 and 2020 recorded music shares, because we couldn't open a report that has them.
- **Secondary sources:** the 2023 share comes from Music Business Worldwide quoting Luminate. The 2015 share comes from a Nielsen article quoting its own report. The buyer survey comes from the Census Bureau quoting the RIAA.
- **Rounded values:** the 2016 and 2023 shares were published as whole percents (1%), so they could be anywhere from 0.5% to 1.5%.
- **Genre labels:** Nielsen and Luminate assign the genre. In the RIAA survey the buyer does.
- **2017 head count check:** the NEA fact sheet doesn't print the adult population, so 21.1 million was checked against the population implied by five other attendance counts on the same sheet. The other years were checked against a population the NEA prints.

## Every number and where it comes from

All sources were opened on 2026-12-22. "PDF p." is the page in the file. Full records are in `data/phase7_jazz_audience.csv`.

### Adults who went to live jazz (percent)

| Year | Value | Where | Exact wording or row | Source |
|---|---|---|---|---|
| 1982 | 9.6 | Figure 3-7, p. 18 (PDF p. 26) | "Jazz* 9.6 % 10.6 % 10.8 % 7.8 % 15.7 19.7 22.2 17.6" | [1] |
| 1985 | 9.5 | Table I.3, p. 5 (PDF p. 30) | "Jazz (B) 9.6 9.5 10.6", for 1982, 1985 and 1992 | [2] |
| 1992 | 10.6 | Figure 3-7, p. 18 (PDF p. 26) | "Jazz* 9.6 % 10.6 % 10.8 % 7.8 % 15.7 19.7 22.2 17.6" | [1] |
| 1997 | blank | Chapter 2, note 2, p. 11 (PDF p. 19) | "The 1997 SPPA was a stand-alone telephone survey conducted by a private research firm. Because it employed a different sampling plan (random-digit dial telephone survey), its results are not directly comparable to other SPPAs." | [1] |
| 2002 | 10.8 | Figure 3-7, p. 18 (PDF p. 26) | "Jazz* 9.6 % 10.6 % 10.8 % 7.8 % 15.7 19.7 22.2 17.6" | [1] |
| 2008 | 7.8 | Figure 3-7, p. 18 (PDF p. 26) | "Jazz* 9.6 % 10.6 % 10.8 % 7.8 % 15.7 19.7 22.2 17.6" | [1] |
| 2012 | 8.1 | p. 12 (PDF p. 13) | "Jazz (8.1 percent, or 19.0 million adults)" | [3] |
| 2017 | 8.6 | table on p. 8 (PDF p. 10) | "Jazz music 10.8% 7.8% 8.1% 8.6%" | [4] |
| 2022 | 6.3 | Figure 3, p. 6 (PDF p. 9) | "Jazz music 8.6% 6.3%" | [5] |

### Adults who went to live jazz (millions)

| Year | Value | Where | Exact wording or row | Source |
|---|---|---|---|---|
| 1982 | 15.7 | Figure 3-7, p. 18 (PDF p. 26) | "Jazz* 9.6 % 10.6 % 10.8 % 7.8 % 15.7 19.7 22.2 17.6" | [1] |
| 1985 | blank | | No jazz head count found in the NEA reports opened | |
| 1992 | 19.7 | Figure 3-7, p. 18 (PDF p. 26) | "Jazz* 9.6 % 10.6 % 10.8 % 7.8 % 15.7 19.7 22.2 17.6" | [1] |
| 2002 | 22.2 | Figure 3-7, p. 18 (PDF p. 26) | "Jazz* 9.6 % 10.6 % 10.8 % 7.8 % 15.7 19.7 22.2 17.6" | [1] |
| 2008 | 17.6 | Figure 3-7, p. 18 (PDF p. 26) | "Jazz* 9.6 % 10.6 % 10.8 % 7.8 % 15.7 19.7 22.2 17.6" | [1] |
| 2012 | 19.0 | p. 12 (PDF p. 13) | "Jazz (8.1 percent, or 19.0 million adults)" | [3] |
| 2017 | 21.1 | Music section, p. 2 (PDF p. 2) | "In 2017, 8.6% of U.S. adults (21.1 million people) attended a jazz concert" | [6] |
| 2022 | blank | | No jazz head count found in the NEA reports opened | |

### U.S. adult population used in the checks (millions)

| Year | Value | Where | Exact wording or row | Source |
|---|---|---|---|---|
| 1982 | 164.0 | Table I.4 note, p. 7 (PDF p. 32) | "The adult population increased from 164 million in 1982 to 185.8 million in 1992" | [2] |
| 1992 | 185.8 | Table I.4 note, p. 7 (PDF p. 32) | "The adult population increased from 164 million in 1982 to 185.8 million in 1992" | [2] |
| 2002 | 205.9 | Table 8, p. 14, U.S. population column (PDF p. 19) | "Total 205.9 100.0" | [7] |
| 2008 | 224.8 | Figure 3-2, p. 14 (PDF p. 22) | "All adults 224.8" | [1] |
| 2012 | 235.0 | table on p. 4 (PDF p. 19) | "all adults 235.0 100.0%" | [8] |
| 2022 | 255.4 | sheet Performing-arts, cell B5 | "2022 U.S. adult population (millions): All adults 255.4" | [9] |

### Jazz share of music consumption (percent)

| Year | Value | Where | Exact wording or row | Source |
|---|---|---|---|---|
| 2014 | 1.4 | genre table, p. 2 (PDF p. 2) | "JAZZ 1.4% 2.0% 0.6% 0.3%" | [10] |
| 2015 | 1.3 | article text | "found that jazz accounted for just 1.3% of total music consumption (physical album sales, digital track and streaming equivalent albums)" | [11] |
| 2016 | 1 | genre table, p. 10 (PDF p. 10) | "JAZZ 1% 2% 2% 1% 1%" | [12] |
| 2017 | 1.0 | genre table, p. 31 (PDF p. 31) | "Jazz 1.0% 2.1% 2.3% 1.7% 0.7% 0.6% 0.7% 0.3%" | [13] |
| 2018 | blank | | Year-end report not found in a form that could be opened | |
| 2019 | 1.1 | genre table, p. 35 (PDF p. 35) | "Jazz 1.1% 2.7% 2.0% 0.9% 0.7% 0.9% 0.3%" | [14] |
| 2020 | blank | | Year-end report not found in a form that could be opened | |
| 2021 | 1.1 | genre table, p. 50 (PDF p. 50) | "JAZZ 1.1% 3.0% 3.2% 2.5% 1.0% 0.8% 0.8% 0.3%" | [15] |
| 2022 | 1.0 | genre table, p. 49 (PDF p. 49) | "Jazz 1.0% 0.7% 0.8% 0.3% 2.8% 2.9% 2.6% 1.2%" | [16] |
| 2023 | 1 | article text | "The Jazz genre, meanwhile, had a 1% share" | [17] |
| 2024 | 0.9 | genre table, p. 86 (PDF p. 86) | "Jazz 0.9% 0.7% 0.7% 0.3% 2.8% 2.9% 2.5% 1.1%" | [18] |
| 2025 | 1.0 | genre table, p. 77 (PDF p. 77) | "Jazz 1.0% 0.7% 0.8% 0.3% 3.0% 3.0% 3.0% 1.1%" | [19] |

### Jazz share of on-demand audio streams (percent)

| Year | Value | Where | Exact wording or row | Source |
|---|---|---|---|---|
| 2016 | 1 | genre table, p. 10 (PDF p. 10) | "JAZZ 1% 2% 2% 1% 1%" | [12] |
| 2017 | 0.7 | genre table, p. 31 (PDF p. 31) | "Jazz 1.0% 2.1% 2.3% 1.7% 0.7% 0.6% 0.7% 0.3%" | [13] |
| 2019 | 0.9 | genre table, p. 35 (PDF p. 35) | "Jazz 1.1% 2.7% 2.0% 0.9% 0.7% 0.9% 0.3%" | [14] |
| 2021 | 0.8 | genre table, p. 50 (PDF p. 50) | "JAZZ 1.1% 3.0% 3.2% 2.5% 1.0% 0.8% 0.8% 0.3%" | [15] |
| 2022 | 0.8 | genre table, p. 49 (PDF p. 49) | "Jazz 1.0% 0.7% 0.8% 0.3% 2.8% 2.9% 2.6% 1.2%" | [16] |
| 2023 | 0.8 | article text | "bigger audio streaming market share than both the entire Jazz ( 0.8% )" | [17] |
| 2024 | 0.7 | genre table, p. 86 (PDF p. 86) | "Jazz 0.9% 0.7% 0.7% 0.3% 2.8% 2.9% 2.5% 1.1%" | [18] |
| 2025 | 0.8 | genre table, p. 77 (PDF p. 77) | "Jazz 1.0% 0.7% 0.8% 0.3% 3.0% 3.0% 3.0% 1.1%" | [19] |

### Jazz share of spending on recordings (percent)

| Year | Value | Where | Exact wording or row | Source |
|---|---|---|---|---|
| 1990 | 4.8 | Table 1103 (PDF p. 1) | "Jazz 4.8 2.9 3.2 2.9 2.7 1.8 2.0 2.6" | [20] |
| 2000 | 2.9 | Table 1103 (PDF p. 1) | "Jazz 4.8 2.9 3.2 2.9 2.7 1.8 2.0 2.6" | [20] |
| 2002 | 3.2 | Table 1103 (PDF p. 1) | "Jazz 4.8 2.9 3.2 2.9 2.7 1.8 2.0 2.6" | [20] |
| 2003 | 2.9 | Table 1103 (PDF p. 1) | "Jazz 4.8 2.9 3.2 2.9 2.7 1.8 2.0 2.6" | [20] |
| 2004 | 2.7 | Table 1103 (PDF p. 1) | "Jazz 4.8 2.9 3.2 2.9 2.7 1.8 2.0 2.6" | [20] |
| 2005 | 1.8 | Table 1103 (PDF p. 1) | "Jazz 4.8 2.9 3.2 2.9 2.7 1.8 2.0 2.6" | [20] |
| 2006 | 2.0 | Table 1103 (PDF p. 1) | "Jazz 4.8 2.9 3.2 2.9 2.7 1.8 2.0 2.6" | [20] |
| 2007 | 2.6 | Table 1103 (PDF p. 1) | "Jazz 4.8 2.9 3.2 2.9 2.7 1.8 2.0 2.6" | [20] |

### Sources

1. National Endowment for the Arts. Kevin Williams and David Keen, BBC Research & Consulting. *2008 Survey of Public Participation in the Arts (Research Report #49)*. 2009. https://www.arts.gov/sites/default/files/2008-SPPA.pdf (accessed 2026-12-22; original report)
2. National Endowment for the Arts. John P. Robinson; Jack Faucett Associates. *Arts Participation in America: 1982-1992 (Research Division Report #27)*. 1993. https://www.arts.gov/sites/default/files/NEA-Research-Report-27.pdf (accessed 2026-12-22; original report)
3. National Endowment for the Arts. NEA Office of Research & Analysis. *How a Nation Engages with Art: Highlights from the 2012 Survey of Public Participation in the Arts (Research Report #57, revised October 2015)*. 2013. https://www.arts.gov/sites/default/files/highlights-from-2012-sppa-revised-oct-2015.pdf (accessed 2026-12-22; original report)
4. National Endowment for the Arts. NEA Office of Research & Analysis. *U.S. Trends in Arts Attendance and Literary Reading: 2002-2017*. 2018. https://www.arts.gov/sites/default/files/2017-sppapreviewREV-sept2018.pdf (accessed 2026-12-22; original report)
5. National Endowment for the Arts. NEA Office of Research & Analysis. *Arts Participation Patterns in 2022: Highlights from the Survey of Public Participation in the Arts*. 2023. https://www.arts.gov/sites/default/files/2022-SPPA-final.pdf (accessed 2026-12-22; original report)
6. National Endowment for the Arts. *Arts Attendance and National Endowment for the Arts Grantmaking in 2017 (fact sheet)*. 2018. https://www.arts.gov/sites/default/files/SPPA2018_fact_sheet.pdf (accessed 2026-12-22; original report)
7. National Endowment for the Arts. BBC Research & Consulting. *2002 Survey of Public Participation in the Arts (Research Division Report #45)*. 2004. https://www.arts.gov/sites/default/files/NEASurvey2004.pdf (accessed 2026-12-22; original report)
8. National Endowment for the Arts. Bohne Silber and Tim Triplett. *A Decade of Arts Engagement: Findings from the Survey of Public Participation in the Arts, 2002-2012 (Research Report #58)*. 2015. https://www.arts.gov/sites/default/files/2012-sppa-feb2015.pdf (accessed 2026-12-22; original report)
9. National Endowment for the Arts. *Percent of U.S. adults attending performing arts events, by demographic subgroup: 2017, 2022 (data tables for Arts Participation Patterns in 2022)*. 2023. https://www.arts.gov/sites/default/files/DemographicTables-2022-Core.xlsx (accessed 2026-12-22; original report)
10. Nielsen. *2014 Nielsen Music U.S. Report*. 2015. https://develop.nielsen.com/wp-content/uploads/sites/2/2019/04/201420Nielsen20Music20US20Report.pdf (accessed 2026-12-22; original report)
11. Nielsen. *Brands That Engage with Jazz Fans Won't Be Left Singing the Blues*. 2016. https://www.nielsen.com/insights/2016/brands-that-engage-with-jazz-fans-wont-be-left-singing-the-blues/ (accessed 2026-12-22; secondary: Nielsen article quoting its own 2015 U.S. Music Report)
12. Nielsen. *Nielsen Music Year-End Report U.S. 2016*. 2017. https://develop.nielsen.com/wp-content/uploads/sites/2/2019/04/2016-year-end-music-report-us.pdf (accessed 2026-12-22; original report)
13. Nielsen. *Nielsen Music 2017 Year-End Music Report U.S.*. 2017. https://www.nielsen.com/wp-content/uploads/sites/2/2019/04/2017-year-end-music-report-us.pdf (accessed 2026-12-22; original report)
14. Nielsen. *Nielsen Music Year-End Music Report U.S. 2019*. 2020. https://cnm.fr/wp-content/uploads/2021/08/NIELSEN_2019_YEARENDreportUS.pdf (accessed 2026-12-22; original report, copy hosted by the Centre national de la musique (France))
15. MRC Data (now Luminate). *Year-End Report U.S. 2021*. 2022. https://luminatedata.com/wp-content/uploads/2022/01/MRC_YEAREND_2021_US_FNL-1.pdf (accessed 2026-12-22; original report)
16. Luminate. *United States 2022 Luminate Year-End Music Report*. 2023. https://luminatedata.com/wp-content/uploads/2023/01/Luminate_US-YearEndReport_2022_FINAL.pdf (accessed 2026-12-22; original report)
17. Music Business Worldwide. Murray Stassen. *Taylor Swift's music is streamed more in the US than the entire Jazz and Classical genres*. 2024. https://www.musicbusinessworldwide.com/taylor-swifts-music-is-streamed-more-in-the-us-than-the-entire-jazz-and-classical-genres/ (accessed 2026-12-22; secondary: Music Business Worldwide quoting Luminate's 2023 report)
18. Luminate. *2024 Year-End Music Report*. 2025. https://luminatedata.com/wp-content/uploads/2025/01/Luminate_Year-End_Report_2024.pdf (accessed 2026-12-22; original report)
19. Luminate. *2025 Year-End Music Report*. 2026. https://luminatedata.com/wp-content/uploads/2026/01/2025-Year-End-Music-Report-1.2026.pdf (accessed 2026-12-22; original report)
20. U.S. Census Bureau. *Statistical Abstract of the United States: 2009, Table 1103, Profile of Consumer Expenditures for Sound Recordings*. 2008. https://www2.census.gov/library/publications/2008/compendia/statab/128ed/tables/09s1103.pdf (accessed 2026-12-22; secondary: Census Bureau quoting the RIAA Consumer Profile)
21. U.S. Census Bureau. *Current Population Survey, July 2017: technical documentation, Survey of Public Participation in the Arts Supplement*. 2017. https://www2.census.gov/programs-surveys/cps/techdocs/cpsjul17.pdf (accessed 2026-12-22; question wording, PDF p. 163)
22. U.S. Census Bureau. *Current Population Survey, July 2022: technical documentation, Public Participation in the Arts Supplement*. 2022. https://www2.census.gov/programs-surveys/cps/techdocs/cpsjul22.pdf (accessed 2026-12-22; question wording, PDF p. 149)
23. U.S. Census Bureau. *Current Population Survey, July 2012: technical documentation, Public Participation in the Arts Supplement*. 2012. https://www2.census.gov/programs-surveys/cps/techdocs/cpsjul12.pdf (accessed 2026-12-22; question wording, PDF p. 117)
24. National Endowment for the Arts. *By All Means, the Arts: A Full Report of the 2022 Survey of Public Participation in the Arts, by Mikael Pelz, Meng Tian, James Murdoch and Dennis Okyere, 2M Research*. 2025. https://www.arts.gov/sites/default/files/SPPA_Comprehensive_Report_FINAL.pdf (accessed 2026-12-22; the 8.5% figure for 2012, p. 4 (PDF p. 8): "Jazz 10.8% 7.8% 8.5% 8.6% 6.3%")

Other wording used above: the 1992 to 2002 caution is on p. 2 of the 2002 report (PDF p. 8). The 2002 and 2008 questions are on PDF p. 65 and PDF p. 97 of those reports. The 2008 to 2012 significance note is under the table on p. 12 of the 2012 highlights, the 2012 to 2017 note is under the table on p. 8 of the 2017 trends report, and the 2017 to 2022 flag is in cell F5 of the 2022 data tables. The head count warning is the note under Figure 3-7 of the 2008 report. The album ratios are on PDF p. 1 (2014), p. 5 (2016) and p. 4 (2017) of the Nielsen reports, p. 4 of the 2019 report, p. 5 of the 2021 report, p. 41 of the 2022 report, p. 14 of the 2024 report and p. 12 of the 2025 report.

Publication years for the Nielsen 2014 report and the 2021 to 2025 year-end reports come from the period they cover and the date in the file address, because the files don't print a release date.
