# RadAtlas · Planetary radiation and laboratory evidence

RadAtlas compares eight UV-B scenarios and three cosmic-ray scenarios, then checks whether published laboratory measurements apply to each one. **None of the 22 comparisons supports a direct survival estimate.** The [report](REPORT.md) explains why.

![Modeled surface UV-B for four stars across two epochs and cosmic-ray dose at three atmospheric depths](results/figures/exposures.png)

*The modern F0V case receives 2.75 times the modern Sun case’s incoming UV-B. At the surface it receives only 80.7% as much. The cosmic-ray panel uses a separate dose scale. See [Figure 2 and sources](REPORT.md#two-physical-comparisons).*

**Open the dashboard without installing Python.** Download [dashboard.html](results/dashboard.html) from GitHub using **Download raw file** and open the saved file in a browser. The data, charts, references and exports are embedded. Only external links require internet access. A [standalone HTML report](results/REPORT.html) is also available.

The [roadmap](ROADMAP.md) records the completed audit and the limits of the original proposal. Both laboratory endpoints are **descriptive only**. No strain was accepted into a genome benchmark. The package includes no synthetic data, genome downloads or resistance predictor.

## Explore the dashboard

- **Overview** starts with modern F0V. Select a bar or change host and epoch to inspect a case. Switch the chart between surface irradiance, incoming irradiance, shielding and relative exposure. Turn off the log scale to compare bar lengths directly. Choose **View calculations** for the inputs, arithmetic, citation and epoch comparison. Select a cosmic-ray bar for its calculation.
- **Data explorer** includes the model tables, epoch changes, Mars observation and fixed audit parameters. Select a row for its calculation. **Compare cases** lets you choose two scenarios within one model. It shows A divided by B for exposures and A minus B in percentage points for shielding. These browser calculations leave the audit references and CSVs unchanged. The Mars observation stays separate.
- **Evidence** filters all 22 pairs by model and laboratory endpoint. Select a pair for the source measurements and each failed check. The exclusion log explains why some data were withheld.
- **References** lists all eight sources, their locations, reuse notes and the reviewed input checksums. **Export data** provides full tables, configuration and a JSON bundle. The CSV button in Data explorer downloads just the active table.

The Python audit embeds its results in the standalone HTML file at build time. The editable source is in [dashboard/](dashboard/). The [artwork notes](dashboard/ARTWORK.md) document the illustrative background. No chart values are inferred from images.

## Reproduce the analysis

Use PowerShell with Git and CPython 3.14. Clone the private repository with an account that has access, or start in an existing checkout and skip the first two commands. Installation requires package access or a local wheel cache.

```powershell
git clone https://github.com/SoheilJalaeian/RadAtlas-Planetary-radiation.git
Set-Location RadAtlas-Planetary-radiation
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the tests, rebuild the results, and compare an independent output directory with the first run.

```powershell
.\.venv\Scripts\python.exe -m pytest -q --disable-plugin-autoload
.\.venv\Scripts\python.exe run.py --config config.json --mode audit --offline --output results
.\.venv\Scripts\python.exe run.py --config config.json --mode audit --offline --output verification --compare results
```

The audit runs offline using the configuration, data tables, checksum file, Python modules, dashboard assets and dependency list. The tests also read the reference tables in the roadmap. Only audit mode is supported. No random sampling takes place, so the run log records a null seed.

The default run writes [REPORT.md](REPORT.md) in the project root and a local Markdown and HTML report in its output folder. Choose an unused output directory for a fresh check. Existing files with the same output names are replaced. A failed run returns a nonzero status. Treat old outputs as stale after any failure.

## Inputs and review process

- [Sources](data/sources.csv) identifies the paper, table or figure, URL, access date and reuse notes. The numerical entries were manually checked against the sources. The checksums cover the local extracts, not remote publications.
- [Scenarios](data/scenarios.csv) preserves the digits in Rugheimer Table A2 and Atri Table XV and the approximate NASA measurement. Blank fields remain blank where no quantity applies. The observation is identified before any reference division.
- [Observations](data/observations.csv) contains one aggregate per endpoint from a single primary study. The UV-B tally uses the five marine entries in Joux Fig. 1. The ionizing tally uses the six separate panels G–L in Beblo-Vranesevic Fig. 1. These papers were selected for traceable counts and exposure descriptions. This review covers only the cited subsets. No points were estimated from plots.
- [Exclusions](data/exclusions.csv) records the limits of other sources and the reasons for withholding class comparisons. The [assembly manifest](data/manifest.csv) is header-only. No assembly was included or assigned an inferred label.
- [Configuration](config.json) records reference IDs, endpoint decisions and the roadmap's planning thresholds. The thresholds are project design choices. They are not observed values or evidence of statistical power.
- [Input checksums](cache/inputs.json) lock the reviewed files. Missing files and byte changes, including line-ending changes, stop the run. Preserve UTF-8 and LF. Restore the reviewed inputs if validation fails. The software is scoped to these studies and model cases.

## Reading the outputs

| File in results/ | Contents |
|---|---|
| [dashboard.html](results/dashboard.html) | Interactive offline view with embedded data, graphics, calculation details and downloads. |
| [scenarios.csv](results/scenarios.csv) | Eleven modeled exposures. Ratios use modern Sun for UV-B and the full atmospheric column for cosmic rays. Shielding is a fraction. |
| [epochs.csv](results/epochs.csv) | Modern divided by early for each host and the change in shielding in percentage points. |
| [mars.csv](results/mars.csv) | RAD observation in original and converted units. No model ratio. |
| [endpoints.csv](results/endpoints.csv) | Study-level counts, published group definitions, decisions and numerical shortfall from the pilot minimum. |
| [evidence.csv](results/evidence.csv) | All 22 comparisons. The primary reason appears first in the full list of failed checks. |
| [metrics.csv](results/metrics.csv) and [folds.csv](results/folds.csv) | Header-only files. No models were fitted or evaluated. |
| [run.json](results/run.json) | UTC completion time, environment, elapsed computation time, process peak memory and SHA-256 digests. |

The evidence rules in `audit.py` describe four specific model–study pairings. The incompatibilities hold across every isolate within each selected study. Coverage is the comparable count divided by the published subset count, with `N/A` for an empty denominator. Zero coverage does not imply zero survival. The same isolates occur across scenarios and must not be summed.

## Verification record

The project was verified on Windows 11 with CPython 3.14.0 in a fresh virtual environment using [requirements.txt](requirements.txt). The application needs no GPU. The following timings include chart and report generation with a warm font cache. They exclude interpreter startup, dependency installation and source review.

| Run | Elapsed | Peak working set |
|---|---:|---:|
| [Primary](results/run.json) | 0.835 s | 92.63 MiB |
| Fresh comparison (local `verification/run.json`) | 0.927 s | 92.95 MiB |

All 18 tests passed. They check the published rows against the roadmap, reference ratios, epoch ordering, Mars separation, unit and input validation, evidence counts, duplicate prevention, checksum enforcement, empty performance files and independent offline reruns. The dashboard tests check the embedded data against the audit and the downloadable CSVs against the source files. Tests exercise invalid fields on copies of reviewed rows without adding fabricated observations to the analysis.

The final comparison matched all seven CSVs, two PNGs, both reports and the dashboard byte for byte. The run logs are excluded because timings and timestamps vary. Use the same rendering environment for a byte comparison. Font libraries and platform differences may affect images across machines.

The repository includes one set of results for offline viewing. Git ignores the local `verification/` directory. [GitHub Actions](.github/workflows/audit.yml) runs the tests, compares two fresh builds on the same runner and checks the generated CSVs and Markdown report against the committed copies.

## Short walkthrough

Start with the F0V–Sun reversal in [the report](REPORT.md). Compare the published counts with the pilot minimum in Figure 1. Find `sun-modern` and `UV-B` in the evidence table to inspect the band and exposure mismatches. Finish with the final PowerShell command above to verify the full package.
