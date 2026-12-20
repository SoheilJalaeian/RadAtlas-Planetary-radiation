# Radiation at planetary surfaces

**Above the atmosphere, the modern F0V case receives 2.75 times as much UV-B as the modern Sun case. At the surface, it receives 80.7% as much.** The modeled atmospheres remove 97.28% and 90.75% of incoming UV-B, respectively. Comparing only the incoming flux would reverse the conclusion.

These are published model scenarios. The Mars measurement and the laboratory studies answer separate questions. None of the 22 scenario and endpoint pairs supports a direct survival estimate.

## What the laboratory studies establish

| Endpoint | Isolates | Published result format | Decision |
|---|---:|---|---|
| UV-B | 5 | Sensitive 2 / intermediate 2 / resistant 1 | Descriptive only |
| Ionizing | 6 | Survival curves without a common binary classification | Descriptive only |

![Measured isolates in the two studies against the roadmap planning minimum](results/figures/shortfall.png)

*Figure 1. Counts come from [Joux et al., Fig. 1](https://journals.asm.org/doi/10.1128/AEM.65.9.3820-3827.1999) and [Beblo-Vranesevic et al., Fig. 1 G–L](https://pmc.ncbi.nlm.nih.gov/articles/PMC5939664/). The gray bars extend to the roadmap’s planning minimum of 30 strains. Meeting that count alone would say nothing about statistical power.*

The UV-B count covers the marine isolates and excludes the enteric comparator. The ionizing count covers the environmental isolates in the X-ray experiment. Each count represents a single study. These counts describe the published experiments. They do not certify nonpathogenic status or establish matches to sequenced strains.

**Genome composition remains untested for both endpoints.** The UV-B study reports three groups. Collapsing them would change its definitions. The ionizing study reports survival curves without a shared binary division. Neither supports the planned two-class comparison across held-out genera. No genome pairs were verified here. There are no fitted models, fold scores or estimates of improvement over GC fraction and genome length. Blank performance tables convey that no evaluation took place.

[Repar et al.](https://academic.oup.com/genetics/article/205/4/1677/6066445) used species-name matching in assembling their comparison. That cannot verify the phenotype of a particular strain. The [Zenodo collection](https://zenodo.org/records/17148767) describes temperature and pH. Neither those categories nor missing annotations establish radiation sensitivity.

## Two physical comparisons

![UV-B surface irradiance by host and epoch alongside cosmic-ray dose by atmospheric column](results/figures/exposures.png)

*Figure 2. Each horizontal axis is logarithmic in its own units. Left, [Rugheimer et al., Table A2](https://arxiv.org/pdf/1506.07200v1#page=10) pairs two atmospheres per host. Right, [Atri et al., Table XV](https://arxiv.org/pdf/1307.4704v2#page=20) holds the magnetic moment at Earth’s value. The points are published cases. The connecting lines only pair epochs.*

### Surface UV-B from 280 to 315 nm

| Host | Epoch | Incoming W/m² | Surface W/m² | Shielding | Relative to modern Sun |
|---|---|---:|---:|---:|---:|
| F0V | 3.9 Ga | 18.0 | 10.3 | 42.78% | 12.9073 |
| F0V | Modern | 23.7 | 0.644 | 97.28% | 0.8070 |
| Sun | 3.9 Ga | 5.77 | 3.41 | 40.90% | 4.2732 |
| Sun | Modern | 8.63 | 0.798 | 90.75% | 1.0000 |
| K2V | 3.9 Ga | 2.00 | 1.19 | 40.50% | 1.4912 |
| K2V | Modern | 2.63 | 0.404 | 84.64% | 0.5063 |
| M3V | 3.9 Ga | 0.0737 | 0.0422 | 42.74% | 0.0529 |
| M3V | Modern | 0.0970 | 0.0120 | 87.63% | 0.0150 |

Shielding equals one minus surface irradiance divided by incoming irradiance. The final column divides surface irradiance by 0.798 W/m². The early F0V case has the greatest surface irradiance in this selection, and modern M3V has the least. The epochs differ in several atmospheric properties, so the table cannot isolate an ozone effect. The published surface values already include atmospheric attenuation.

### How the two epochs compare

All four hosts receive more incoming UV-B in the modern case, while less reaches the ground. F0V shows the largest proportional decrease at the surface.

| Host | Incoming, modern / early | Surface, modern / early | Shielding change (percentage points) |
|---|---:|---:|---:|
| F0V | 1.317 | 0.063 | +54.50 |
| Sun | 1.496 | 0.234 | +49.85 |
| K2V | 1.315 | 0.339 | +44.14 |
| M3V | 1.316 | 0.284 | +44.89 |

Here “early” means 3.9 billion years ago. Each ratio compares a host to its own early case. The last column subtracts the early shielding percentage from the modern one.

### Galactic cosmic rays at fixed magnetic moment

| Atmospheric column (g/cm²) | Dose (mSv/year) | Relative to full column |
|---:|---:|---:|
| 100 | 171.46 | 504.29 |
| 500 | 8.70 | 25.59 |
| 1,036 | 0.34 | 1.00 |

The thinnest column gives about 504 times the modeled annual dose at 1,036 g/cm². Each ratio uses 0.34 mSv/year as its denominator. The preprint’s dose convention applies throughout. There is no assumed link between these columns and the UV host stars.

> **Mars observation** · [Curiosity RAD](https://science.nasa.gov/resource/radiation-measurements-on-mars/) reported a slowly varying galactic cosmic-ray contribution of about 210 µGy/day (0.210 mGy/day) during Aug 2012–Jun 2013. This is an absorbed dose rate. The conversion changes the metric prefix only. Mars is excluded from both sets of ratios.

## Which laboratory measurements are comparable?

| Modeled exposure (cases) | Laboratory endpoint | Comparable / measured per case | Primary obstacle |
|---|---|---:|---|
| UV-B (8) | UV-B | 0/5 | UV-B band definitions differ |
| UV-B (8) | Ionizing | 0/6 | Radiation family differs |
| Cosmic rays (3) | UV-B | 0/5 | Radiation family differs |
| Cosmic rays (3) | Ionizing | 0/6 | Dose convention differs |

Each denominator counts isolates once within its study. The same isolates recur across scenarios, so adding denominators across cases would inflate the sample. Each zero describes comparability. It gives no information about mortality.

**Worked example.** For modern Sun, the model supplies 0.798 W/m² over 280–315 nm. Joux et al. define UV-B as 290–320 nm and report responses against lamp fluence in J/m². A common band name cannot establish equivalent spectra. Computing fluence would require an irradiance history, and the model does not describe the liquid sample or its recovery conditions.

The cosmic-ray model supplies a weighted annual dose in mSv. The laboratory work measures absorbed X-ray dose in Gy under anoxic conditions. Radiation quality, exposure history and sample context all differ. Converting the time unit cannot resolve those differences.

The key missing evidence is an independent outcome under the corresponding spectrum, dose convention, exposure history and sample conditions. No physical ratio here estimates persistence, reproduction or habitability.

## Scope and sources

This targeted review covers the sources below. Calculations use the published digits before display rounding. Extra digits in the CSVs reflect arithmetic precision. No uncertainty intervals were inferred. The accompanying evidence.csv lists all failed checks for each pair. The source register gives access dates and reuse notes.

- [Rugheimer et al. (2015) ApJ 806 137](https://arxiv.org/pdf/1506.07200v1#page=10) — arXiv 1506.07200v1 p. 10 Table A2.
- [Atri et al. (2013) Galactic cosmic ray induced radiation dose on terrestrial exoplanets](https://arxiv.org/pdf/1307.4704v2#page=20) — arXiv 1307.4704v2 p. 20 Table XV at 100% magnetic moment.
- [NASA/JPL-Caltech/SwRI (2013) Radiation Measurements on Mars](https://science.nasa.gov/resource/radiation-measurements-on-mars/) — Curiosity RAD graph description for August 2012 to June 2013.
- [Joux et al. (1999) Appl Environ Microbiol 65 3820–3827](https://journals.asm.org/doi/10.1128/AEM.65.9.3820-3827.1999) — Introduction and UV-B irradiation methods and Fig. 1 with associated results.
- [Beblo-Vranesevic et al. (2018) FEMS Microbiol Lett 365 fny044](https://pmc.ncbi.nlm.nih.gov/articles/PMC5939664/) — Methods and Fig. 1 panels G–L.
- [Repar et al. (2017) Genetics 205 1677](https://academic.oup.com/genetics/article/205/4/1677/6066445) — Methods on data set assembly and Table 1.
- [Safari et al. (2025) Zenodo record 17148767](https://zenodo.org/records/17148767) — Dataset description version 1.0.0.
- [NCBI Datasets](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/data-reports/genome-assembly/) — Genome assembly report schema.
