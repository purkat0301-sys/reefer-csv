from decimal import Decimal
from pathlib import Path
from reefer_csv.check import audit

EX = Path(__file__).resolve().parents[1] / "examples"


def test_clean():
    findings, _ = audit(EX / "readings-clean.csv")
    assert findings == []


def test_messy():
    findings, _ = audit(EX / "readings.csv")
    codes = {f.code for f in findings}
    assert "out-of-range" in codes
    assert "missing-actual" in codes
    assert "unknown-unit" in codes
    assert "bad-number" in codes
    out = [f for f in findings if f.code == "out-of-range"][0]
    assert out.container == "MSCU1234567"
    assert "6.0" in out.message


def test_tolerance():
    findings, _ = audit(EX / "readings.csv", tolerance=Decimal("10"))
    assert all(f.code != "out-of-range" for f in findings)
