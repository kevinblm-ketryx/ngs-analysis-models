"""AMR gene caller.

Ketryx: SW-MODEL-AMR — fulfils RQ-MODEL-03. Added in the 2.0 model family
release; its panel-recall floor is 0.92.

This model is deliberately still mid-validation in the demo: the Ketryx Test
Case TC-MODEL-03 has no execution, so the model family's traceability shows an
honest red while 2.0 is in progress.
"""

from __future__ import annotations

import hashlib

from .dataset import AMR_PANEL, Sample

PANEL_RECALL_FLOOR = 0.92
CONFIDENCE_FLOOR = 0.60


def _gene_score(sample_id: str, gene: str) -> float:
    digest = hashlib.sha256(f"amr|{sample_id}|{gene}".encode("utf-8")).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF


def call_genes(sample: Sample) -> dict[str, float]:
    """Return {gene: confidence} for every gene called above the floor."""
    calls: dict[str, float] = {}
    for gene in AMR_PANEL:
        score = _gene_score(sample.sample_id, gene) * 0.45
        if gene in sample.amr_genes:
            score += 0.55
        if score >= CONFIDENCE_FLOOR:
            calls[gene] = round(min(score, 1.0), 4)
    return calls


def panel_recall(samples: list[Sample]) -> float:
    """Fraction of truly present panel genes the model calls."""
    present = called = 0
    for s in samples:
        calls = call_genes(s)
        for gene in s.amr_genes:
            present += 1
            if gene in calls:
                called += 1
    return called / present if present else 0.0
