"""Render a portable report using the audited rows and charts."""

import base64
from decimal import Decimal

from markdown_it import MarkdownIt

from audit import number


def render(models, mars, summaries, pairs, sources, epochs):
    lookup = {row["scenario_id"]: row for row in models}
    sun = lookup["sun-modern"]
    f = lookup["f0v-modern"]
    incoming = number(f, "incoming") / number(sun, "incoming")
    surface = number(f, "relative_exposure")
    uv = [r for r in models if r["radiation"] == "UV-B"]
    depth = [r for r in models if r["radiation"] == "GCR"]
    uv_rows = "\n".join(
        f"| {r['host']} | {r['epoch']} | {r['incoming']} | {r['surface']} | "
        f"{Decimal(r['shielding_fraction']):.2%} | {number(r, 'relative_exposure'):.4f} |"
        for r in uv
    )
    epoch_rows = "\n".join(
        f"| {r['host']} | {number(r, 'incoming_modern_over_early'):.3f} | "
        f"{number(r, 'surface_modern_over_early'):.3f} | {number(r, 'shielding_change_percentage_points'):+.2f} |"
        for r in epochs
    )
    depth_rows = "\n".join(
        f"| {int(r['column_g_cm2']):,} | {r['surface']} | {number(r, 'relative_exposure'):.2f} |"
        for r in depth
    )
    endpoints = "\n".join(
        f"| {r['endpoint_id']} | {r['measured_strains']} | {r['reported_groups']} | {r['status']} |"
        for r in summaries
    )
    cites = {s["source_id"]: s["url"] for s in sources}
    refs = "\n".join(
        f"- [{s['citation']}]({s['url']}) — {s['location']}." for s in sources
    )
    unique = {}
    for p in pairs:
        key = (p["model_source"], p["endpoint_id"])
        unique.setdefault(key, []).append(p)
    matrix = []
    for (source, endpoint), group in unique.items():
        name = {"RUG": "UV-B", "ATRI": "Cosmic rays"}[source]
        r = group[0]
        matrix.append(
            f"| {name} ({len(group)}) | {endpoint} | {r['comparable_strains']}/{r['measured_strains']} "
            f"| {r['primary_reason']} |"
        )
    matrix_rows = "\n".join(matrix)
    return f"""# Radiation at planetary surfaces

**Above the atmosphere, the modern F0V case receives {incoming:.2f} times as much UV-B as the modern Sun case. At the surface, it receives {surface:.1%} as much.** The modeled atmospheres remove {number(f, "shielding_fraction"):.2%} and {number(sun, "shielding_fraction"):.2%} of incoming UV-B, respectively. Comparing only the incoming flux would reverse the conclusion.

These are published model scenarios. The Mars measurement and the laboratory studies answer separate questions. None of the {len(pairs)} scenario and endpoint pairs supports a direct survival estimate.

## What the laboratory studies establish

| Endpoint | Isolates | Published result format | Decision |
|---|---:|---|---|
{endpoints}

![Measured isolates in the two studies against the roadmap planning minimum](figures/shortfall.png)

*Figure 1. Counts come from [Joux et al., Fig. 1]({cites["JOUX"]}) and [Beblo-Vranesevic et al., Fig. 1 G–L]({cites["MASE"]}). The gray bars extend to the roadmap’s planning minimum of {summaries[0]["planning_minimum"]} strains. Meeting that count alone would say nothing about statistical power.*

The UV-B count covers the marine isolates and excludes the enteric comparator. The ionizing count covers the environmental isolates in the X-ray experiment. Each count represents a single study. These counts describe the published experiments. They do not certify nonpathogenic status or establish matches to sequenced strains.

**Genome composition remains untested for both endpoints.** The UV-B study reports three groups. Collapsing them would change its definitions. The ionizing study reports survival curves without a shared binary division. Neither supports the planned two-class comparison across held-out genera. No genome pairs were verified here. There are no fitted models, fold scores or estimates of improvement over GC fraction and genome length. Blank performance tables convey that no evaluation took place.

[Repar et al.]({cites["REPAR"]}) used species-name matching in assembling their comparison. That cannot verify the phenotype of a particular strain. The [Zenodo collection]({cites["ZEN"]}) describes temperature and pH. Neither those categories nor missing annotations establish radiation sensitivity.

## Two physical comparisons

![UV-B surface irradiance by host and epoch alongside cosmic-ray dose by atmospheric column](figures/exposures.png)

*Figure 2. Each horizontal axis is logarithmic in its own units. Left, [Rugheimer et al., Table A2]({cites["RUG"]}) pairs two atmospheres per host. Right, [Atri et al., Table XV]({cites["ATRI"]}) holds the magnetic moment at Earth’s value. The points are published cases. The connecting lines only pair epochs.*

### Surface UV-B from 280 to 315 nm

| Host | Epoch | Incoming W/m² | Surface W/m² | Shielding | Relative to modern Sun |
|---|---|---:|---:|---:|---:|
{uv_rows}

Shielding equals one minus surface irradiance divided by incoming irradiance. The final column divides surface irradiance by {sun["surface"]} W/m². The early F0V case has the greatest surface irradiance in this selection, and modern M3V has the least. The epochs differ in several atmospheric properties, so the table cannot isolate an ozone effect. The published surface values already include atmospheric attenuation.

### How the two epochs compare

All four hosts receive more incoming UV-B in the modern case, while less reaches the ground. F0V shows the largest proportional decrease at the surface.

| Host | Incoming, modern / early | Surface, modern / early | Shielding change (percentage points) |
|---|---:|---:|---:|
{epoch_rows}

Here “early” means 3.9 billion years ago. Each ratio compares a host to its own early case. The last column subtracts the early shielding percentage from the modern one.

### Galactic cosmic rays at fixed magnetic moment

| Atmospheric column (g/cm²) | Dose (mSv/year) | Relative to full column |
|---:|---:|---:|
{depth_rows}

The thinnest column gives about {number(lookup["gcr-100"], "relative_exposure"):.0f} times the modeled annual dose at 1,036 g/cm². Each ratio uses {lookup["gcr-1036"]["surface"]} mSv/year as its denominator. The preprint’s dose convention applies throughout. There is no assumed link between these columns and the UV host stars.

> **Mars observation** · [Curiosity RAD]({cites["RAD"]}) reported a slowly varying galactic cosmic-ray contribution of about {mars["surface"]} µGy/day ({number(mars, "converted_value"):.3f} mGy/day) during {mars["epoch"]}. This is an absorbed dose rate. The conversion changes the metric prefix only. Mars is excluded from both sets of ratios.

## Which laboratory measurements are comparable?

| Modeled exposure (cases) | Laboratory endpoint | Comparable / measured per case | Primary obstacle |
|---|---|---:|---|
{matrix_rows}

Each denominator counts isolates once within its study. The same isolates recur across scenarios, so adding denominators across cases would inflate the sample. Each zero describes comparability. It gives no information about mortality.

**Worked example.** For modern Sun, the model supplies {sun["surface"]} W/m² over 280–315 nm. Joux et al. define UV-B as 290–320 nm and report responses against lamp fluence in J/m². A common band name cannot establish equivalent spectra. Computing fluence would require an irradiance history, and the model does not describe the liquid sample or its recovery conditions.

The cosmic-ray model supplies a weighted annual dose in mSv. The laboratory work measures absorbed X-ray dose in Gy under anoxic conditions. Radiation quality, exposure history and sample context all differ. Converting the time unit cannot resolve those differences.

The key missing evidence is an independent outcome under the corresponding spectrum, dose convention, exposure history and sample conditions. No physical ratio here estimates persistence, reproduction or habitability.

## Scope and sources

This targeted review covers the sources below. Calculations use the published digits before display rounding. Extra digits in the CSVs reflect arithmetic precision. No uncertainty intervals were inferred. The accompanying evidence.csv lists all failed checks for each pair. The source register gives access dates and reuse notes.

{refs}
"""


def standalone(markdown, out):
    body = MarkdownIt("commonmark", {"html": False}).enable("table").render(markdown)
    for path in (out / "figures").glob("*.png"):
        url = "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode(
            "ascii"
        )
        body = body.replace(f'src="figures/{path.name}"', f'src="{url}"')
    return (
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Radiation at planetary surfaces</title>
<style>
body{margin:0 auto;max-width:960px;padding:3vw 5vw 6vw;color:#193449;font:17px/1.62 system-ui}
h1,h2,h3{line-height:1.16;text-wrap:balance}h1{font-size:clamp(2rem,5vw,3.5rem);letter-spacing:-.04em}
h1+p{font-size:1.25em}h2{margin-top:2em;padding-top:.8em;border-top:2px solid #00796b}
a{color:#00685e;text-underline-offset:.17em}img{width:100%;height:auto}
table{border-collapse:collapse;width:100%;font-size:.94em;font-variant-numeric:tabular-nums}
td,th{padding:.55em .8em;text-align:left;border-bottom:1px solid #dce5ec}
th{background:#16364b;color:white}tr:nth-child(even){background:#f3f7fa}
blockquote{background:#eef8f5;border-left:4px solid #00796b;margin:2em 0;padding:.1em 1.25em}
em{color:#50667b;font-size:.91em}li{margin-bottom:.5em}
@media(max-width:680px){table{display:block;overflow:auto}body{font-size:16px}}
@media print{body{font-size:10pt}table,img,blockquote{break-inside:avoid}h2,h3{break-after:avoid}}
</style><main>"""
        + body
        + "</main></html>\n"
    )
