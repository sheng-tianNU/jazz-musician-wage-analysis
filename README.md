# Jazz Musician Economics

[![CI](https://github.com/sheng-tianNU/jazz-musician-wage-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/sheng-tianNU/jazz-musician-wage-analysis/actions/workflows/ci.yml)

A data science project analyzing musician income and streaming/gig economics. The wage data covers all musicians and singers in every genre, because the government wage data doesn't record music genre. Jazz is the lens, not the data: jazz hub cities and union pay scales serve as proxies, and the limits of that approach are called out throughout.

The biggest limitation shapes the whole project: very few jazz musicians have a steady paycheck. The exceptions are chairs in ensembles like the Jazz at Lincoln Center Orchestra and Broadway pit orchestras. Everyone else lives gig to gig, paid in cash or as an independent contractor, and the government's main wage survey (OEWS) can't see that work. Phase 5 brings in Census data that can. So each phase asks what the visible data says, and what it leaves out.

## Key findings

- **Musicians earn the top median of any performing job ($47.80/hr), but the 90th percentile earns 6.5 times the 10th.** That is an hourly rate for payroll work, not a yearly income.
- **Streaming rarely replaces a paycheck.** Matching a median full time wage takes about 25 million Spotify streams a year as a DIY artist, or 124 million on a 20% label royalty. Only about 13,800 artists worldwide clear $100k on Spotify.
- **Where BLS reports a wage, 15 to 23 paid hours a week covers a basic budget.** Steady hours are what gigging players lack.
- **Union scale pays well per hour, but covering a basic New York budget takes about 2 union gigs every week.**
- **About half of working musicians are self-employed (51%), and payroll wage data leaves them out.** Among those working full time all year, the self-employed median is about $40,600 a year, against about $66,000 for employees.
- **US colleges award about 520 jazz degrees a year.** Music degrees outnumber the yearly openings for musicians and singers, even without counting music teaching degrees.
- **The share of US adults who went to live jazz was 10.8% in 2002 and 6.3% in 2022.** The 2022 question was reworded.

![Wage spread](figures/01_creative_wage_spread.png)

**Built with:** Python, pandas, matplotlib, pdfplumber (PDF parsing), lxml (HTML tables). Data from BLS, BEA, MIT, Spotify, AFM Local 802, the Census Bureau, NCES, the National Endowment for the Arts, Nielsen/Luminate and Projections Central.

## Project layout

```
notebooks/   phase1_wages.py ... phase7_jazz_audience.py, plus style.py (shared chart style)
data/        small cached extracts, so phases 1 to 4 run from a fresh clone
figures/     the 17 charts used below
```

## Setup

1. `pip install -r requirements.txt`
2. Get the BLS wage data. BLS blocks automated downloads of its bulk files, so download it in your browser: https://www.bls.gov/oes/special-requests/oesm25all.zip
3. Unzip it so the file sits at `data/oesm25all/all_data_M_2025.xlsx`.
4. Run the phases in order: `python notebooks/phase1_wages.py`, then phases 2, 3 and 4. Phase 1 saves a small extract (`data/creative_occ_2025.csv`: SOC 27-2042 "Musicians and Singers" plus comparison jobs) that the later phases read. Phases 3 and 4 download their other data on the first run.

The BLS file has national, state, and metro-area wage percentiles (10th/25th/median/75th/90th) for all occupations.

## Phase 1 findings (BLS OEWS, May 2025)

Run it: `python notebooks/phase1_wages.py`. Charts are saved to `figures/`.

Two caveats shape everything below. OEWS only counts people on a payroll, so self-employed gig players (most working jazz musicians) are missing. BLS also publishes only hourly wages for musicians, because they typically work fewer than 2,080 hours a year and are paid by the hour, so every number here is hourly.

**1. Musicians earn the highest median of any performing job, with a huge range.** The median musician earns $47.80/hr, ahead of producers ($43.44), actors ($29.05) and dancers ($24.80). Across all arts and media jobs, only art directors ($55.22) and animators ($49.06) earn more. But the 90th percentile ($132.56) is 6.5 times the 10th ($20.35), compared with 4.1 times across all US jobs.

![Wage spread](figures/01_creative_wage_spread.png)

**2. Churches outpay schools.** Religious organizations employ 7,640 musicians at a $53.16 median, almost double K-12 schools ($27.27). Event promoters pay the most ($102.50) but employ only about 1,060.

![Industry medians](figures/02_industry_median.png)

**3. New York leads the jazz cities, and New Orleans is invisible.** New York has the most payroll musicians of any US metro (4,410, median $66.29). New Orleans has only 110, and BLS suppresses its wage entirely. That likely says more about cash gigs and self employment than about the size of the scene.

![Jazz cities](figures/03_jazz_cities.png)

**4. Location matters a lot.** Nevada's median ($65.46; 240 of its 260 payroll musicians work in the Las Vegas metro) is 3.4 times South Carolina's ($19.27). Only 28 states have a median at all: BLS doesn't list 10 of the 50 states plus DC, and suppresses 13 more, including New York and Tennessee.

![States](figures/04_states.png)

**Why do some states pay more?** Four things show up in the data.

- **Show business pays well but hires few.** 240 of Nevada's 260 payroll musicians work in the Las Vegas metro, where the musicians' union (AFM Local 369) has played for headliners and production shows on the Strip for decades and negotiates their pay. But casinos rarely put musicians on their own payroll. Nationwide, hotels (including casino hotels) employ just 50 payroll musicians, and the whole amusement and gambling industry 280. Show work comes through producers and promoters instead, and event promoters pay the highest median of any industry ($102.50, finding 2). Nevada also has fewer musicians per worker than the US average (a location quotient of 0.72, where 1.0 is average). So Nevada's top median comes from a small number of well paid show jobs. You won't find a big musician workforce there.
- **Tourism can mean more jobs instead.** Hawaii has the highest concentration of payroll musicians of any state, 5.1 times the national share (Honolulu: 5.4). Its median ($52.59) is high but isn't the top. A tourism economy is the likely reason, though BLS data can't show which employers these are.
- **Some of the gap is cost of living.** Expensive states pay more in dollars but less once you count local prices: Hawaii drops 5 places, Massachusetts 4 and California 3 (finding 8).
- **The ends of the ranking are the shakiest numbers.** BLS publishes an error estimate for each state's average wage. The two least reliable belong to the top and bottom states: Nevada (18%) and South Carolina (24%). With only about 260 and 330 payroll musicians in those states, treat the 3.4x gap as rough.

## Phase 2 findings: could streaming replace a paycheck?

Run it: `python notebooks/phase2_streaming.py` (uses the Phase 1 data cache). The model asks how many Spotify streams a year it takes to earn what the median payroll musician would earn working full time: $47.80/hr x 2,080 hrs = **$99,424**.

Inputs: Spotify doesn't pay a fixed rate per stream. It pays roughly two thirds of its music revenue to rights holders, split by each track's share of all streams. Third-party estimates put the average at about $0.003 to $0.005 per stream to the recording's rights holders (label or distributor). How much of that reaches the artist depends on the deal, and the 100%, 50% and 20% shares below are our assumptions. The 20% is in line with the UK competition regulator (CMA). It found the average royalty rate in new major label contracts rose from 19.7% in 2012 to 23.3% in 2021. Across all UK artists signed to majors, artist earnings came to 25.0% to 26.3% of the labels' UK streaming income (2017 to 2021), counted before advances are paid back. An artist who hasn't recouped an advance gets nothing until they do. 100% assumes a flat-fee distributor that takes no cut. We found no official source for a typical indie split, so 50/50 is a round illustration. Songwriting royalties are left out. Since April 2024, a track needs at least 1,000 streams in the previous 12 months to earn any royalties.

**5. A label deal multiplies the streams you need by 5.** A DIY artist needs about 25 million streams a year (roughly 68k a day). On a 20% major label royalty it is about 124 million.

![Streams needed](figures/05_streams_needed.png)

**6. Only about 13,800 artists in the world clear that bar.** Spotify says more than 13,800 artists generated $100k+ in 2025. That money goes to the label or distributor first, so most of those artists take home less. The 100,000th ranked artist generated more than $7,300, which equals 153 hours (under 4 weeks) of median musician pay.

![Spotify ladder](figures/06_spotify_ladder.png)

**What this means for jazz.** Jazz did not make the top 10 US genres by audio streams in Luminate's 2025 Year-End Music Report (as reported by @chartdata), whose last two spots went to Children's (#9) and Holiday (#10). A jazz player would need to be in the top tier of a small genre to match a median payroll wage from streaming alone. That is why gigs, teaching and church work (Phase 1) carry jazz careers.

## Phase 3 findings: does the pay cover the cost of living?

Run it: `python notebooks/phase3_cost_of_living.py` (downloads BEA and MIT data on first run, then caches it in `data/`).

Living costs come from the MIT Living Wage Calculator (2026 update): a basic yearly budget for one adult with no children, including taxes. BEA Regional Price Parities (2024) measure how expensive each state is compared to the US average.

**7. Where BLS reports a wage, 15 to 23 hours a week covers basic costs.** A basic New York budget adds up to $65,510 a year before tax, with housing the biggest piece. At New York's median musician wage ($66.29/hr) that takes about 19 hours of paid work a week. Las Vegas needs the fewest hours (15); Los Angeles the most (23). Nashville and New Orleans can't be checked because BLS suppresses their wages. Remember this is the median *payroll* musician. Steady paid hours are exactly what most gigging players lack.

![City costs vs pay](figures/07_city_costs_vs_pay.png)

**8. After local prices, Iowa climbs 6 places and Hawaii drops 5.** Dividing each state's median wage by its price level changes the ranking. Cheaper states like Iowa, New Mexico and Montana move up. Expensive ones like Hawaii, Massachusetts and California move down. Nevada stays first ($65.47 in US average dollars), with North Carolina second ($61.45).

![States real wage](figures/08_states_real_wage.png)

## Phase 4 findings: what does a union gig pay?

Run it: `python notebooks/phase4_union_scales.py` (downloads the PDF once, then saves every parsed rate to `data/local802_scales.csv`).

AFM Local 802, the New York musicians' union, sets minimum pay ("scale") per service. Its club date and Broadway scales are for members only. That hurts: Broadway is one of the few places a jazz player can get steady union work, and its pay is exactly what we can't see. The public scale closest to them covers freelance classical concerts, chamber music and religious services, which also links back to the church finding in Phase 1. We use its first contract year (September 2025 to September 2026), the closest to BLS's May 2025 data.

**9. Union minimums beat what most New York musicians earn per hour.** A union orchestra concert pays at least $356.01 for up to 2.5 hours on stage, or $142.40 an hour, which is above the 90th percentile of New York payroll musicians ($133.33). Rehearsals pay less ($71.46 an hour), but even a whole gig with two rehearsals works out to $95.11 an hour, well above the New York median ($66.29). Scale only counts hours in the room. Practice, travel and the unpaid time between gigs are not in it.

![Union vs BLS hourly](figures/09_union_vs_bls_hourly.png)

**10. Covering a New York budget takes about 2 union gigs every week.** A gig here means one booking, not a steady job. Our assumption: a concert gig is two 2.5 hour rehearsals plus the concert, and a church gig is one 2 hour rehearsal on an earlier day plus the service (a same day rehearsal inside the service's 3 hour window is already included in the service fee). That makes an orchestra gig $713 in cash. On top of that the employer pays 17.99% into the union pension and $92.36 per show plus $34.67 per rehearsal into health insurance, so the true cost of the gig is about $1,003. Benefits don't pay rent, though, so we count cash only: 92 orchestra gigs, 82 chamber gigs or 131 church gigs a year to reach MIT's basic New York budget ($65,510). The hourly rate is generous. Getting hired that often is the hard part, which matches the low steady hours seen in Phases 1 and 3.

![Union job breakdown](figures/10_union_job_breakdown.png)

## Phase 5 findings: what changes once the self-employed are counted?

The wage data in Phase 1 only covers people on a payroll. The Census Bureau's American Community Survey (ACS) asks households, so it counts both. It doesn't record genre either, so findings 11 and 12 are not about jazz alone.

**11. About half of working musicians and singers are self-employed.** In 2024 it was 51.1% (plus or minus 2.0 points), against 48.3% employees. Among people working full time all year, the self-employed median was $40,610 (plus or minus $6,249) and the employee median was $65,991 (plus or minus $6,237). Across all musicians, the medians were $27,412 and $24,366, and the margins of error overlap, so the survey can't say which group earns more. The self-employed were also more often without health insurance: 14.9% against 6.8%.

![Earnings by type of work](figures/11_acs_earnings_by_class.png)

**12. Most arts businesses with no employees take in under $25,000 a year.** The Census counted 1,115,783 businesses run by independent artists, writers and performers with no paid employees in 2024. One person can run more than one. They averaged $32,015 in receipts, and 76% took in less than $25,000. Receipts are before expenses, so they aren't income, and musicians can't be separated from the other artists.

![Receipts of businesses with no employees](figures/12_nonemployer_receipts_classes.png)

**13. Surveys of jazz musicians give very different answers depending on who they reach.** A National Endowment for the Arts (NEA) study of 2000 income surveyed union members who play jazz, and 63% of them called themselves professional jazz musicians. Their median music income fell in the $20,001 to $40,000 class. Its second sample, built to include players outside the union, had a median in the $7,001 to $12,000 class. Health coverage was 89% in the first group and 63% in the second. In a separate 2011 online survey, jazz musicians reported that 37% of their music revenue came from live shows, 24% from teaching and 15% from salaries, on average. Neither the second NEA sample nor the online survey was a random sample.

![Jazz surveys next to Census data](figures/13_jazz_studies_vs_acs.png)

Method, limits and every source: [docs/phase5_self_employed.md](docs/phase5_self_employed.md).

## Phase 6 findings: how many people finish a jazz degree?

**14. US colleges award about 520 jazz degrees a year, with no clear trend over a decade.** The count was 501 in 2023-24: 335 bachelor's, 154 master's and 12 doctor's degrees. From 2014-15 it ranged from 478 to 555.

![Jazz degrees by year](figures/14_jazz_degrees_by_year.png)

**15. Jazz graduates are a small group in a crowded field.** Projections show about 19,400 openings a year for musicians and singers of every genre from 2024 to 2034. Colleges gave out 23,368 music degrees in 2023-24, not counting music teaching, or 120 for every 100 openings. Jazz was 2.1% of those degrees. This compares sizes. It isn't a placement rate, because nothing in the data links graduates to jobs. The openings number comes from Projections Central, which republishes the Bureau of Labor Statistics figures, because BLS blocks scripts.

![Degrees and openings](figures/15_degrees_vs_openings.png)

Method, limits and every source: [docs/phase6_jazz_degrees.md](docs/phase6_jazz_degrees.md).

## Phase 7 findings: how big is the audience for jazz?

**16. In 2022, 6.3% of US adults went to a live jazz performance, about 1 in 16. In 2002 it was 10.8%, or 1 in 9.** The rate was 7.8% in 2008, 8.1% in 2012 and 8.6% in 2017. The NEA reports the drop from 2017 to 2022 as statistically significant, but the 2022 question was reworded to leave out online shows, so the chart breaks the line there.

![Jazz attendance](figures/16_jazz_attendance.png)

**17. Jazz is about 1% of recorded music in the US.** Counting album sales, song sales and streams together, it was 1.4% in 2014 and 1.0% in 2025. Of on-demand audio streams alone, it was 0.8% in 2025. An older survey of music buyers had jazz at 4.8% of spending in 1990, but it measures dollars, so it can't be joined to the newer numbers.

![Jazz share](figures/17_jazz_share.png)

None of this measures ticket prices, gig counts or musician income. It is background for the pay findings and doesn't explain them.

Method, limits and every source: [docs/phase7_jazz_audience.md](docs/phase7_jazz_audience.md).

## Phases

- **Phase 1 (done), wage baseline:** national + state/metro wage distribution for musicians & singers (BLS OEWS), compared to other creative occupations and to jazz-hub cities (NYC, Chicago, New Orleans) specifically.
- **Phase 2 (done), streaming economics:** model musician income from streaming using published per-stream rate estimates (Spotify Loud & Clear report, Royalty Exchange rate estimate), for example "streams needed to earn $X/year."
- **Phase 3 (done), cost of living:** compare musician wages to MIT living costs in jazz cities and adjust state wages with BEA Regional Price Parities.
- **Phase 4 (done), union rates:** parse the public AFM Local 802 classical scale PDF and compare it to BLS wages and MIT living costs in New York.
- **Phase 5 (done), self-employed musicians:** use Census microdata, Census business counts and two studies of jazz musicians to cover the players payroll data misses.
- **Phase 6 (done), jazz degrees:** count jazz degrees from federal college data and compare them to projected openings.
- **Phase 7 (done), audience:** track live jazz attendance and the jazz share of recorded music.
- **Phase 8 (optional), jazz repertoire angle:** fold in the Kaggle "Jazz Standards" dataset for a music-content dimension alongside the economics analysis.

## Raw data

Almost every dataset comes straight from the organization that publishes it. The few numbers read secondhand are labeled in the source lists. Small copies are saved in `data/`, so you don't need the big BLS download to run phases 1 to 4. Phases 5 to 7 download their own source files on the first run: about 600MB, 95MB and 215MB.

| Data | Published by | How it gets here | Saved in `data/` as |
|---|---|---|---|
| Wages for musicians and 5 comparison jobs, May 2025 | U.S. Bureau of Labor Statistics (OEWS) | Downloaded by hand: BLS blocks scripts. Phase 1 filters the 80MB, ~413,000 row file down to the jobs we use | `creative_occ_2025.csv` (raw file not in git) |
| Basic yearly budget, one adult, no children, 7 metros | MIT Living Wage Calculator | Phase 3 reads the budget table from each metro page (MIT allows up to 10 locations with its citation) | `mit_living_costs_2026.csv` |
| Regional Price Parities by state, 2024 | U.S. Bureau of Economic Analysis | Phase 3 downloads the zip | `bea_rpp_state.csv` |
| Union minimum pay, Sept 2025 to Sept 2028 | AFM Local 802 (New York musicians' union) | Phase 4 downloads the PDF and parses every rate line with pdfplumber | `local802_scales.csv` (PDF not in git) |
| Musicians by type of work and earnings, 2024 | U.S. Census Bureau (ACS microdata, Nonemployer Statistics) | Phase 5 downloads the zips | `phase5_*.csv` (raw files not in git) |
| Jazz musician surveys, 2000 and 2011 | National Endowment for the Arts; Peter DiCola | Phase 5 reads the PDFs | `phase5_sources.csv` |
| Degrees by subject, 2014-15 to 2023-24 | National Center for Education Statistics (IPEDS) | Phase 6 downloads the zips | `phase6_jazz_degrees.csv` |
| Live jazz attendance and jazz share of recorded music | National Endowment for the Arts; Nielsen, MRC Data and Luminate | Phase 7 downloads the reports | `phase7_jazz_audience.csv` (reports not in git) |
| Artist earnings tiers, 2025 (4 numbers) | Spotify, Loud & Clear report | Typed into `notebooks/phase2_streaming.py` | none |

The per-stream rate and the artist shares in Phase 2 aren't raw data. They're a third-party estimate and our assumptions, labeled as such above.

## Data sources
Accessed October 3 to 4, 2026, except the living wage pages, which list their own dates.

- U.S. Bureau of Labor Statistics. Occupational Employment and Wage Statistics (OEWS), May 2025, all data file (SOC 27-2042, Musicians and Singers). https://www.bls.gov/oes/special-requests/oesm25all.zip. Hourly-only wages for musicians: "Field Descriptions" sheet in the same file. Coverage note (OEWS excludes the self employed): https://www.bls.gov/oes/oes_emp.htm
- Spotify. Loud & Clear 2025 (artist earnings tiers and the 100,000th artist). https://loudandclear.byspotify.com/takeaways/. How royalties are pooled ("streamshare"): https://loudandclear.byspotify.com/process/
- Spotify. Loud & Clear FAQ (no fixed per-stream rate; roughly two thirds of music revenue paid to rights holders). https://loudandclear.byspotify.com/faq/
- Royalty Exchange. "How Much Streaming Platforms Pay Per Stream in 2026" (third-party estimate, Spotify: $0.003 to $0.005), July 15, 2026. https://royaltyexchange.com/blog/how-much-do-streaming-platforms-pay-per-stream
- Spotify for Artists. Track monetization eligibility (1,000 stream threshold, April 2024). https://support.spotify.com/us/artists/article/track-monetization-eligibility/
- UK Competition and Markets Authority. Music and streaming: final report, November 29, 2022. p. 45: Table 2.8, average gross royalty rate in new multi-track contracts across the majors, 19.7% (2012) to 23.3% (2021); and the average royalty rate before recoupment for all UK artists signed to majors, 25.0% to 26.3% (2017 to 2021), defined in footnote 98 as artist earnings divided by the majors' streaming income from UK artists. https://assets.publishing.service.gov.uk/media/6384f43ee90e077898ccb48e/Music_and_streaming_final_report.pdf
- Luminate. 2025 Year-End Music Report: https://luminatedata.com/reports/yearend-music-industry-report-2025/. The top 10 core genres by US audio streams were read secondhand from @chartdata, January 14, 2026: https://x.com/chartdata/status/2011464844604543155
- MIT Living Wage Calculator (one adult, no children). The Living Wage Institute allows direct use of up to 10 locations with its citation; this project uses 7, each cited in the Institute's required format:
  - New York: Living wage data sourced from the Living Wage Institute via https://livingwage.mit.edu/metros/35620. Accessed on October 4, 2026.
  - San Francisco: Living wage data sourced from the Living Wage Institute via https://livingwage.mit.edu/metros/41860. Accessed on October 5, 2026.
  - Los Angeles: Living wage data sourced from the Living Wage Institute via https://livingwage.mit.edu/metros/31080. Accessed on October 3, 2026.
  - Chicago: Living wage data sourced from the Living Wage Institute via https://livingwage.mit.edu/metros/16980. Accessed on September 28, 2026.
  - Nashville: Living wage data sourced from the Living Wage Institute via https://livingwage.mit.edu/metros/34980. Accessed on October 1, 2026.
  - Las Vegas: Living wage data sourced from the Living Wage Institute via https://livingwage.mit.edu/metros/29820. Accessed on October 3, 2026.
  - New Orleans: Living wage data sourced from the Living Wage Institute via https://livingwage.mit.edu/metros/35380. Accessed on October 5, 2026.
- U.S. Bureau of Economic Analysis. Regional Price Parities by State (SARPP), 2008 to 2024. https://apps.bea.gov/regional/zip/SARPP.zip
- Musicians Union of Las Vegas, AFM Local 369. About (Strip headliners and production shows; negotiates wages with employers). https://musicians.vegas/about/
- AFM Local 802. Single Engagement Classical Wage Scales & Conditions, effective September 12, 2025 through September 11, 2028 (PDF, not redistributed here; the script downloads it). https://www.local802afm.org/wp-content/uploads/2025/12/SINGLE-ENGAGEMENT-CLASSICAL-SCALES-2025-2028-v121625.pdf. All public contracts: https://www.local802afm.org/contracts/

Phases 5 to 7, accessed December 22, 2026. Page numbers, exact wording and the smaller sources are in the three files in `docs/`.

- U.S. Census Bureau. American Community Survey 2024 1-year Public Use Microdata Sample (occupation 2752, Musicians and Singers). https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pus.zip
- U.S. Census Bureau. Nonemployer Statistics 2024 (NAICS 71151 and 7111). https://www2.census.gov/programs-surveys/nonemployer-statistics/datasets/2024/historical-datasets/
- Jeffri, Joan. Changing the Beat: A Study of the Worklife of Jazz Musicians. NEA Research Division Report #43, 2003. Volume II (union musicians): https://www.arts.gov/sites/default/files/JazzII.pdf. Volume III (respondent-driven sample): https://www.arts.gov/sites/default/files/JazzIII.pdf
- DiCola, Peter. Money from Music: Survey Evidence on Musicians' Revenue and Lessons About Copyright Incentives. https://www.giarts.org/sites/default/files/Money-from-Music_Survey-Evidence-on-Musicians-Revenue.pdf
- National Center for Education Statistics. IPEDS Completions, 2014-15 to 2023-24 (CIP 50.0910, Jazz/Jazz Studies). https://nces.ed.gov/ipeds/datacenter/data/C2024_A.zip. Checked against Digest of Education Statistics, Table 318.30: https://nces.ed.gov/programs/digest/d23/tables/dt23_318.30.asp
- Projections Central. Long-Term Occupational Projections, 2024 to 2034 (republishes BLS). https://public.projectionscentral.org/Projections/LongTerm?page=5
- National Endowment for the Arts. 2008 Survey of Public Participation in the Arts, Report #49 (1982 to 2008 rates), Figure 3-7: https://www.arts.gov/sites/default/files/2008-SPPA.pdf. Arts Participation Patterns in 2022, Figure 3: https://www.arts.gov/sites/default/files/2022-SPPA-final.pdf. The 1985, 2012 and 2017 reports are listed in `docs/phase7_jazz_audience.md`.
- Luminate. 2025 Year-End Music Report, PDF page 77 (jazz share). https://luminatedata.com/wp-content/uploads/2026/01/2025-Year-End-Music-Report-1.2026.pdf. Nielsen. 2014 U.S. Report, page 2: https://develop.nielsen.com/wp-content/uploads/sites/2/2019/04/201420Nielsen20Music20US20Report.pdf

Planned for Phase 8 (not used yet): Kaggle Jazz Standards dataset, https://www.kaggle.com/datasets/melihcanyardi/jazz-standards
