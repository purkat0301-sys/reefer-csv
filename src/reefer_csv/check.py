"""Check reefer set-point against recorded temperature readings."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

ALIASES = {
    "id": ("container", "container_id", "shipment", "booking", "id", "reefer"),
    "setpoint": ("setpoint", "set_point", "set_temp", "set", "target"),
    "actual": ("actual", "temp", "temperature", "reading", "measured"),
    "unit": ("unit", "temp_unit", "uom"),
}


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    container: str
    message: str

    def line(self) -> str:
        who = self.container or "list"
        return f"{who}: {self.level}: {self.code}: {self.message}"


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...], explicit: str | None = None) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    if explicit:
        if explicit in headers:
            return explicit
        return lower.get(explicit.lower().replace(" ", "_"))
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def _dec(s: str | None) -> Decimal | None:
    if s is None:
        return None
    t = str(s).strip().replace(" ", "").replace(",", "")
    if t == "":
        return None
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"not a number: {s!r}") from None


def audit(
    path: Path,
    *,
    tolerance: Decimal = Decimal("1.0"),
    setpoint_col: str | None = None,
    actual_col: str | None = None,
) -> tuple[list[Finding], dict]:
    if tolerance < 0:
        raise ValueError("tolerance must be zero or positive")
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        headers = list(reader.fieldnames)
        c_id = _col(headers, ALIASES["id"])
        c_set = _col(headers, ALIASES["setpoint"], setpoint_col)
        c_act = _col(headers, ALIASES["actual"], actual_col)
        c_unit = _col(headers, ALIASES["unit"])
        if c_set is None or c_act is None:
            raise ValueError(f"{path}: need setpoint and actual (or temp) columns")
        findings: list[Finding] = []
        rows = 0
        for i, rec in enumerate(reader, start=1):
            rows += 1
            cid = ((rec.get(c_id) or "").strip() if c_id else "") or f"row {i}"
            unit = (rec.get(c_unit) or "").strip() if c_unit else ""
            if unit and unit.upper() not in {"C", "CELSIUS", "DEGC", "DEG_C", "°C"}:
                findings.append(
                    Finding("error", "unknown-unit", cid, f"row {i}: {unit!r} is not Celsius (Fahrenheit is not converted in 0.1.0)")
                )
                continue
            try:
                setpoint = _dec(rec.get(c_set))
                actual = _dec(rec.get(c_act))
            except ValueError as e:
                findings.append(Finding("error", "bad-number", cid, f"row {i}: {e}"))
                continue
            if setpoint is None:
                findings.append(Finding("error", "missing-setpoint", cid, f"row {i}: set-point is empty"))
            if actual is None:
                findings.append(Finding("error", "missing-actual", cid, f"row {i}: temperature is empty"))
                continue
            if setpoint is None:
                continue
            delta = abs(actual - setpoint)
            if delta > tolerance:
                findings.append(
                    Finding(
                        "error",
                        "out-of-range",
                        cid,
                        f"row {i}: reading {actual} C is {delta} C from set-point {setpoint} C (tolerance {tolerance} C)",
                    )
                )
        summary = {
            "rows": rows,
            "errors": sum(1 for f in findings if f.level == "error"),
            "warnings": sum(1 for f in findings if f.level == "warning"),
        }
        return findings, summary
