"""Validate the fixed literature extract and calculate independent exposure ratios."""

import csv
import hashlib
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLES = ("sources", "observations", "manifest", "exclusions", "scenarios")
REFERENCES = {"UV-B": "sun-modern", "GCR": "gcr-1036"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_table(path):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(
            reader.fieldnames
        ):
            raise ValueError(f"Invalid header in {path}")
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f"Invalid field count in {path}")
        return rows


def load(config_path, root=ROOT):
    paths = {"config.json": config_path}
    paths.update({f"data/{name}.csv": root / "data" / f"{name}.csv" for name in TABLES})
    lock = root / "cache/inputs.json"
    missing = [str(p) for p in [lock, *paths.values()] if not p.is_file()]
    if missing:
        raise ValueError("Missing required input(s) " + ", ".join(missing))
    expected = json.loads(lock.read_text(encoding="utf-8"))
    hashes = {name: digest(p) for name, p in paths.items()}
    if hashes != expected:
        changed = [
            k
            for k in hashes.keys() | expected.keys()
            if hashes.get(k) != expected.get(k)
        ]
        raise ValueError("Unverified input(s) " + ", ".join(sorted(changed)))
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    data = {name: read_table(paths[f"data/{name}.csv"]) for name in TABLES}
    if cfg["synthetic_data"] is not False or cfg["references"] != REFERENCES:
        raise ValueError("Only the reviewed real-data audit is supported")
    if data["manifest"]:
        raise ValueError("This audit accepts aggregate evidence only")
    sources = {s["source_id"] for s in data["sources"]}
    if len(sources) != len(data["sources"]):
        raise ValueError("Duplicate source")
    for name in ("observations", "scenarios", "exclusions"):
        if any(r["source_id"] not in sources for r in data[name]):
            raise ValueError(f"Missing provenance in {name}")
    return cfg, data, hashes


def number(row, key):
    try:
        value = Decimal(row[key])
    except (InvalidOperation, TypeError, KeyError):
        raise ValueError(f"Missing or invalid {key}") from None
    if not value.is_finite() or value < 0:
        raise ValueError(f"Invalid {key}")
    return value


def validate(row):
    case = row["scenario_id"]
    surface = number(row, "surface")
    if row["radiation"] == "UV-B":
        expected = ("model", "RUG", "W/m²", "280–315 nm", "Earth analog")
        incoming = number(row, "incoming")
        if (
            incoming <= 0
            or surface > incoming
            or row["column_g_cm2"]
            or row["moment_pct_earth"]
        ):
            raise ValueError(f"Invalid UV-B flux or context for {case}")
        epoch = {"3.9 Ga": "early", "Modern": "modern"}.get(row["epoch"])
        if not epoch or case != f"{row['host'].lower()}-{epoch}":
            raise ValueError(f"Host or epoch mismatch for {case}")
    elif row["radiation"] == "GCR" and not row["incoming"]:
        if case == "mars-rad":
            expected = ("observation", "RAD", "µGy/day", "", "Mars")
            if row["column_g_cm2"] or row["moment_pct_earth"]:
                raise ValueError(
                    "Model assumptions cannot be added to the Mars annotation"
                )
        else:
            expected = ("model", "ATRI", "mSv/year", "", "Earth composition")
            if (
                case != "gcr-" + row["column_g_cm2"]
                or row["moment_pct_earth"] != "100"
                or row["host"]
                or row["epoch"]
            ):
                raise ValueError(f"Invalid cosmic-ray model context for {case}")
    else:
        raise ValueError(f"Unknown case or unexpected incoming value for {case}")
    keys = ("evidence_type", "source_id", "unit", "band", "atmosphere")
    if tuple(row[k] for k in keys) != expected:
        raise ValueError(f"Inconsistent source, unit, band or atmosphere for {case}")


def calculate(rows, references):
    expected = {
        f"{h}-{e}" for h in ("f0v", "sun", "k2v", "m3v") for e in ("early", "modern")
    }
    expected.update(("gcr-100", "gcr-500", "gcr-1036", "mars-rad"))
    by_id = {r["scenario_id"]: r for r in rows}
    if len(rows) != len(expected) or set(by_id) != expected or references != REFERENCES:
        raise ValueError("Missing, duplicate or unexpected case or reference")
    for row in rows:
        validate(row)
    models = []
    for row in rows:
        if row["evidence_type"] != "model":
            continue
        reference = references[row["radiation"]]
        denominator = number(by_id[reference], "surface")
        if not denominator:
            raise ValueError("Reference must be positive")
        surface = number(row, "surface")
        shield = ""
        if row["radiation"] == "UV-B":
            shield = str(1 - surface / number(row, "incoming"))
        models.append(
            dict(
                row,
                reference_id=reference,
                relative_exposure=str(surface / denominator),
                shielding_fraction=shield,
            )
        )
    rad = by_id["mars-rad"]
    mars = dict(
        rad,
        converted_value=str(number(rad, "surface") / 1000),
        converted_unit="mGy/day",
        precision="approximate",
    )
    return models, mars


def compare_epochs(models):
    """Pair each star with itself. Hold no atmospheric constituent fixed."""
    uv = {(r["host"], r["epoch"]): r for r in models if r["radiation"] == "UV-B"}
    rows = []
    for (host, epoch), modern in uv.items():
        if epoch != "Modern":
            continue
        early = uv[host, "3.9 Ga"]
        rows.append(
            {
                "host": host,
                "source_id": modern["source_id"],
                "incoming_modern_over_early": str(
                    number(modern, "incoming") / number(early, "incoming")
                ),
                "surface_modern_over_early": str(
                    number(modern, "surface") / number(early, "surface")
                ),
                "shielding_change_percentage_points": str(
                    100
                    * (
                        number(modern, "shielding_fraction")
                        - number(early, "shielding_fraction")
                    )
                ),
            }
        )
    return rows


def endpoints(cfg, observations):
    decisions = cfg["endpoint_decisions"]
    index = {row["endpoint_id"]: row for row in observations}
    if len(index) != len(observations) or set(index) != set(decisions):
        raise ValueError(
            "Require one reviewed study per endpoint to avoid double counting"
        )
    output = []
    for name, decision in decisions.items():
        row = index[name]
        n = int(row["measured_strains"])
        minimum = cfg["pilot_requirements_from_roadmap"]["min_strains"]
        if (
            row["source_id"] != decision["source"]
            or decision["status"] != "Descriptive only"
        ):
            raise ValueError("Unreviewed study or unsupported endpoint decision")
        if not 0 < n < minimum:
            raise ValueError("Count inconsistent with reviewed study and decision")
        output.append(
            dict(
                row,
                status=decision["status"],
                study_count=1,
                verified_genome_pairs=0,
                planning_minimum=minimum,
                count_shortfall=minimum - n,
                reason="Below planning minimum and no common binary labels",
            )
        )
    return output


def coverage(comparable, measured):
    if not 0 <= comparable <= measured:
        raise ValueError("Invalid coverage counts")
    return str(Decimal(comparable) / measured) if measured else "N/A"


def evidence(models, summaries):
    # These are judgments about the specific papers, not universal matching rules.
    reasons = {
        ("RUG", "JOUX"): (
            "UV-B band definitions differ",
            "Lamp and stellar spectra differ",
            "Irradiance versus fluence",
            "No matching exposure history",
            "Liquid sample conditions unspecified in surface model",
        ),
        ("ATRI", "MASE"): (
            "Dose convention differs",
            "GCR secondaries versus X-rays",
            "Annual equivalent versus acute absorbed dose",
            "No matching exposure history",
            "Anoxic liquid conditions unspecified in model",
        ),
        ("RUG", "MASE"): (
            "Radiation family differs",
            "Stellar UV-B versus X-rays",
            "Irradiance versus absorbed dose",
            "No matching exposure history",
            "Anoxic liquid conditions unspecified in model",
        ),
        ("ATRI", "JOUX"): (
            "Radiation family differs",
            "GCR secondaries versus UV-B lamp",
            "Annual dose equivalent versus fluence",
            "No matching exposure history",
            "Liquid sample conditions unspecified in surface model",
        ),
    }
    result = []
    for model in models:
        for study in summaries:
            checks = reasons[model["source_id"], study["source_id"]]
            n = int(study["measured_strains"])
            # Every strain in each paper shares the listed incompatible exposure context.
            if not checks:
                raise ValueError("Missing assessment")
            result.append(
                {
                    "scenario_id": model["scenario_id"],
                    "endpoint_id": study["endpoint_id"],
                    "model_source": model["source_id"],
                    "study_source": study["source_id"],
                    "data_mode": study["status"],
                    "measured_strains": n,
                    "comparable_strains": 0,
                    "coverage": coverage(0, n),
                    "status": "Incompatible",
                    "primary_reason": checks[0],
                    "failed_checks": " | ".join(checks),
                    "permitted_conclusion": "Compare physical exposures within this model only",
                }
            )
    return result
