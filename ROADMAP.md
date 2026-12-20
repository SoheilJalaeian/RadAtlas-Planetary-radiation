# RadAtlas roadmap

**20 December 2026 · Offline audit complete.** RadAtlas reproduces 11 published model cases and checks each against two laboratory endpoints. The original genome prediction question remains open. Neither endpoint qualified for evaluation, and the project intentionally omits the proposed synthetic demo.

[Read the report](REPORT.md) · [Run the audit](README.md#reproduce-the-analysis) · [Inspect the evidence](results/evidence.csv)

## Completed work

- [x] **Evidence review.** Record both [endpoint decisions](results/endpoints.csv), [sources](data/sources.csv) and [exclusions](data/exclusions.csv). The UV-B study reports five isolates in three groups. The ionizing study reports six survival curves without a shared binary classification. Both fall below the planning minimum of 30.
- [x] **Planetary comparisons.** Reproduce the eight UV-B and three cosmic-ray rows below, check both reference ratios and keep the [Mars observation](results/mars.csv) separate.
- [x] **Integration.** Explain why none of the 22 scenario and endpoint pairs supports a direct comparison. Zero coverage says nothing about survival.
- [x] **Presentation.** Publish the [shortfall](results/figures/shortfall.png) and [exposure](results/figures/exposures.png) figures, a worked example in the report and the [offline dashboard](results/dashboard.html).
- [x] **Reproduction.** Verify the reviewed input checksums, reject invalid units and missing values, test the dashboard exports and compare all 12 deterministic outputs across two offline runs. See the [verification record](README.md#verification-record).

## Scope decisions

| Original question or deliverable | Outcome |
|---|---|
| Does genome composition improve on the baseline? | Untested for both endpoints. No strain and genome pairs were verified. The manifest, metrics and folds contain headers only. |
| Genome processing and grouped evaluation | Deferred. The audit does not implement assembly checks, feature extraction, training or fold validation. |
| Synthetic fallback | Omitted by design. The only supported mode is `audit`. |
| Which modeled surfaces differ most? | Surface UV-B is highest for early F0V and lowest for modern M3V. The 100 g/cm² cosmic-ray case gives about 504 times the full-column dose. The two scales remain separate. |

The audit covers the cited study subsets. Its conclusions apply to those inputs. A new evidence review would be needed to change either endpoint decision.

## Reference tables

The [test suite](tests/test_audit.py) compares every modeled case with the rows below. The source register in [data/sources.csv](data/sources.csv) identifies the reviewed editions.

### UV-B across stellar spectra and atmospheres

The following values come from [Rugheimer et al., Table A2](https://arxiv.org/pdf/1506.07200#page=10). Each case is a modeled Earth analog. The host spectrum and atmospheric response are already incorporated. The two epochs differ in more than ozone, so the comparison does not isolate a single cause.

- Shielding fraction = `1 − surface flux / top-of-atmosphere flux`.
- Relative UV-B = `surface flux / 0.798`, using the modern Sun case. Use the source values before rounding.

| Host | Atmospheric epoch | Incoming W/m² | Surface W/m² | Shielding | Relative UV-B |
|---|---|---:|---:|---:|---:|
| F0V | 3.9 billion years ago | 18.0 | 10.3 | 42.78% | 12.9073 |
| F0V | Modern | 23.7 | 0.644 | 97.28% | 0.8070 |
| Sun | 3.9 billion years ago | 5.77 | 3.41 | 40.90% | 4.2732 |
| Sun | Modern | 8.63 | 0.798 | 90.75% | 1.0000 |
| K2V | 3.9 billion years ago | 2.00 | 1.19 | 40.50% | 1.4912 |
| K2V | Modern | 2.63 | 0.404 | 84.64% | 0.5063 |
| M3V | 3.9 billion years ago | 0.0737 | 0.0422 | 42.74% | 0.0529 |
| M3V | Modern | 0.0970 | 0.0120 | 87.63% | 0.0150 |

**Demonstration finding.** In the modern cases, the F0V planet receives about 2.75 times the Sun case's incoming UV-B, yet its surface receives about 81% as much. That reversal is the reason to include atmospheric shielding. Applying a second attenuation factor to the surface column would double-count it.

### Ionizing radiation and atmospheric depth

Use the 100% Earth magnetic moment row from [Atri et al., Table XV](https://arxiv.org/pdf/1307.4704#page=20). Hold the source model and magnetic moment fixed. The depth series is independent of the UV-B grid. Do not invent a mapping from stellar class to cosmic-ray dose.

| Atmospheric column, g/cm² | Model dose, mSv/year | Relative to the 1,036 g/cm² case |
|---:|---:|---:|
| 100 | 171.46 | 504.29 |
| 500 | 8.70 | 25.59 |
| 1,036 | 0.34 | 1.00 |

Divide the modeled dose by 0.34 for this comparison only. [NASA's Mars surface example](https://science.nasa.gov/resource/radiation-measurements-on-mars/) reports about 210 µGy/day, or 0.210 mGy/day. Display it as a separate observational annotation. A dose equivalent in mSv/year cannot stand in for microbial absorbed dose in Gy.

## Original proposal

<details>
<summary>View the original one-day plan and its proposed evaluation criteria</summary>

This section preserves the planning assumptions behind the audit. It includes work outside the delivered scope. Use the [README](README.md#reproduce-the-analysis) for supported commands.

**One-day roadmap · 09:00–17:00 · One person · CPU laptop · Local Markdown report**

By 17:00, a reader should be able to rerun the analysis, see how well genome composition distinguishes published radiation-tolerance classes, and compare surface radiation across modeled worlds. For each world, the report should identify which biological evidence applies and where the evidence runs out.

**The key decision comes at 10:15.** Check UV and ionizing radiation independently. An endpoint with sufficient comparable observations gets a retrospective benchmark. Otherwise, run that part of the software on clearly marked synthetic data and report the gap. A complete demonstration is feasible in a day. A validated prediction of survival on another planet requires independent observations under corresponding conditions.

## 1. What the project will answer

| Question | Result to show | What would change the conclusion? |
|---|---|---|
| Does genome composition carry information beyond GC content and genome length? | Paired differences in balanced accuracy on held-out genera, separately for UV and ionizing radiation | A tie or loss means the richer representation has no demonstrated advantage in this sample. |
| How much does an atmosphere change the UV-B reaching the ground? | Eight modeled Earth analogs spanning four host spectra and two atmospheric epochs | A host with greater incoming UV-B can have lower surface UV-B. Check both quantities. |
| How does atmospheric depth affect cosmic-ray exposure? | Three published model cases at a fixed magnetic moment | Compare cases from the same model with the same dose convention. |
| Which laboratory observations can inform each scenario? | A scenario-by-endpoint evidence table with coverage counts and reasons for gaps | A wavelength, dose, time, or context mismatch limits interpretation even if the classifier performs well. |

The contribution is a reproducible comparison of **genomic evidence, surface exposure, and the limits of connecting them**. Prior work has already examined [microbial responses in a modeled Proxima b setting](https://academic.oup.com/mnrasl/article/494/1/L69/5762693). Avoid a claim of being first.

## 2. Schedule and handoffs

Each row has a hard stop. The eight hours include lunch, a short break, and a final rerun. The paths below are planned outputs of the build.

| Local time | Work | Finish the block with |
|---|---|---|
| 09:00–09:20 | Create the environment, folders and run configuration. Write down the endpoints, label rules, baselines and seed before inspecting model results. | `config.json`, environment version log, one passing smoke test |
| 09:20–10:15 | Inspect metadata first. Match published observations to strains, count both classes by genus and study, and decide the status of each endpoint. Start only matched downloads. | `data/manifest.csv`, `data/observations.csv`, exclusion log and two decisions |
| 10:15–11:15 | Check assembly identity, remove duplicates, compute compact composition summaries, and validate the small offline example. | Cached feature table and quality report |
| 11:15–12:15 | Freeze grouped folds. Compare the baselines and classifier on the exact same records. Save counts, errors and fold scores. | `results/metrics.csv`, fold assignments and first figure |
| 12:15–12:45 | Lunch. Leave any already-started local processing running. | No new dependency on downloads |
| 12:45–13:35 | Enter the two published scenario tables below. Calculate shielding and reference ratios. Verify the reference rows and the F-star example. | `results/scenarios.csv` and exposure figure |
| 13:35–14:25 | Match scenarios to measurement types. Summarize coverage and explain the exclusions. | `results/evidence.csv` and a worked interpretation |
| 14:25–14:35 | Break. | — |
| 14:35–15:25 | Audit leakage, units, missing data, synthetic labels and reproducibility. Fix failures before adding polish. | Passing tests and an audit summary |
| 15:25–16:10 | Write the report, caption the figures and document the exact commands, sources and limitations. | `REPORT.md`, `README.md` and pinned dependencies |
| 16:10–17:00 | Freeze scope. Rerun into an empty output directory from the cached inputs, compare results, and rehearse the demonstration. | Reproducible folder, run log, and signed-off checklist |

**Keep the deadline.** If time slips, drop extra classifiers, codon features, new planets and interface work in that order. Keep the baseline, grouped evaluation, unit checks, evidence table and rerun. No GPU, web service, fresh atmospheric simulation or manual review of hundreds of papers is budgeted.

## 3. Data plan and the 10:15 decision

### Source register

| Source | Use today | Check before use |
|---|---|---|
| [NCBI Datasets genome package](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/data-packages/genome/) and [assembly report](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/data-reports/genome-assembly/) | Retrieve versioned genome FASTA and metadata for the fixed study cohort. | Match the measured strain, BioSample and assembly version. A species name alone is insufficient. |
| [Zenodo extremophile assemblies and metadata](https://zenodo.org/records/17148767) | Optional assembly source or file-format check. Inspect the metadata before downloading the archive. | The record describes temperature and pH categories. Neither is a radiation label. |
| [Comparative genomic study, Table 1](https://academic.oup.com/genetics/article/205/4/1677/6066445) and [a strain-level comparative study](https://pubmed.ncbi.nlm.nih.gov/29474542/) | Trace reported observations to primary studies and identify limitations of proxy labels. | Verify both classes independently. A list of resistant species cannot establish the comparison class. |
| [Rugheimer et al., preprint Table A2](https://arxiv.org/pdf/1506.07200#page=10) | Published top-of-atmosphere and surface UV-B fluxes for modeled Earth analogs. | Use the 280–315 nm band and preserve the host and epoch together. |
| [Atri et al., preprint Table XV](https://arxiv.org/pdf/1307.4704#page=20) | Published galactic cosmic-ray model under different atmospheric columns. | Retain the source's dose convention and magnetic moment. |
| [NASA Curiosity RAD observations](https://science.nasa.gov/resource/radiation-measurements-on-mars/) | Independent Mars context in absorbed dose per day. | Keep observations separate from modeled annual dose equivalents. |

### Minimum records

| File | One row per | Required fields |
|---|---|---|
| `data/manifest.csv` | Biological strain | strain ID, taxon, genus, domain, BioSample, versioned accession, source URL, retrieval date, checksum, inclusion decision |
| `data/observations.csv` | Published observation | strain ID, study ID, citation and table, radiation type, band or particle source, endpoint, value, unit, time basis, sample state, reported class, exclusion reason |
| `data/scenarios.csv` | Model case or observation | scenario ID, host, epoch, radiation type, band, atmospheric assumptions, magnetic moment if relevant, incoming value, surface value, unit, source, evidence type |
| `results/evidence.csv` | Scenario and biological endpoint | scenario ID, endpoint ID, data mode, measured strain count, comparable strain count, status, mismatch reason, permitted conclusion |

Keep unknowns missing. Record the original value alongside any converted value. Store the source URL, table number or page, reuse terms and access date for each input. If redistribution is unclear, share references and checksums with the report.

### Decide separately for each endpoint

1. Restrict the retrospective cohort to previously characterized, nonpathogenic environmental strains. Include *Deinococcus* or archaeal examples only with strain-specific evidence. Record the study and domain so that taxonomy or one publication cannot silently define the classes.
2. Pick one comparable UV band and one ionizing-radiation endpoint where available. Give UV-B priority for the planetary comparison. Keep UV-C, UV-B, and ionizing observations distinct. Preserve reported class definitions. If sources give only continuous values without a defensible published division, summarize those values descriptively.
3. Collapse duplicate assemblies of the same strain. Resolve repeated observations before splitting. Flag conflicting measurements and omit unresolved cases from evaluation. Never infer sensitivity from an absent annotation.
4. Count independent strains, genera and studies by class. For this one-day pilot, aim for at least **30 measured strains, 10 per class, three genera per class and three genus-disjoint folds containing both classes in training and testing**. These are planning thresholds. They do not establish statistical power. If study or domain perfectly separates the classes, report that confounding and withhold the biological performance claim.
5. Record one status per endpoint. Recheck eligibility after downloads and quality filtering at 11:15.

| Status | What runs | What the report may say |
|---|---|---|
| **Measured pilot** | Fixed published cohort passes all checks. Run grouped evaluation. | Report exploratory performance on this cohort and the variation across folds. |
| **Descriptive only** | Some real observations exist, but the classes or splits fail. Show measured counts and use a separate software demo. | State the exact missing evidence. Leave real performance blank. |
| **Demo only** | No usable measurements or matched assemblies by the cutoff. Use a small deterministic synthetic fixture. | Demonstrate the software path only. No empirical accuracy or survival claim. |

For the offline fixture, use 36 artificial records in six fictional groups, both classes represented per group, and seed 42. Give the two endpoints separate mock labels. Keep fixtures and their outputs under `demo/`, mark every demo figure and table **SYNTHETIC**, and exclude them from measured counts. The planetary tables below remain usable in all three modes.

## 4. Genome analysis on a laptop

**Budget.** Start with a small batch and measure elapsed time and peak memory. Estimate the full runtime from input size. Cap the first run at 200 eligible assemblies and reserve 15 minutes of the feature block for checks. If necessary, take a reproducible, group-balanced subset before evaluating results and disclose the selection. Avoid repeated downloads and retain only summaries in memory.

**Representation.** Use one row per strain. Record GC fraction, unambiguous length and the fraction of ambiguous bases. For the composition comparison, use normalized short k-mer frequencies with one consistent strand convention. Count only within contigs and unambiguous sequence. Cache the table by input checksum and feature configuration. Skip codon analysis unless verified coding annotations and spare time are available.

**Comparison.** For each eligible endpoint, use the same held-out genera for all three rows. The goal is to test whether the additional features contribute information.

| Model | Inputs | Purpose |
|---|---|---|
| Majority-class baseline | Training labels only | Establish the trivial reference. |
| Simple logistic regression | GC fraction and log genome length | Test whether basic composition explains the result. |
| Regularized logistic regression | Same basic features plus k-mer frequencies | Measure the incremental difference on unseen genera. |

Use a fixed configuration. Fit preprocessing on each training fold only. Keep identifiers, taxonomy, study names and scenario data out of predictors. Count each independent strain once per endpoint. Inspect whether a single study supplies most errors or most correct predictions. If there are enough independent studies, repeat with study held out as a sensitivity check.

**Evaluation output.** Show the two class counts, balanced accuracy, macro F1, and pooled held-out confusion matrix. Plot the paired difference in balanced accuracy between the two logistic models for each fold. Show all three points and their range. Avoid treating three folds as independent replications. A weak or negative result is a valid finding. Do not select a new split after seeing the scores.

## 5. Connect the results without overstating survival

Build the evidence table by crossing 11 modeled scenarios with the two endpoint families. Keep all 22 rows, including unsupported combinations. For every row, count distinct real strains with a measured endpoint and the subset with comparable radiation type, spectrum, physical quantity, exposure history and sample conditions. Count synthetic records as zero real observations.

| Example pairing | Evidence status | Interpretation |
|---|---|---|
| Modern Sun UV-B and UV-C observations | Band mismatch | The UV-C classifier provides no direct UV-B evidence. |
| F0V UV-B flux and a matching-band laboratory fluence | Exposure history missing | W/m² and J/m² require a time history to compare. |
| Annual cosmic-ray dose equivalent and an acute absorbed-dose endpoint | Dose convention and duration mismatch | Show the atmospheric trend only. |
| Matched conditions with independent outcome data | Comparable for evaluation | Report sample support and held-out errors for that context. Require separate calibration before claiming a survival probability. |

For each endpoint, show **coverage = comparable measured strains / measured strains**. Show `N/A` for a zero denominator. Record every failed check and a primary reason. If no combination qualifies, show the zero coverage and identify the missing measurements. Never multiply a class probability by an exposure ratio. Neither the physical score nor an organism's class establishes persistence, reproduction, or planetary habitability.

</details>
