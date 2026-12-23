# Phase 5: musicians once the self-employed are counted

Run it: `python notebooks/phase5_self_employed.py`. It downloads about 600MB into `data/raw_phase5/` on the first run (not for git), writes the small tables `data/phase5_*.csv`, charts `figures/11` to `13`, and ends with checks that must all pass. Every figure below is traceable to a row in `data/phase5_sources.csv`.

BLS wage data (Phase 1) leaves out self-employed players. This phase uses sources that do count them. None of them records music genre, so the Census numbers are about all musicians and singers. The jazz-specific evidence comes from two studies that asked musicians directly, and both have limits listed below.

## What changed in the picture

**1. About half of working musicians and singers are self-employed.** In the Census Bureau's 2024 American Community Survey (ACS), 51.1% of employed musicians and singers (plus or minus 2.0 points) work for themselves, 48.3% are employees, and the rest are unpaid family workers. That is 85,876 self-employed and 81,220 employees out of 168,219 people. 1,779 survey records sit behind this. Census's own published count for the occupation is 167,837 (margin of error 6,820), so our count is within 0.3% of it. BLS payroll data sees only the employee half.

**2. Across all musicians the self-employed do not clearly earn less. Among full time, year round players they do.** Median earnings from all jobs in 2024 dollars, for people with earnings above zero:

| Group | Median | 90% margin of error | Records |
|---|---|---|---|
| All musicians and singers | $25,381 | 2,032 | 1,769 |
| Employees | $24,366 | 5,218 | 900 |
| Self-employed | $27,412 | 3,902 | 861 |
| Employees, full time year round | $65,991 | 6,237 | 197 |
| Self-employed, full time year round | $40,610 | 6,249 | 300 |

The first three rows overlap, so the survey cannot say which group is higher. The last two rows do not overlap. Self-employed players are more likely to work full time all year (38.6%, plus or minus 4.0, against 26.1%, plus or minus 2.8, for employees), and a third of all musicians (32.8%) do. Charts: `figures/11_acs_earnings_by_class.png`.

**3. The self-employed are more often uninsured.** 14.9% of self-employed musicians have no health insurance (plus or minus 2.7), against 6.8% of employees (plus or minus 1.9) and 11.0% overall. The median age is 44 overall (47 for employees, 43 for the self-employed).

**4. Most arts businesses with no employees are small.** In the Census Nonemployer Statistics for 2024 (businesses with no paid employees), there are 1,115,783 businesses run by independent artists, writers and performers (NAICS 71151) with $35.7 billion in receipts, an average of $32,015 each, and 76% took in under $25,000. For performing arts companies (NAICS 7111, which includes musical groups and artists but also theater and dance) there are 103,239 businesses averaging $27,245, with 79.5% under $25,000. 95.9% and 91.4% of them are sole proprietorships. Census publishes nothing more detailed than these codes for nonemployers, so musicians cannot be separated out. Receipts are before expenses and are not income. One person can run more than one business. Chart: `figures/12_nonemployer_receipts_classes.png`. State tables are in `data/phase5_nonemployer_state.csv`; California has the most (170,663 independent artist businesses averaging $54,291), then New York (110,871; $40,886) and Texas (78,089; $25,257).

**5. What the jazz studies say.** These come from the NEA study "Changing the Beat" (Joan Jeffri, 2003, on 2000 income) and from a 2011 online survey of musicians by Peter DiCola with the Future of Music Coalition.

- NEA, union (AFM) members who play or sing jazz, in four metro areas (63.3% of them called themselves professional jazz musicians): median income from music about $30,000 in 2000 dollars (the midpoint of the $20,001 to $40,000 income class, not an exact median), which is about $54,650 in 2024 dollars; 1,395 answered. The mean was $33,487 (about $61,002 in 2024 dollars). 89.0% had health coverage.
- NEA, jazz musicians found by respondent-driven sampling, which includes players outside the union (30.1% were union members), in three metro areas: median $9,501 in 2000 dollars, the midpoint of the $7,001 to $12,000 class (about $17,308 in 2024 dollars), mean $15,560 (about $28,345); 617 answered. 63.3% had health coverage and 57% had no retirement plan. The study's executive summary (Volume I, p. 10) prints 43.1% for health coverage, but the table in Volume III (p. 36) shows 63.3%, and 43.1% there is the share whose coverage is an HMO. We use the table. In the San Francisco area almost 66% earned $7,000 or less from all their work as musicians in 2000 (Volume III, p. 14). The executive summary words this as income from jazz work, but the table asks about all music work.
- DiCola 2011 survey, jazz musicians: on average 37% of revenue came from live performance, 24% from teaching, 15% from salary, 4% from recordings and 3% from compositions. The paper gives no sample size for those shares. Of the 812 jazz musicians whose music income could be estimated, 48.0% were in the three lowest estimated music-income groups (music income up to $17,500), and 7.6% in the top three (music income $85,500 or more). Chart: `figures/13_jazz_studies_vs_acs.png`.

The union survey reached steadier, older, more established players than the respondent-driven one, and the gap between them (about $54,650 against about $17,308 in 2024 dollars for the median class) shows how much the answer depends on who gets counted. The NEA also reported that 85% of the union members who play jazz in three of the areas (without Detroit) and 55.3% of the second sample worked full time. Those counts include freelancers, so that is not the same as having a steady job.

## Method

- **ACS (Census, 2024 1-year Public Use Microdata Sample).** The person file, occupation code 2752 (Musicians and Singers, confirmed in the 2024 code list), civilian employed (employment status 1 or 2), 50 states and DC. Self-employed means class of worker 6 or 7 (own business, unincorporated or incorporated); employee means 1 to 5. Earnings are the survey's total person earnings (wages plus self-employment income, all jobs in the past 12 months) times the ADJINC factor (1.01525) to put them in 2024 dollars. Medians and quartiles use person weights and are for people with earnings above zero. Full time year round means usual hours of 35 or more and 50 or more weeks worked. Margins of error are 90% and come from the 80 replicate weights (Census's successive difference method). The script recomputes the medians a second way (repeating each record by its weight) and they match exactly.
- **State medians** are shown only where at least 50 records have earnings: ten states (California, Tennessee, New York, Georgia, Texas, Florida, Illinois, Massachusetts, Pennsylvania, North Carolina), with 56 to 247 records each and wide margins of error. Table: `data/phase5_acs_states.csv`. The 5-year file was not needed and was not used.
- **Check against Census's published tables.** Our weighted total, full time year round count and full time year round median earnings are 1.002, 1.040 and 1.006 times Census's published table values (B24114, B24124, B24121, row Musicians and singers), all inside the published margins of error. Table: `data/phase5_acs_vs_published.csv`.
- **Nonemployer Statistics 2024.** The Census United States and state files, businesses and receipts at the most detailed industry level Census publishes (5 digit NAICS 2022; nothing finer exists in these files for 711). Average receipts are our division of published receipts by published business counts. The Census adds a small amount of random noise to these cells (flag G means changed by under 2%).
- **Inflation.** Dollar amounts from 2000 are shown as published and as 2024 dollars using the BLS CPI-U annual averages (172.2 in 2000 and 313.689 in 2024, a factor of 1.8217).

## Limits

- Genre is not recorded in any Census data. Nothing from the Census tables should be read as being about jazz.
- ACS earnings count every job in the year for people whose main job is music. Nonemployer receipts are before expenses and are not income. BLS wages (Phase 1) are hourly for employees. These measure different things and are shown side by side with labels, never subtracted or averaged. Chart 13 puts ACS and NEA bars next to each other for reading, not for subtracting.
- The ACS is a household survey that people answer about themselves. Round amounts such as $50,000 pile up, so the quartile margins can look unrealistically small. A musician whose main job is something else is not counted in this occupation.
- The NEA numbers are from 2000 income, four (or three) metro areas only, and the study's fieldwork dates are not stated in the three volumes. Its published medians are class midpoints. The respondent-driven sample is not a random sample. The answer counts above are for the income questions. The retirement and full-time work figures come from the executive summary, which prints no sample sizes for them.
- DiCola's survey was online and open to the public, not a random sample, covering all genres with jazz as one group. Its income groups are estimated music income (total income times the share from music), in 2011 dollars (not adjusted here), and the group cut-offs are percentiles of all respondents, not of jazz players.
- Several newer surveys came up in searches but their original reports weren't opened, so none of their numbers are used.

## Sources, in short

Full detail (title, author, page, quoted text, access date) is in `data/phase5_sources.csv`.

- U.S. Census Bureau, ACS 2024 1-year PUMS, https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pus.zip ; code lists at https://api.census.gov/data/2024/acs/acs1/pums/variables/OCCP.json (and COW, ESR, HICOV, ADJINC, STATE).
- U.S. Census Bureau, ACS 2024 table based summary files B24114, B24121, B24124, under https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/1YRData/ .
- U.S. Census Bureau, Nonemployer Statistics 2024, https://www2.census.gov/programs-surveys/nonemployer-statistics/datasets/2024/historical-datasets/ (nonemp24us.zip, nonemp24st.zip), with the record layout and NAICS 2022 code list in the technical documentation folder.
- BLS CPI-U series CUUR0000SA0 through the BLS public API, https://api.bls.gov/publicAPI/v1/timeseries/data/ .
- Joan Jeffri, Changing the Beat: A Study of the Worklife of Jazz Musicians, NEA Research Division Report #43, 2003, Volumes I to III, https://www.arts.gov/sites/default/files/JazzExecSummary.pdf , JazzII.pdf , JazzIII.pdf . Page numbers in the sources file are printed page numbers with the PDF page in brackets.
- Peter DiCola, Money from Music: Survey Evidence on Musicians' Revenue and Lessons About Copyright Incentives (Northwestern Law and Economics Series 13-01, SSRN 2199058, forthcoming in the Arizona Law Review), https://www.giarts.org/sites/default/files/Money-from-Music_Survey-Evidence-on-Musicians-Revenue.pdf .
