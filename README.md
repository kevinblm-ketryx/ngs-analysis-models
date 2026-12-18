# NGS Analysis Models

The model family for microbial whole-genome sequencing analysis: a species-ID
classifier, a read-quality scorer, and (from 2.0) an AMR gene caller.

This repository is the **MLOps** half of the ML Model Subsystem blueprint. It
trains and validates models against a *pinned* release of
[NGS Reference Data](https://github.com/kevinblm-ketryx/ngs-reference-data) and
a *sealed* held-out test set, and reports the result to the Ketryx project
*NGS Analysis Models*.

> Demonstration repository. The "models" are small deterministic scorers over
> synthetic data — enough to make the evidence chain real, not enough to
> analyse anything.

## The four questions a model release has to answer

| Question | Where it is answered |
|---|---|
| Which data trained and tested it? | `model-run-report.json` pins one dataset release and one test-set seal |
| Which code and configuration produced it? | the training commit, recorded in the run report |
| Did it meet its limits on held-out data? | the validation suite, reported as test executions |
| Which product releases ship it? | the products pin a model family version in Ketryx |

## Models

| Module | Ketryx item | Floor |
|---|---|---|
| `species.py` | `SW-MODEL-SPECIES` | macro-F1 ≥ 0.95 |
| `quality.py` | `SW-MODEL-QC` | AUROC ≥ 0.90 |
| `amr.py` | `SW-MODEL-AMR` | panel recall ≥ 0.92 (2.0) |
| `pipeline.py` | `SW-MODEL-TRAIN` | emits the run report, hashes every artifact |

The requirements specify the **signature** — inputs, outputs and performance
floors — not the architecture. Swapping the modelling approach is then a change
verified by the same tests.

```bash
pip install -e ".[dev]"
pytest --junitxml=test-results/junit.xml
python -m ngsmodels.pipeline --out model-run-report.json
```

## CI

`.github/workflows/ketryx.yml` runs the validation suite and uploads
`model-run-report.json`, which the Ketryx project tracks as a required build
document — release approval is blocked until it is there.

`.github/workflows/deploy.yml` asks Ketryx whether the version is **released**
before deploying, and fails the deploy when it is not.
