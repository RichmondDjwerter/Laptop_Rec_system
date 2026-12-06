# Fuzzy Laptop Advisor

Andrii Korniienko · Richmond Tetteh Duwerter

A university prototype for choosing a laptop based on personal preferences rather than marketing labels. It uses fuzzy membership functions to rank possible compromises between price, performance, weight and battery capacity.

## Installation

Python 3.10 or newer. No additional Python packages are needed.

```bash
python main.py
```

Open http://127.0.0.1:8000 in a browser. Stop the server with `Ctrl+C`.

## Using the prototype

1. Set a preferred budget, performance target and preferred weight. Alternatively, use **Describe it** and check the interpreted settings before searching.
2. Select the main task and, if needed, an operating system. Set the importance of each criterion from 0 (ignore) to 5; at least one must be positive.
3. Leave the budget flexible to explore alternatives, or enable **Strict budget (absolute limit)** when spending more is impossible.
4. Click **Find recommendations**. Open **Why this laptop?** for the score breakdown, or select two laptops to compare. Search, sorting and **Show all laptops** help explore the results.

A match score expresses fit to the selected preferences, not a purchase probability or a hardware benchmark.

## Implementation

- `main.py`: CSV loading, membership functions, weighted scoring, rules, text interpretation and local HTTP API.
- `laptops.csv`: 56 example laptop configurations.
- `web/`: HTML, CSS and JavaScript interface.
- `tests/`: automated model, evaluation, API and regression tests.
- `evaluation/`: repeatable technical experiments (hard filters, ranking stability and ablation).

## Evaluation

```bash
python -m unittest discover -s tests -v
python evaluation/run_evaluation.py
python evaluation/run_ablation.py
```

The two evaluation scripts generate `TECHNICAL_RESULTS.md` and `ABLATION_RESULTS.md` in `evaluation/`. These reports describe model behaviour on the demo catalog.

## Data and limitations

The demo catalog is based on a [cleaned Smartprix laptop dataset](https://github.com/krrishrana962-DATA/Smartprix-Laptop-Dataset---Data-Cleaning). Prices in CHF and CPU/GPU indices are illustrative estimates, not live Swiss offers or validated benchmarks. A complete reproducible derivation of the hardware indices and prices is not available in the repository. Battery capacity in Wh is not battery runtime. The model parameters are prototype settings. The English text input uses keyword rules, not a conversational system.

## Theory

- Portmann & Terán, *Fuzzy Sets and Systems I* (2026), pp. 14–18: fuzzy sets, membership, complement and intersection.
- Berkachy, *Fuzzy Sets and Systems I* (2026), “Approximative Measurements”, pp. 31–36: fuzzification and IF–THEN rules.
- Zumstein and Werro, *Fuzzy Sets and Systems II* (2026), pp. 30–32 and 63–64: compensatory aggregation (our model uses a weighted mean, not the gamma operator).
- Kaskina, *Fuzzy Sets and Systems III* (2026), “Privacy Calculus”, p. 152: weighted average mean, adapted to laptop preferences.
- vom Brocke, Hevner & Maedche (2020), *Introduction to Design Science Research*, pp. 3–6: iterative design and evaluation.
