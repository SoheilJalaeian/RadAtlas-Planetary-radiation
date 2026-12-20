"""Check the portable dashboard against the review and the emitted audit tables."""

import json

import pytest

import audit
import run


@pytest.fixture(scope="module")
def dashboard_run(tmp_path_factory):
    out = tmp_path_factory.mktemp("dashboard")
    log = run.run(audit.ROOT / "config.json", out)
    path = out / "dashboard.html"
    assert log["output_sha256"][path.name] == audit.digest(path)
    html = path.read_text(encoding="utf-8")
    encoded = html.split('<script type="application/json" id="payload">')[1]
    return out, html, json.loads(encoded.split("</script>")[0])


def test_offline_dashboard(dashboard_run):
    out, html, payload = dashboard_run
    assert "data:image/png;base64," in html
    assert "<script src=" not in html and "<link " not in html
    assert "fetch(" not in html and "AUDIT_JSON" not in html
    assert set(payload["csv"]) == {
        "scenarios.csv", "epochs.csv", "mars.csv", "evidence.csv",
        "endpoints.csv", "sources.csv", "exclusions.csv",
    }
    for filename, content in payload["csv"].items():
        base = audit.ROOT / "data" if filename in {"sources.csv", "exclusions.csv"} else out
        assert content.encode("utf-8") == (base / filename).read_bytes()


def test_dashboard_matches_review(dashboard_run):
    _, _, payload = dashboard_run
    config, data, hashes = audit.load(audit.ROOT / "config.json")
    models, mars = audit.calculate(data["scenarios"], config["references"])
    studies = audit.endpoints(config, data["observations"])
    assert payload["config"] == config
    assert payload["inputs"] == hashes
    assert payload["models"] == models
    assert payload["mars"] == mars
    assert payload["epochs"] == audit.compare_epochs(models)
    assert payload["studies"] == studies
    assert payload["pairs"] == audit.evidence(models, studies)
    assert payload["sources"] == data["sources"]
    assert payload["exclusions"] == data["exclusions"]
