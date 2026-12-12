# NYC 311 housing complaints · Four findings

Analysis covers 1,725,894 requests across six selected NYC 311 categories, created in 2023–2025. Each finding has an executed notebook with methods, checks, and a figure. A property is a tax lot and can contain multiple buildings. Recorded closure, complaint overlap, and later reporting describe what entered the administrative records. Physical repairs and unreported conditions are unobserved. [Project proposal](Project%20Proposal-2.pdf)

## 1. Demographic equity

**Heat or hot water accounted for 55 of every 100 requests in lower-income tracts and 42 in higher-income tracts in 2025**, among the six categories studied. Repeated calls could inflate that comparison. When nearby reports of the same category at the same property were grouped into episodes, heat still accounted for 38 of every 100 episodes in lower-income tracts and 28 in higher-income tracts. On the same eligible tickets before grouping, the shares were 55.2% and 43.7%. The ordering appeared in 2023 and 2024 as well. [Problem 1 answers](problem1_findings.md)

**About four extra unsanitary-condition tickets per 100 remained open after two weeks in higher-income tracts.** The adjusted high-minus-low tract income contrast was **4.07 percentage points** (95% tract-clustered interval **2.60–5.54**) in 230,337 eligible HPD requests from 2024–2025. The comparison accounts for complaint detail, property age and size, prior reports, borough, season, year, density, and renter share. The direction held at 7 and 30 days, in both years, and under logistic standardization. Giving each property equal total weight produced a 4.89-point gap (95% interval 3.66–6.12).

### Which complaint details and recorded outcomes contribute to the gap?

The raw gap was 7.94 points. A tract-bootstrap decomposition attributes **0.65 points** to complaint-detail mix (95% CI **0.03 to 1.26**) and **7.29 points** to differences within details (95% CI **5.21 to 9.52**). Comparing tickets filed in the same borough and week, the adjusted gap was **5.29 points for pests** (95% CI **3.21 to 7.38**) and **6.53 for garbage or recycling storage** (95% CI **2.30 to 10.76**). Both estimates remained significant after Holm correction across four details.

Matching 166,425 unchanged closure timestamps or open records to NYC 311 resolution messages gives an adjusted gap of **3.64 points** (95% CI **1.98 to 5.31**). Cases that ended with access problems or an incomplete inspection contributed **+3.38 points** (95% CI **2.20 to 4.57**). Inspections without a violation contributed **+1.73** (95% CI **0.75 to 2.71**), while inspections with violations offset **−1.44** (95% CI **−2.03 to −0.85**). Each of the three contributions survived Holm correction across pathways. These are final recorded dispositions. The data leave the immediate cause of the delays and who controlled inspection access unresolved. [NYC 311 resolution data](https://data.cityofnewyork.us/resource/erm2-nwe9.csv)

**Pursue** the category-specific closure gap as a question about how HPD processes unsanitary-condition requests. **Prune** a single income ranking of service performance across categories. The same adjusted two-week comparison was close to zero for plumbing and heat. Show the two-week panel with its uncertainty intervals. [Notebook 1](problem1.ipynb)

## 2. Connected housing complaints

**Plumbing and unsanitary complaints shared a property-month 44% more often than expected in 2025.** There were **18,418 observed co-report months versus 12,757 expected** after shuffling active months within each property-quarter while preserving how often that property reported each category. The property-bootstrap interval was **43%–46% more**. The 2023–2024 result was 45% more. In 2025, 50.8% of property-months with plumbing also had an unsanitary report.

### Why the complaints overlap

The excess is concentrated at intake time. **91.2%** of the observed property-months with a same-day pair had a pair in the same five-minute bin (95% property-bootstrap CI **90.6% to 91.6%**, using days 1–28). There were **12,375** matching property-months, versus **11 on average** (95% CI **6.7 to 16.7**) after shifting one category by whole weeks inside the same month. Creation times matched exactly in 11,850 property-months. Under the quarterly shuffle, months with a same-day pair occurred **2.66 times** as often as expected (95% CI **2.64 to 2.68**), while months with no same-day pair occurred **0.52 times** as often (95% CI **0.51 to 0.54**). This points to a shared reporting episode or intake process. The ticket records leave caller identity and any physical link between conditions unresolved.

**Pursue** joint review of tickets that arrive together at the same property. The timing supports reviewing them as a reporting episode, with the physical relationship unresolved. Properties with a paired month had a median of 25 units, compared with 8 for other properties reporting either category. **Prune** a plumbing-first alert because each category led about half the pairs within 7, 14 and 30 days when same-day pairs were excluded. Prune the general rodent–waste–sewer rule. For example, waste–rodent lift was 0.49 in active census block-months and 2.04 when quiet months entered the denominator. Show observed and expected counts together. [Notebook 2](problem2.ipynb)

## 3. Persistent hotspots

**Returning winter clusters recovered 70% of the Q1 2025 heat-report footprint.** The rule selected cells that clustered in Q1 of both 2023 and 2024. Using the same 1,822-cell budget, raw ticket volume recovered **61%** and Q1-only raw volume recovered **60%**. Requiring clustering in six of eight discovery quarters recovered **22%** with a smaller list. Of the 1,275 winter-rule cells outside that smaller list, 1,228 clustered again in Q1 2025.

### Why the winter map worked

At the same budget, ranking by nearby distinct lots in Q1 2024 alone recovered **68.5%** of the held-out footprint, **8.02 points** more than ranking by Q1 tickets (95% 2 km spatial-block CI **5.35 to 10.56**). This accounts for most of the **9.68-point** benchmark gain of repeated DBSCAN (95% CI **6.31 to 13.07**). Requiring high nearby-lot counts in both earlier winters added **0.55 points** over the 2024-only nearby-lot rule (95% CI **−0.89 to 2.00**). The evidence favors geographic breadth across properties, with weaker evidence for a separate benefit of using two prior winters.

There is also a temperature signal within calendar months. A **10°F drop** in the two-day Central Park temperature measure corresponded to **56.5% more properties filing heat or hot-water reports in Q1 2025** (95% CI **48.0% to 65.6%**, Poisson model with month, weekday, and autocorrelation-robust intervals). Q1 2023–2024 showed a similar association. The temperature analysis measures citywide reporting by day. The map analysis measures where clusters return. It comes from one outdoor station and cannot identify the source of a particular outage. [NOAA Central Park daily summaries](https://www.ncei.noaa.gov/cdo-web/datasets/GHCND/stations/GHCND:USW00094728/detail)

**Pursue** property-based spatial rankings for winter planning. Keep the latest-winter nearby-lot rule as a simpler benchmark and the smaller broad-persistence footprint as a core. The repeated-Q1 rule beat both volume benchmarks under all six spatial settings. **Prune** raw ticket density as the primary definition of persistence. At the main settings it marked 1,283 cells in at least nine quarters, compared with 931 for episodes and 503 for distinct properties. Show the earlier map beside the held-out winter map. The return test covers one winter. [Notebook 3](problem3.ipynb)

## 4. Post-closure recurrence and priority queues

**One slot per property per week surfaced about eight times as many property-weeks with a later report.** In the 2025 simulation, the same recurrence score and **47,883 available slots** yielded **4,737** such property-weeks when ranking individual tickets and **38,932** when keeping one ticket per property per week. The outcome was a same-category report within 30 days after weekly dispatch. A five-week cooldown kept outcome windows disjoint for each property and still surfaced **28,822** property-weeks at the same capacity.

### Why the property cap worked

**72.8% of the original queue's slots** went to extra tickets sharing a property, category, and exact closure time. Collapsing those records added **16,801** property-weeks with a later report (95% paired 5-week block CI **9,691 to 24,862**). Collapsing all remaining same-category closures within each property-week added **15,091** (95% CI **8,654 to 22,178**). Capping across categories added **2,303** (95% CI **1,890 to 2,761**). These increments depend on the order of the reductions.

The unrestricted queue reached **5,174** distinct property-weeks at **91.6%** yield. The capped queue reached **47,883** at **81.3%** yield. Wider reach more than made up for the lower yield, producing **8.22 times** as many flagged property-weeks with a later report (95% CI **5.67 to 10.76**). These are measures of retrospective queue coverage under a fixed budget.

**Pursue** property-level ranking. Under the one-slot rule, prior volume surfaced 35,312 property-weeks with a later report, while recurrence surfaced 38,932. Adding illustrative severity and neighborhood need surfaced 37,729 and raised the share of slots in low-income tracts from 60.8% to 66.6%. **Prune** ticket-level average precision as the sole measure of a follow-up list. The forest's 2025 average precision was 0.906 on tickets and 0.837 when exact property/category/closure-time duplicates counted once. Show the queue comparison at fixed capacity. The simulation measures which later reports the rules would have flagged under the observed service process. [Notebook 4](problem4.ipynb)

## What remains against the proposal

- **Historical property features in Experiment 4.** The cached PLUTO attributes lack a release usable at prediction time. The model tests complaint histories at each property, prior HPD violations, and release-dated ACS. A dated PLUTO archive is needed to isolate what building age and residential unit count add. [NYC Planning PLUTO source](https://data.cityofnewyork.us/City-Government/Primary-Land-Use-Tax-Lot-Output-PLUTO-/64uk-42ks/about_data)
- **Refresh the shared data extract before redistribution.** The older cached tract join misaligned some records after invalid coordinates were filtered. The notebooks that use neighborhood data rebuild the relevant spatial join or use the raw tract polygons directly. The working-tree pipeline contains the index fix. Any shared copy made from the older extract still needs regeneration and a refreshed quality report.
- **Extend validation when a new complete period is available.** The main connected-failure and recurrence checks use 2025, and the hotspot check uses Q1 2025. A later independent period would test how well these project findings carry forward. The NOAA extension now tests temperatures within calendar months. The hotspot holdout still covers one winter.
- **Package the submission if a separate report or slide deck is required.** The four headline results, figures, and simulation are ready in this brief and the notebooks.

Public work has already documented chronic heat complaints and linked-ticket practices. The contributions here are the adjusted income contrast, the property-quarter shuffle comparison, the out-of-time winter map benchmark, and the fixed-capacity property queue simulation. [NYC Comptroller, Turn Up the Heat](https://comptroller.nyc.gov/reports/turn-up-the-heat/) · [NYC Council, Are City Agencies Responding to 311?](https://council.nyc.gov/data/311-agency/)
