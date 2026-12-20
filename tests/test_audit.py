"""Check published inputs, derived values, exclusions and offline reproducibility."""

import json
import shutil
from decimal import Decimal
from itertools import product

import pytest

import audit
import run


@pytest.fixture
def source():
    return audit.load(audit.ROOT / "config.json")


@pytest.fixture
def cases(source):
    cfg, data, _ = source
    return audit.calculate(data["scenarios"], cfg["references"])


def test_roadmap_tables(cases):
    models, _ = cases
    roadmap = (audit.ROOT / "ROADMAP.md").read_text(encoding="utf-8")
    for row in models:
        ratio = Decimal(row["relative_exposure"])
        if row["radiation"] == "UV-B":
            epoch = {"Modern": "Modern", "3.9 Ga": "3.9 billion years ago"}[
                row["epoch"]
            ]
            fields = [
                row["host"],
                epoch,
                row["incoming"],
                row["surface"],
                f"{Decimal(row['shielding_fraction']):.2%}",
                f"{ratio:.4f}",
            ]
        else:
            fields = [f"{int(row['column_g_cm2']):,}", row["surface"], f"{ratio:.2f}"]
            assert not row["shielding_fraction"] and not row["incoming"]
            assert row["moment_pct_earth"] == "100"
        assert "| " + " | ".join(fields) + " |" in roadmap


def test_reference_and_reversal(cases):
    models, _ = cases
    index = {r["scenario_id"]: r for r in models}
    assert index["sun-modern"]["relative_exposure"] == "1"
    assert index["gcr-1036"]["relative_exposure"] == "1"
    f = index["f0v-modern"]
    assert Decimal(f["relative_exposure"]) == Decimal("0.644") / Decimal("0.798")
    assert Decimal(f["incoming"]) > Decimal(index["sun-modern"]["incoming"])
    assert Decimal(f["surface"]) < Decimal(index["sun-modern"]["surface"])


def test_epoch_comparison(cases):
    rows = audit.compare_epochs(cases[0])
    assert len(rows) == 4
    assert all(
        Decimal(r["surface_modern_over_early"])
        < 1
        < Decimal(r["incoming_modern_over_early"])
        for r in rows
    )
    assert (
        min(rows, key=lambda r: Decimal(r["surface_modern_over_early"]))["host"]
        == "F0V"
    )


def test_mars_is_separate(cases):
    models, rad = cases
    assert len(models) == 11 and all(r["evidence_type"] == "model" for r in models)
    assert rad["evidence_type"] == "observation"
    assert rad["surface"] == "210" and rad["unit"] == "µGy/day"
    assert Decimal(rad["converted_value"]) == Decimal("0.210")
    assert rad["converted_unit"] == "mGy/day" and "relative_exposure" not in rad


@pytest.mark.parametrize(
    "field", ["incoming", "surface", "band", "unit", "host", "source_id"]
)
def test_missing_required_uv_field_rejected(source, field):
    row = source[1]["scenarios"][0].copy()
    row[field] = ""
    with pytest.raises(ValueError):
        audit.validate(row)


def test_invalid_values_are_rejected_before_calculation(source):
    rows = source[1]["scenarios"]
    uv, depth, mars = rows[0], rows[-2], rows[-1]
    for row in (
        dict(uv, incoming="0"),
        dict(uv, surface="-" + uv["surface"]),
        dict(uv, unit=depth["unit"]),
        dict(uv, band="UV-C"),
        dict(uv, surface="NaN"),
        dict(depth, moment_pct_earth=""),
        dict(mars, unit=depth["unit"]),
    ):
        with pytest.raises(ValueError):
            audit.validate(row)


def test_duplicate_or_missing_case(source):
    cfg, data, _ = source
    rows = data["scenarios"]
    for invalid in [rows[:-1], rows + rows[:1], rows[1:] + rows[-1:]]:
        with pytest.raises(ValueError):
            audit.calculate(invalid, cfg["references"])


def test_descriptive_evidence(source, cases):
    cfg, data, _ = source
    summaries = audit.endpoints(cfg, data["observations"])
    assert not data["manifest"]
    assert all(
        s["status"] == "Descriptive only" and not s["verified_genome_pairs"]
        for s in summaries
    )
    expected = {"UV-B": 5, "Ionizing": 6}
    pairs = audit.evidence(cases[0], summaries)
    assert len(pairs) == 22
    assert {(r["scenario_id"], r["endpoint_id"]) for r in pairs} == set(
        product([r["scenario_id"] for r in cases[0]], expected)
    )
    for row in pairs:
        assert row["measured_strains"] == expected[row["endpoint_id"]]
        assert row["comparable_strains"] == 0 and row["coverage"] == "0"
        assert row["primary_reason"] in row["failed_checks"]
    assert audit.coverage(0, 0) == "N/A"
    with pytest.raises(ValueError):
        audit.coverage(expected["Ionizing"], expected["UV-B"])


def test_repeated_study_is_not_counted_twice(source):
    cfg, data, _ = source
    with pytest.raises(ValueError):
        audit.endpoints(cfg, data["observations"] * 2)


def test_unreviewed_inputs_blocked(tmp_path):
    root = audit.ROOT
    shutil.copytree(root / "data", tmp_path / "data")
    (tmp_path / "cache").mkdir()
    shutil.copyfile(root / "cache/inputs.json", tmp_path / "cache/inputs.json")
    config_path = tmp_path / "config.json"
    with pytest.raises(ValueError, match="Missing required input"):
        audit.load(config_path, tmp_path)
    cfg = json.loads((root / "config.json").read_text())
    cfg["synthetic_data"] = True
    config_path.write_text(json.dumps(cfg))
    with pytest.raises(ValueError, match="Unverified input"):
        audit.load(config_path, tmp_path)
    shutil.copyfile(root / "config.json", config_path)
    path = tmp_path / "data/observations.csv"
    path.write_bytes(path.read_bytes() * 2)
    with pytest.raises(ValueError, match="Unverified input"):
        audit.load(config_path, tmp_path)


def test_fresh_offline_runs(tmp_path):
    config = audit.ROOT / "config.json"
    a, b = tmp_path / "results", tmp_path / "verification"
    first = run.run(config, a)
    second = run.run(config, b, a)
    assert second["verification"] and first["output_sha256"] == second["output_sha256"]
    assert not audit.read_table(a / "metrics.csv") and not audit.read_table(
        a / "folds.csv"
    )
    html = (b / "REPORT.html").read_text(encoding="utf-8")
    assert html.count("data:image/png;base64,") == 2
    assert html.count("<table>") == 5
    with pytest.raises(ValueError):
        run.verify(b, b)
    (b / "mars.csv").write_bytes((a / "scenarios.csv").read_bytes())
    with pytest.raises(ValueError, match="mars.csv"):
        run.verify(b, a)
