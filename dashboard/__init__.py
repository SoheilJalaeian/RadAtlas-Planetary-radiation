"""Package the reviewed tables and dashboard assets as one offline file."""

import base64
import json
from pathlib import Path

from audit import ROOT, digest

ASSETS = Path(__file__).parent
FILES = ("__init__.py", "index.html", "style.css", "app.js", "horizon.png")


def hashes():
    return {f"dashboard/{name}": digest(ASSETS / name) for name in FILES}


def render(out, config, data, inputs, models, epochs, mars, studies, pairs):
    names = ("scenarios", "epochs", "mars", "endpoints", "evidence")
    csv_paths = [out / f"{name}.csv" for name in names]
    csv_paths.extend(ROOT / "data" / f"{name}.csv" for name in ("sources", "exclusions"))
    payload = {
        "config": config,
        "inputs": inputs,
        "models": models,
        "epochs": epochs,
        "mars": mars,
        "studies": studies,
        "pairs": pairs,
        "sources": data["sources"],
        "exclusions": data["exclusions"],
        "csv": {p.name: p.read_text(encoding="utf-8") for p in csv_paths},
    }
    # No fetch calls or file:// cross-origin dependencies. Keep data out of HTML syntax.
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    hero = base64.b64encode((ASSETS / "horizon.png").read_bytes()).decode("ascii")
    css = (ASSETS / "style.css").read_text(encoding="utf-8")
    script = (ASSETS / "app.js").read_text(encoding="utf-8")
    page = (ASSETS / "index.html").read_text(encoding="utf-8")
    return (
        page.replace("/* STYLE */", css)
        .replace("HORIZON_PNG", hero)
        .replace("/* SCRIPT */", script)
        .replace("AUDIT_JSON", encoded.replace("<", r"\u003c"))
    )
