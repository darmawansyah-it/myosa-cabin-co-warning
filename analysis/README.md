# Analysis

Python notebooks for replaying and comparing CO warning algorithms.

- Algorithm A: fixed threshold (70 ppm for >30 s)
- Algorithm B: trend (moving average + slope + persistence)
- Algorithm C: hybrid (B + data validation + 150 ppm override)

Data sources: Duggan (2025) Dryad dataset, semi-synthetic episodes, and our own Bali in-car logs.
All calculations use real timestamps, not sample numbers.

Owner: Ihsan
