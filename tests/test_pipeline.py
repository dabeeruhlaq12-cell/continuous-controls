import hashlib
import json

from ccm.cli import main
from ccm.config import Thresholds
from ccm.evaluate import overlaps, score
from ccm.pipeline import run, write


def test_overlap_rule():
    assert overlaps({"payments": ["1", "2"]}, {"payments": ["2"], "invoices": ["9"]})
    assert not overlaps({"payments": ["1"]}, {"invoices": ["1"]})


def test_seeded_year_end_to_end(seeded, tmp_path):
    ds, gt = seeded
    out = run(ds, Thresholds())
    scores = score(out.results, gt)
    for cid, s in scores.items():
        non_evasive = sum(n for d, (h, n) in s.by_difficulty.items() if d != "evasive")
        found = sum(h for d, (h, n) in s.by_difficulty.items() if d != "evasive")
        assert found >= 0.8 * non_evasive, cid
    assert out.ranked[0].risk_score >= out.ranked[-1].risk_score
    write(out, ds, Thresholds(), tmp_path)
    md = (tmp_path / "WORKPAPER.md").read_text()
    for r in out.results:
        assert r.spec.control_id in md
    f = out.ranked[0]
    body = json.loads((tmp_path / "evidence" / f.control_id / f"{f.finding_id}.json").read_text())
    claimed = body.pop("content_sha256")
    assert claimed == hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
    assert body["source"]["dataset_fingerprint"] == ds.fingerprint
    assert body["evidence"] and body["reasoning"]
    assert (tmp_path / "evidence" / f.control_id / f"{f.finding_id}.md").read_text().startswith(f"# {f.finding_id}")


def test_cli_generate_run_evaluate(tmp_path, capsys):
    data, report = tmp_path / "data", tmp_path / "report"
    assert main(["generate", "--seed", "4", "--out", str(data)]) == 0
    assert main(["run", "--data", str(data), "--out", str(report), "--no-anomaly"]) == 0
    assert main(["evaluate", "--data", str(data)]) == 0
    out = capsys.readouterr().out
    assert "Detected by any control" in out
    assert (report / "exceptions.csv").exists()
