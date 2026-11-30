# Changelog

## 0.1.0 - 2026-12-01

- Check reefer set-point against recorded temperature readings in Celsius, within `--tolerance` (default 1.0 C).
- Flag a non-Celsius unit rather than convert it. `--format json`.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
