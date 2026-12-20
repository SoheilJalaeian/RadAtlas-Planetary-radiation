"""Single offline entry point for the fixed literature audit."""

import argparse
import csv
import json
import platform
import sys
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import dashboard
from audit import ROOT, calculate, compare_epochs, digest, endpoints, evidence, load

OUTPUTS = (
    "scenarios.csv",
    "epochs.csv",
    "mars.csv",
    "endpoints.csv",
    "evidence.csv",
    "metrics.csv",
    "folds.csv",
    "figures/shortfall.png",
    "figures/exposures.png",
    "REPORT.md",
    "REPORT.html",
    "dashboard.html",
)


def write_csv(path, rows, fields=None):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=fields or list(rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    path.write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def peak_mib():
    if sys.platform == "win32":
        import psutil

        return psutil.Process().memory_info().peak_wset / (1024**2)
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (
        1024 ** (2 if sys.platform == "darwin" else 1)
    )


def verify(out, reference):
    if reference.resolve() == out.resolve():
        raise ValueError("Verification requires a different directory")
    changed = [
        name
        for name in OUTPUTS
        if not (reference / name).is_file()
        or digest(out / name) != digest(reference / name)
    ]
    if changed:
        raise ValueError("Reproduction mismatch in " + ", ".join(changed))
    return "All deterministic outputs match byte for byte"


def run(config, out, compare=None):
    start = perf_counter()
    cfg, data, hashes = load(config)
    models, mars = calculate(data["scenarios"], cfg["references"])
    epochs = compare_epochs(models)
    summaries = endpoints(cfg, data["observations"])
    pairs = evidence(models, summaries)
    if (
        len({(p["scenario_id"], p["endpoint_id"]) for p in pairs}) != 22
        or len(pairs) != 22
    ):
        raise ValueError("Incomplete evidence table")
    if out.resolve() in (ROOT, ROOT / "data", ROOT / "cache"):
        raise ValueError("Choose a separate output directory")
    if compare and compare.resolve() == out.resolve():
        raise ValueError("Verification requires a different directory")
    import figures
    import report

    (out / "figures").mkdir(parents=True, exist_ok=True)
    write_csv(out / "epochs.csv", epochs)
    for name, rows in (
        ("scenarios", models),
        ("mars", [mars]),
        ("endpoints", summaries),
        ("evidence", pairs),
    ):
        write_csv(out / f"{name}.csv", rows)
    write_csv(
        out / "metrics.csv",
        [],
        ["endpoint_id", "model", "balanced_accuracy", "macro_f1"],
    )
    write_csv(out / "folds.csv", [], ["endpoint_id", "fold", "strain_id"])
    figures.shortfall(summaries, out / "figures/shortfall.png")
    figures.exposures(models, out / "figures/exposures.png")
    md = report.render(models, mars, summaries, pairs, data["sources"], epochs)
    (out / "REPORT.md").write_text(md, encoding="utf-8", newline="\n")
    (out / "REPORT.html").write_text(
        report.standalone(md, out), encoding="utf-8", newline="\n"
    )
    (out / "dashboard.html").write_text(
        dashboard.render(out, cfg, data, hashes, models, epochs, mars, summaries, pairs),
        encoding="utf-8",
        newline="\n",
    )
    if out.resolve() == ROOT / "results":
        (ROOT / "REPORT.md").write_text(
            md.replace("](figures/", "](results/figures/"),
            encoding="utf-8",
            newline="\n",
        )
    check = verify(out, compare) if compare else None
    packages = [
        line.split("==")[0]
        for line in (ROOT / "requirements.txt").read_text().splitlines()
        if line
    ]
    log = {
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "audit",
        "offline": True,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": {p: version(p) for p in packages},
        "seed": None,
        "input_sha256": hashes,
        "output_sha256": {p: digest(out / p) for p in OUTPUTS},
        "code_sha256": {
            **{p.name: digest(p) for p in sorted(ROOT.glob("*.py"))},
            **dashboard.hashes(),
        },
        "verification": check,
        "model_cases": len(models),
        "evidence_pairs": len(pairs),
        "peak_memory_mib": round(peak_mib(), 2),
        "elapsed_seconds": round(perf_counter() - start, 3),
    }
    write_json(out / "run.json", log)
    return log


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["audit"], default="audit")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument(
        "--offline", action="store_true", help="Explicit offline mode (always enabled)"
    )
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    parser.add_argument(
        "--compare", type=Path, help="Check all deterministic files against another run"
    )
    args = parser.parse_args()
    try:
        log = run(args.config, args.output, args.compare)
    except (ValueError, OSError, ImportError) as exc:
        parser.error(str(exc))
    print(
        f"{log['model_cases']} model cases, {log['evidence_pairs']} pairs. "
        f"{log['elapsed_seconds']} s, {log['peak_memory_mib']} MiB peak."
    )
    if log["verification"]:
        print(log["verification"])


if __name__ == "__main__":
    main()
