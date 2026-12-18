"""TC-MODEL-02 — validate read-quality AUROC on the sealed held-out set."""

import pytest

from ngsmodels.dataset import Sample
from ngsmodels.quality import AUROC_FLOOR, auroc, contamination_score, passes_quality_gate
from tests.conftest import TC_QUALITY_AUROC


def test_auroc_meets_the_floor(record_property, held_out):
    record_property("tested-item-id", TC_QUALITY_AUROC)

    score = auroc(held_out)
    assert score >= AUROC_FLOOR, (
        f"AUROC {score:.4f} is below the {AUROC_FLOOR} floor in RQ-MODEL-02"
    )


def test_the_gate_rejects_a_clearly_contaminated_run(record_property):
    """Known-bad: the gate the products depend on has to actually close."""
    record_property("tested-item-id", TC_QUALITY_AUROC)

    filthy = Sample("HO-BAD", "Escherichia coli", 0.001, contaminated=True)
    assert contamination_score(filthy) > 0.5
    assert not passes_quality_gate(filthy)


def test_the_gate_passes_a_clean_run(record_property):
    record_property("tested-item-id", TC_QUALITY_AUROC)

    clean = Sample("HO-GOOD", "Escherichia coli", 0.5, contaminated=False)
    assert passes_quality_gate(clean)


def test_auroc_needs_both_classes(record_property):
    record_property("tested-item-id", TC_QUALITY_AUROC)

    only_clean = [Sample(f"HO-{i}", "Escherichia coli", 0.4, False) for i in range(3)]
    with pytest.raises(ValueError):
        auroc(only_clean)
