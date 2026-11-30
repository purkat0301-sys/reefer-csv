> **Need to see whether a reefer reading has drifted from the set-point, before the box is delivered? Start here.**
> reefer-csv reads a set-point and a recorded temperature, and flags a reading that is further away than `--tolerance` (1.0 C by default). It is a file check, not a data logger.

<div align="center">

# reefer-csv

**Has this reefer reading drifted from the set-point?**

[![CI](https://github.com/purkat0301-sys/reefer-csv/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/reefer-csv/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="reefer-csv reporting a reading 6 C from a minus 18 set-point, an empty reading, a Fahrenheit unit and a non-numeric temperature" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A cold-chain extract can still carry a -12 C reading against a -18 C set-point, or a blank cell where the logger failed. reefer-csv is a local check on that CSV.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/reefer-csv

reefer-csv readings.csv
reefer-csv readings.csv --tolerance 1.0
```

Default columns (with aliases): `setpoint` / `set_point` / `set_temp`, `temp` / `actual` / `reading`, optional `container` / `shipment`, optional `unit`. Temperatures are Celsius. A unit of F (or anything other than C / Celsius) is flagged; Fahrenheit is not converted in 0.1.0.

## What it checks

| Code | Meaning |
|---|---|
| `out-of-range` | The absolute difference between the reading and the set-point is greater than `--tolerance` (default 1.0 C) |
| `missing-setpoint`, `missing-actual`, `bad-number` | A required cell is empty or not a number |
| `unknown-unit` | The unit is present and is not Celsius |

A reading exactly `--tolerance` away from the set-point is clean.

Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/reefer-csv
- run: reefer-csv readings.csv --tolerance 1.0
```

## Limitations

- Only Celsius is accepted in 0.1.0. Fahrenheit is not converted.
- This is not a logger, a probe calibration, or a carrier liability rule. The tolerance is yours to set.
- Tested on made-up files, not on a live reefer extract.

## Compared with other options

A GitHub search on 2026-12-01 found no dedicated reefer set-point CSV linter. Related: [eta-csv](https://github.com/purkat0301-sys/eta-csv), [lot-csv](https://github.com/purkat0301-sys/lot-csv), [pack-csv](https://github.com/purkat0301-sys/pack-csv).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
