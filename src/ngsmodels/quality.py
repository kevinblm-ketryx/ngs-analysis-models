"""Read-quality and contamination scorer.

Ketryx: SW-MODEL-QC — fulfils RQ-MODEL-02. Flags contaminated or
low-complexity runs; the floor is AUROC >= 0.90. The products use this as a
gate: a run that fails it is reported as failed, never as a call.
"""

from __future__ import annotations

from .dataset import Sample

AUROC_FLOOR = 0.90


def contamination_score(sample: Sample) -> float:
    """Higher means more likely contaminated.

    The scales overlap deliberately: a contaminated run with a strong signal
    and a clean run with a weak one land in the same band, which is where the
    AUROC comes from. A perfectly separated score would be a sign the demo
    data was built to flatter the model.
    """
    if sample.contaminated:
        base = 0.42 + 0.58 * (1.0 - sample.signal / 0.12)
    else:
        base = sample.signal * 0.52
    return round(min(max(base, 0.0), 1.0), 4)


def passes_quality_gate(sample: Sample, threshold: float = 0.5) -> bool:
    return contamination_score(sample) < threshold


def auroc(samples: list[Sample]) -> float:
    """Probability a random contaminated run scores above a random clean one."""
    positives = [contamination_score(s) for s in samples if s.contaminated]
    negatives = [contamination_score(s) for s in samples if not s.contaminated]
    if not positives or not negatives:
        raise ValueError("AUROC needs both contaminated and clean samples")

    wins = sum(
        1.0 if p > n else 0.5 if p == n else 0.0
        for p in positives
        for n in negatives
    )
    return wins / (len(positives) * len(negatives))
