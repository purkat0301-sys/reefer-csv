"""Command line for reefer-csv."""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from . import __version__
from .check import audit


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="reefer-csv",
        description="Check reefer set-point against recorded temperature readings.",
    )
    p.add_argument("--version", action="version", version=f"reefer-csv {__version__}")
    p.add_argument("file")
    p.add_argument("--tolerance", default="1.0", help="allowed difference in Celsius (default 1.0)")
    p.add_argument("--setpoint-col")
    p.add_argument("--actual-col")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    try:
        findings, summary = audit(
            Path(a.file),
            tolerance=Decimal(a.tolerance),
            setpoint_col=a.setpoint_col,
            actual_col=a.actual_col,
        )
    except (OSError, ValueError, UnicodeDecodeError, InvalidOperation) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.format == "json":
        json.dump({"summary": summary, "findings": [f.__dict__ for f in findings]}, sys.stdout, indent=2, default=str)
        sys.stdout.write("\n")
    else:
        print(f"{summary['rows']} row(s): {summary['errors']} error(s), {summary['warnings']} warning(s)")
        for f in findings:
            print(f"  {f.line()}")
    errors = any(f.level == "error" for f in findings)
    warnings = any(f.level == "warning" for f in findings)
    if errors or (a.strict and warnings):
        return 1
    return 0
