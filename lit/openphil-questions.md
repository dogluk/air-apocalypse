# Open Philanthropy's 2021 questions, five years on

*2026-11-29*

Open Philanthropy's [South Asian Air Quality report](https://coefficientgiving.org/research/south-asian-air-quality/)
(June 2021, now under the name Coefficient Giving) is unusually plain about what it did not know.
This file lists those uncertainties, says where this repository stands on each, and takes two of
them further: the ban on old vehicles (§2) and the evidence that particulates kill (§3).

**Key.** **[O]** opened and read at source. **[S]** seen in a search result or a news report of
the document. Numbers in §2 and §3 were read by a research pass on the date above, not yet by a
second reader: **re-read at the source before any of them enters code or data.** The report's
footnotes do not load on the live page; they were read from a
[web archive copy of 2 June 2023](http://web.archive.org/web/20230602121716/https://www.openphilanthropy.org/research/south-asian-air-quality/).

## 1. What they were unsure of, and where we are

| # | Their uncertainty (2021) | Here now |
|---|---|---|
| 1 | The burden numbers cannot be replicated: State of Global Air "does not have open data and code". They would not cut it "by more than a factor of two". | The model computes deaths openly on eight published curves, side by side. In Bengaluru the lowest and highest differ about sevenfold, and both ends are Indian studies (Brown et al. 2022 and Jaganathan et al. 2024), so their factor of two is narrower than India's own evidence. Reproducing GBD 2023's India figure is OW-008. |
| 2 | Natural experiments on mortality: "skeptical" of Ebenstein et al. 2017's headline; reassured by the short-term studies. | Ebenstein 2017 is the basis of one curve (via AQLI; its interval is OW-003). `curves_loglinear.csv` holds two Indian estimates (Jaganathan 2024, a difference-in-differences on district deaths; Brown 2022, the Million Death Study) and one global meta-regression (Vodonos 2018). The other natural experiments on their list were not read until §3. |
| 3 | Publication bias: funnel asymmetry in Pope et al. 2020; no check of the quasi-experimental papers. | Not in the model. See §3. |
| 4 | Brick kilns: 2% (HEI) or 8% (World Bank) of India's PM2.5? Retrofits cut 30–50%? | `zigzag_kilns` (Patna only). OW-030, OW-031, OW-037. The Bangladesh trial (Brooks et al. 2025, *Science*) now exists; no Indian replication. |
| 5 | **Old vehicles:** are the bans enforced, how many old vehicles are there, what would a ban cut? | `old_vehicle_retirement`, odds 0.3 by judgement, both numbers borrowed from TERI 2021 for Delhi-NCR. OW-059. **Updated in §2.** |
| 6 | Vehicles' share of PM2.5: 28% in Delhi's winter, 4% nationally, 50% in Bengaluru, 70% in Mangalore. | `causes.csv` holds every source study per city side by side, never averaged; `lit/city-sources.md` on why they disagree. OW-016, OW-039. |
| 7 | Coal: about 15% of PM2.5; scrubbers cut 80–98%; cost $615M or ten times that; compliance "limited". | `fgd_scrubbers`, odds 0.6. Receptor tables are stand-ins (OW-026, OW-027). The scrubber mandate was reported cut back in July 2025 [S, not yet read]; new estimates are in [`sweep-2026-11.md`](sweep-2026-11.md). The odds need a second look. |
| 8 | Crop burning: "relatively minor", 5% of Delhi's year, up to 40% on days; tractor subsidies. | Three stubble measures. The receptor table is the model's weakest input (OW-025; PAVITRA's open runs, issue #7). The payments trial is published. |
| 9 | LPG: solid fuel is about 40% of the burden; subsidies are badly targeted. | `lpg_refill_subsidy`, first among the fully costed measures in Bengaluru. OW-020, OW-041, OW-063. Vital Strategies' 2024 state-wise costing exists. |
| 10 | Source apportionment is too thin to target anything. | About 60 city reports are public on the clean-air portal ([`city-sources.md`](city-sources.md)); `causes.csv` holds those tabulated so far. Almost none gives an interval on its shares. |
| 11 | "Research on the abatement curve": a menu of options by cost and PM2.5 cut. | This is what the ranking is. Prior ones are in `lit/prior-rankings.md`. |
| 12 | Health effects "of different types of pollutants". | Not modelled: every microgram of PM2.5 counts the same. Black-carbon papers are in the reading list (§6). |
| 13 | Low-cost sensors may not detect small changes. | `lit/landscape.md` A2; IIT Delhi used them to measure road fixes (reading list §7). |
| 14 | Government spending: "difficult to find reliable estimates". | Now known for the national programme: ₹20,130 crore allocated, ₹9,929 crore used by Sep 2025 (reading list §9). |
| 15 | Pollution boards' budgets: $100–300M a year, conflicting. | Not looked at. |
| 16 | Room to spend: at least $25M a year; little beyond. | Their own count in 2026 is $40M+ over about four years (reading list §3). |

## 2. Old vehicles: what happened

Their three questions were whether the bans were enforced, how many old vehicles there are, and
what removing them would cut.

### Were the bans enforced?

On paper yes, on the road mostly no, and the legal test has moved from age to emission standard.

- **Delhi deregistered about 62 lakh vehicles** (Delhi government statistics, 2024–25) but
  impounded 22,397 in 2023 and 39,273 in 2024 ([CAQM Direction 89](https://caqm.nic.in/FileUploadDomain/WebsiteDocument/Home/News/Direction%20No-898c0787f7-417b-4b2c-a8d5-7bbfe01c41aa.pdf), 23 Apr 2025). [O]
- **Refusing fuel to end-of-life vehicles lasted two days.** It began on 1 Jul 2025 with
  number-plate cameras at pumps: 80 vehicles seized on day one, 7 on day two, none on day three,
  and the Delhi government asked for it to stop
  ([Indian Express](https://indianexpress.com/article/cities/delhi/fuel-ban-old-vehicles-delhi-govt-tech-issues-caqm-10104303/),
  [The Hindu](https://www.thehindu.com/news/cities/Delhi/govt-changes-tack-will-not-allow-impounding-of-overage-vehicles-in-delhi/article69769896.ece)). [S]
- **The Supreme Court then barred coercive action on age alone** (12 Aug 2025), and the direction has been
  "in abeyance" since 17 Oct 2025 ([CAQM amendment](https://caqm.nic.in/FileUploadDomain/WebsiteDocument/Home/News/Amendment%20to%20Direction%20No-89%20dt%2017102025f2a7794d-bcfd-467e-9cba-17bb6be3f665.pdf)). [O]
- **On 17 Dec 2025 the court narrowed that protection to BS-IV and later**
  ([order](https://api.sci.gov.in/supremecourt/1985/63998/63998_1985_1_301_67080_Order_17-Dec-2025.pdf)). [O]
  Older standards can be acted against again. By its own reply to an information request, the
  regulator had done no study of these vehicles before the ban [S].
- **Result so far:** of 25,43,679 active end-of-life vehicles in Delhi and the three neighbouring
  states, about 1.86 lakh (roughly 7%) were scrapped or moved out in Jan–Oct 2026; the regulator
  called it "far from satisfactory"
  ([Hindustan Times](https://www.hindustantimes.com/cities/delhi-news/23-million-end-of-life-vehicles-still-plying-in-ncr-sc-told-101795459522749.html),
  [The Hindu](https://www.thehindu.com/news/cities/Delhi/more-than-236-million-end-of-life-vehicles-plying-in-delhi-ncr-caqm-to-sc/article71738088.ece), 24 Nov 2026). [S]
- **Outside the capital region there is no age ban.** The national scrappage policy is "strictly
  based on their fitness, irrespective of vehicle age"; 153 registered scrapping facilities and
  4,65,393 vehicles scrapped by 12 Mar 2026 ([Lok Sabha answer](https://steel.gov.in/sites/default/files/2026-04/lu%205228.pdf)) [O],
  at about a quarter of capacity [S]. Registered scrappers pay owners far less than informal
  dealers ([NITI Aayog, Jan 2026](https://niti.gov.in/sites/default/files/2026-01/Enhancing-Circular-Economy-of-End-of-Life-Vehicles-ELVs-in-India.pdf)) [O].
  Kolkata's 15-year cap on buses was relaxed by its High Court in Nov 2025 [S].
- **What replaced age:** fuel only with a valid pollution certificate across the region from
  1 Oct 2026, winter entry bans on vehicles below BS-VI, and **PARIVARTAN**: ₹9,585 crore
  approved on 3 Jun 2026 to replace about 2.07 lakh BS-IV-or-older trucks and buses in the region
  ([Cabinet note](https://www.pmindia.gov.in/en/news_updates/cabinet-approves-scheme-for-support-to-ncrpb-for-replacement-of-old-trucks-and-buses-in-delhi-ncr-area/)) [O];
  about 40,000 owners had registered by 26 Oct [O, press release].

### How many are there?

Their "low number of vehicles over 10 years old" does not hold on the registry, and the registry
does not describe the road.

- Registry: over 6.1 crore vehicles 15 years or older in Mar 2023, 17.9% of registrations; in Delhi
  about 41% of those registered, in Bihar 2.4% (Rajya Sabha answer as reported by [Factly](https://factly.in/data-share-of-vehicles-older-than-15-years-range-from-more-than-40-in-delhi-to-less-than-3-in-bihar/)). [S]
- The ministry's own correction: 40 crore records, 24.6 crore "active", 9.2 crore fully compliant
  ([Lok Sabha answer, 6 Aug 2026](https://sansad.in/getFile/lsapps/loksabhaquestions/annex/188/AU3089_lw8AD1.pdf)). [O]
  Karnataka: 1,88,77,965 active, 43,70,187 compliant.
- Delhi shows the gap: 61,14,728 overaged on the registry (Mar 2025) against 8,52,396 active
  end-of-life vehicles (Oct 2026).
- Nobody has published a survey of what is on the road by age, or kilometres driven by age.

### What would removing them cut?

Nobody has re-measured their "15% of vehicular pollution", and no study evaluates the Delhi
ban's effect on the air. What exists points away from age and toward emission standard, fuel and
commercial use.

- **Measured on the road:** ICCT's remote sensing in Delhi and Gurugram (111,712 valid readings,
  Dec 2022–Apr 2023): emissions fall with each standard; diesel cars from BS-IV to BS-VI emit 77%
  less NOx and 89% less PM; commercial vehicles emit more than private ones; vehicles older than
  BS-IV were only about 11% of those measured; no trucks were sampled
  ([report](https://theicct.org/wp-content/uploads/2024/08/ID-200-%E2%80%93-Delhi-RS_TRUE_Report_final.pdf)). [O]
- **Estimated from emission factors:** the regulator's expert committee (interim report, 18 Aug
  2026) puts BS-I to BS-III at about 30% of the fleet and nearly 74% of vehicular PM, BS-IV at a
  further 19%, BS-VI at over 41% of the fleet and about 7%. No method or usage weighting is shown.
  [O, on a third-party host]
- **Modelled:** TERI (2025), phasing out old vehicles in 44 cities avoids about 6 tonnes of PM2.5
  a day in 2030, buses half of it ([report](https://teriin.org/files/Shifting_Gears_Towards_Cleaner_Air.pdf)) [O].
  CSTEP (2025): super-emitters are 23% of heavy commercial vehicles and 62% of their PM2.5 [S].

### What this changes here

`old_vehicle_retirement` already asks the standard-based question (replace every truck and bus
older than BS-VI), which is where policy landed. Three things can now be read at source instead of
judged or borrowed:

1. **Odds.** 0.3 is a judgement. Delhi's record is now on paper: a two-day fuel ban, about 7%
   removed in ten months under court pressure, scrappers at a quarter of capacity. Against that,
   a funded replacement scheme with 40,000 registrations in three months.
2. **Cost.** PARIVARTAN gives a public cost for exactly this measure, ₹9,585 crore for about 2.07
   lakh vehicles, to set beside TERI's 2021 net cost per person.
3. **Reach.** OW-059 asks what share of a city's fleet is old and registered there. The Aug 2026
   active-and-compliant counts by state are the first official numbers that are not the raw
   registry. Nothing by city yet.

Not found: any measurement of deterioration with age within one emission standard, the regulator's
"meta-analysis of studies from 2015 to 2025" cited in court, and an age-wise count for Bengaluru
after 2023.

## 3. Does particulate pollution kill, and by how much?

### What their footnotes say

- **On Ebenstein et al. 2017** (the Huai River, the basis of the life-expectancy curve here), footnote
  24: "The statistical significance and magnitude of the paper's findings seem to be dependent on
  the functional form the authors use. If they were to use a linear model rather than a cubic one,
  for example, the mortality effect would not be statistically significant. This isn't to say that
  no effect exists [...] just that this paper may not decisively measure the effect."
- **On the rest**, footnote 25: mostly infant deaths after short-term exposure (Arceo et al. 2016,
  Chay and Greenstone 2003, Heft-Neal et al. 2020), one on adults (Deryugina et al. 2019), and for
  long-term exposure Clancy et al. 2002, Correia et al. 2013 and Pope et al. 2009, whose effects
  "are within a factor of two or three of the Ebenstein et al., 2017 findings".
- **On publication bias**, footnote 27: a 2005 meta-analysis of a related literature cut its effect
  by about 16% for inferred bias; "If we doubled this adjustment on a general principle of
  conservatism, then a publication-bias adjustment would reduce the effect size by roughly a third".

### The papers, as published

| Paper | Design | Headline | Since |
|---|---|---|---|
| [Chen et al. 2013](https://pubmed.ncbi.nlm.nih.gov/23836630/), *PNAS* | Discontinuity at the Huai River; long-term total particulates | Life expectancy 5.5 years lower in the north (95% CI 0.8–10.2) | [Gelman and Zelizer 2015](https://journals.sagepub.com/doi/10.1177/2053168015569830): "statistically significant but substantively dubious, and … sensitive to model choice" |
| [Ebenstein et al. 2017](https://www.pnas.org/doi/10.1073/pnas.1616784114), *PNAS* | Same river, PM10, later deaths | 3.1 years lower (1.3–4.9); 0.64 years per 10 µg/m³ PM10 (0.21–1.07) | Authors report robustness to estimator, bandwidth and a placebo river. [Gelman 2018](https://statmodeling.stat.columbia.edu/2018/08/02/38160/): "I still don't buy their claims" |
| [Chay and Greenstone 2003](https://www.nber.org/papers/w10053) | US Clean Air Act as instrument; infants | A 1% fall in particulates, a 0.5% fall in infant deaths | No interval in the abstract |
| [Arceo, Hanna and Oliva 2016](https://doi.org/10.1111/ecoj.12273), *Economic Journal* | Thermal inversions, Mexico City; infants, weekly | 0.24 infant deaths per 100,000 births per µg/m³ PM10 | A [2026 replication](https://hdl.handle.net/10419/344062) reproduces it; from rebuilt public data the direction holds but significance only in some specifications |
| [Clancy et al. 2002](https://pubmed.ncbi.nlm.nih.gov/12401247/), *Lancet* | Dublin's coal ban, before and after | Non-trauma deaths −5.7%, cardiovascular −10.3% | The authors' own re-analysis (2013) found no significant fall in total or cardiovascular deaths; respiratory −17% |
| [Deryugina et al. 2019](https://www.aeaweb.org/articles?id=10.1257/aer.20180279), *AER* | Wind direction, US elderly, daily PM2.5 | 1 µg/m³ for a day, 0.69 more deaths per million over three days | Replication package public. A later paper by the same group finds lifetime effects 7–8 times a simple extrapolation of short-run ones |
| [Heft-Neal et al. 2020](https://fse.fsi.stanford.edu/publication/dust-pollution-sahara-and-african-infant-mortality), *Nature Sustainability* | Saharan dust, African infants | +10 µg/m³, infant mortality 24% higher (10–35) | |

Three of the seven have been weakened or disputed since 2021 (both Huai River papers, and Dublin
by its own authors). None is Indian.

### What India has now that it did not in 2021

| Study | What | Finding | In the model |
|---|---|---|---|
| [Jaganathan et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11790315/), *Lancet Planet Health* | Difference-in-differences on registered deaths by district, 2009–19 | All-cause mortality 8.6% higher per 10 µg/m³ (6.4–10.8) | Yes, the highest curve |
| [Brown et al. 2022](https://pubmed.ncbi.nlm.nih.gov/36102642/), *EHP* | Million Death Study, individual deaths | Stroke 1.09 per 10 µg/m³ (1.04–1.14); "no significant excess" for heart disease, chronic respiratory or all non-accidental deaths | Yes, the lowest curve |
| [de Bont et al. 2024](https://pubmed.ncbi.nlm.nih.gov/38969471/), *Lancet Planet Health* | Ten cities, daily deaths, with an instrument | 1.4% per 10 µg/m³ (0.7–2.2); instrumented 3.6% (2.1–5.0); slope flattens at high levels; 7.2% of daily deaths attributable (4.2–10.1) | **No** |
| [Krishna et al. 2021](https://pubmed.ncbi.nlm.nih.gov/34414349/), *Environ Epidemiol* | Delhi, daily deaths | 0.8% per 25 µg/m³ (0.3–1.3); tapers above 125 | **No** |
| [Saraswat and Bansal 2020](https://doi.org/10.2139/ssrn.3542183), preprint | Discontinuity at the edge of the Indo-Gangetic Plain | Life expectancy 2.6 years lower | No. A geographic boundary, not a policy one; never published in a journal |

So the two ends of this model's sevenfold spread are both Indian, both recent, and they disagree
about whether long-term PM2.5 raises all-cause deaths at all.

### Publication bias

- The WHO's updated review of long-term PM2.5 ([Orellano et al. 2024](https://www.ssph-journal.org/journals/international-journal-of-public-health/articles/10.3389/ijph.2024.1607683/full)):
  relative risk 1.095 per 10 µg/m³ (1.064–1.127) from 53 estimates; Egger's test p = 0.45,
  "publication bias is unlikely". Heterogeneity is extreme (I² 99.6%).
- The one assessment of the natural-experiment literature covers short-term effects only
  ([Bagilet and Zabrocki-Hallak](https://vincentbagilet.github.io/inference_pollution/inference_pollution_paper.pdf),
  2022, revised 2026): if true effects were half those published, the median study would
  exaggerate by 1.7; against meta-analysis benchmarks the median exaggeration for PM2.5 is 1.
- Nobody has published a bias-corrected long-term estimate.

### Shape at Indian concentrations

Curves that flatten (GBD's, GEMM, Fusion) imply roughly 3–5% more deaths per 10 µg/m³ at
50–100 µg/m³. Cohorts measured at high exposure in China imply 5–11% (hazard ratios 1.09 at a
mean of 43.7 µg/m³, 1.11 at 64.9, 1.055). That two-to-threefold gap is wider than any
publication-bias correction on the table.

### Where their "factor of two" stands

As a central reading it has held: the sign is better supported than in 2021, and bias alone does
not reach a factor of two. As a bound for India it has not: India's own estimates run from about
nothing (Brown) to about one and a half times GBD (Jaganathan).

### Checks this model could run on itself

1. Each curve's implied rise in all-cause deaths per 10 µg/m³ at 40, 60, 80 and 100 µg/m³, printed
   beside Jaganathan's 8.6%, Brown's near-zero and the Chinese cohorts' 5.5–11%.
2. For the ten de Bont cities, the long-term attributable share should not come out below their
   short-term 7.2% (4.2–10.1).
3. Deaths converted to years of life, beside Ebenstein's 0.21–1.07 years per 10 µg/m³ PM10; and
   the ranking re-run with every slope divided by 1.5 (their "a third"), to confirm the order of
   measures does not move.
4. de Bont et al. 2024 as a ninth entry: the only instrumented Indian estimate, and absent.
