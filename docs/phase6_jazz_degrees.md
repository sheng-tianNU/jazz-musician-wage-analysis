# Phase 6: how many people finish a jazz degree?

Run it: `python notebooks/phase6_jazz_degrees.py` (downloads the NCES files on the first run, about 95 MB, then saves every number with its source to `data/phase6_jazz_degrees.csv`).

US colleges report every award they give to the Department of Education, sorted by subject code. Jazz has its own code, CIP 50.0910, titled "Jazz/Jazz Studies." We count associate's, bachelor's, master's and doctor's degrees with jazz as the first major, at Title IV colleges (the ones in federal student aid) in the 50 states and DC. That is the scope NCES uses in its own published table.

**US colleges award about 520 jazz degrees a year, with no clear trend over a decade.** The count was 501 in 2023-24: 335 bachelor's, 154 master's and 12 doctor's degrees. Over the 10 years from 2014-15 it ranged from 478 to 555, with an average of 519.

![Jazz degrees by year](../figures/14_jazz_degrees_by_year.png)

**Jazz graduates are a small group, but they compete in a crowded field.** Projections published for the US show about 19,400 openings a year for musicians and singers from 2024 to 2034. That covers every genre. Jazz degrees equal 2.6 for every 100 of those openings. But colleges also gave out 23,368 music degrees in 2023-24, not counting music teaching, or 120 for every 100 openings. Jazz was 2.1% of them.

![Degrees and openings](../figures/15_degrees_vs_openings.png)

A newer projection (2025 to 2035) lists 17,400 openings. The page we could open does not say whether that is a yearly figure. If it is, the ratios become 2.9 jazz degrees and 134 music degrees per 100 openings, so the conclusion holds.

The projection counts 169,800 musician jobs in 2024. The payroll survey used in Phase 1 counts 36,180 in May 2025, and it leaves out the self employed. So most of these openings are probably not the payroll jobs whose wages we show in Phase 1. That last step is our inference.

### What this can't tell you

- **It counts degrees, not people.** Someone who earns a bachelor's and later a master's in jazz is counted twice across the years.
- **It doesn't follow graduates.** Some already work as musicians, some teach, some go on to another degree and some leave music. These files can't say how many.
- **It is not a placement rate.** The openings are for all genres, and nothing in the projection ties them to music graduates. They include replacing people who leave, as well as new jobs.
- **It can miss jazz players.** A college may report a jazz student under another code, such as 50.0903 "Music Performance, General." Music teaching degrees (13.1312 "Music Teacher Education.") are outside the 23,368.
- **Small groups are left out of the 501.** In 2023-24 there were also 6 jazz degrees earned as a second major, 6 in US territories or at colleges outside Title IV, and 10 jazz certificates.
- **2023-24 is provisional.** NCES may revise it. The earlier years use the revised files.

### Checks

- For all 10 years, the total equals the sum of the award levels. Men plus women equals the total on every row.
- For all eight years NCES has published in this table (2014-15 to 2021-22), our bachelor's, master's and doctor's counts match it exactly, for jazz and for all music. The all music check uses NCES's first release files, as the table does. Associate's degrees are not in that table, so they are not checked against it.
- The newest edition of that table NCES lists stops at 2021-22 (checked December 22, 2026), so 2022-23 and 2023-24 rest on the internal checks.

### Sources

All opened December 22, 2026, unless noted.

| Number | Publisher | Title and period | File, table or field | Link |
|---|---|---|---|---|
| Jazz and music degrees, 2023-24 | US Department of Education, National Center for Education Statistics (NCES) | IPEDS Completions Data File, 2023-24, provisional | `C2024_a.csv`, columns CIPCODE, MAJORNUM, AWLEVEL, CTOTALT | https://nces.ed.gov/ipeds/datacenter/data/C2024_A.zip |
| Jazz and music degrees, 2014-15 to 2022-23 | NCES | IPEDS Completions Data Files, one per year, revised | The `_rv` file in each zip, same columns | [2015](https://nces.ed.gov/ipeds/datacenter/data/C2015_A.zip), [2016](https://nces.ed.gov/ipeds/datacenter/data/C2016_A.zip), [2017](https://nces.ed.gov/ipeds/datacenter/data/C2017_A.zip), [2018](https://nces.ed.gov/ipeds/datacenter/data/C2018_A.zip), [2019](https://nces.ed.gov/ipeds/datacenter/data/C2019_A.zip), [2020](https://nces.ed.gov/ipeds/datacenter/data/C2020_A.zip), [2021](https://nces.ed.gov/ipeds/datacenter/data/C2021_A.zip), [2022](https://nces.ed.gov/ipeds/datacenter/data/C2022_A.zip), [2023](https://nces.ed.gov/ipeds/datacenter/data/C2023_A.zip) |
| State and Title IV status of each college | NCES | IPEDS Directory file, 2024-25 (HD2024), and the same file for earlier years (HD2015 to HD2023) | STABBR and PSET4FLG | [2015](https://nces.ed.gov/ipeds/datacenter/data/HD2015.zip), [2016](https://nces.ed.gov/ipeds/datacenter/data/HD2016.zip), [2017](https://nces.ed.gov/ipeds/datacenter/data/HD2017.zip), [2018](https://nces.ed.gov/ipeds/datacenter/data/HD2018.zip), [2019](https://nces.ed.gov/ipeds/datacenter/data/HD2019.zip), [2020](https://nces.ed.gov/ipeds/datacenter/data/HD2020.zip), [2021](https://nces.ed.gov/ipeds/datacenter/data/HD2021.zip), [2022](https://nces.ed.gov/ipeds/datacenter/data/HD2022.zip), [2023](https://nces.ed.gov/ipeds/datacenter/data/HD2023.zip), [2024](https://nces.ed.gov/ipeds/datacenter/data/HD2024.zip) |
| Code titles 50.0910, 50.0903, 13.1312 | NCES | Classification of Instructional Programs, CIP 2020 | `CIPCode2020.csv`, column CIPTitle | https://nces.ed.gov/ipeds/cipcode/Files/CIPCode2020.csv |
| Published jazz counts used as the check | NCES | Digest of Education Statistics, 2016 to 2023 editions, for 2014-15 to 2021-22 in order | Table 318.30, row "Jazz/jazz studies" | [2016](https://nces.ed.gov/programs/digest/d16/tables/dt16_318.30.asp), [2017](https://nces.ed.gov/programs/digest/d17/tables/dt17_318.30.asp), [2018](https://nces.ed.gov/programs/digest/d18/tables/dt18_318.30.asp), [2019](https://nces.ed.gov/programs/digest/d19/tables/dt19_318.30.asp), [2020](https://nces.ed.gov/programs/digest/d20/tables/dt20_318.30.asp), [2021](https://nces.ed.gov/programs/digest/d21/tables/dt21_318.30.asp), [2022](https://nces.ed.gov/programs/digest/d22/tables/dt22_318.30.asp), [2023](https://nces.ed.gov/programs/digest/d23/tables/dt23_318.30.asp) |
| 19,400 openings a year; 169,800 jobs in 2024 | Projections Management Partnership, Projections Central. **Secondary:** its US row links to BLS Employment Projections | Long-Term Projections, 2024 to 2034 | OccCode 27-2042, United States, AvgAnnualOpenings and Base | https://public.projectionscentral.org/Projections/LongTerm?page=5 |
| 17,400 openings; openings come from "growth and replacement" | O*NET OnLine. **Secondary:** quotes BLS 2025-2035 employment projections | Summary Report 27-2042.00, Musicians and Singers | "Wages & Employment Trends" | https://www.onetonline.org/link/summary/27-2042.00 |
| 36,180 payroll musicians | US Bureau of Labor Statistics | Occupational Employment and Wage Statistics, May 2025, all data. Downloaded October 3 to 4, 2026; checked in the saved copy December 22, 2026 | `all_data_M_2025.xlsx`, sheet "All May 2025 data", row 476, TOT_EMP. The "Field Descriptions" sheet says it "excludes self-employed" | https://www.bls.gov/oes/special-requests/oesm25all.zip |

BLS blocks scripts, so the projections come from two other publishers that repeat them. The figures have not been checked against the BLS table itself.
