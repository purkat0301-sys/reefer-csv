# How reefer-csv was checked

The check is ordinary subtraction of Celsius values, recomputed with `Decimal`.

- `examples/readings-clean.csv` has a -18.0 C set-point with readings of -18.0 and -17.5 (within 1.0 C). CI requires a clean report.
- `examples/readings.csv` has a -12.0 C reading (6.0 C from the set-point), an empty reading, a Fahrenheit unit, and a non-numeric temperature. The unit tests require those four codes, and CI diffs the full output.
- `--tolerance 10` treats the 6.0 C difference as clean, which a unit test requires.

This is not a test against a live logger.
