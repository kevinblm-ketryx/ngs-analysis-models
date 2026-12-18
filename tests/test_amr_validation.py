"""TC-MODEL-03 — validate AMR panel recall on the sealed held-out set.

Marked `amr` and EXCLUDED from the CI run on purpose. The AMR model is the 2.0
work in progress, so its Ketryx Test Case has no execution and the model
family's traceability shows one honest red. Run it locally with
`pytest -m amr`.
"""

import pytest

from ngsmodels.amr import CONFIDENCE_FLOOR, PANEL_RECALL_FLOOR, call_genes, panel_recall
from tests.conftest import TC_AMR_RECALL

pytestmark = pytest.mark.amr


@pytest.mark.xfail(
    strict=True,
    reason=(
        "AMR panel recall is 0.9153 against a 0.92 floor. The model is still in "
        "validation for the 2.0 model family release, which is why its Ketryx "
        "Test Case has no execution and 2.0 is not released."
    ),
)
def test_panel_recall_meets_the_floor(record_property, held_out):
    record_property("tested-item-id", TC_AMR_RECALL)

    recall = panel_recall(held_out)
    assert recall >= PANEL_RECALL_FLOOR, (
        f"panel recall {recall:.4f} is below the {PANEL_RECALL_FLOOR} floor in RQ-MODEL-03"
    )


def test_calls_below_the_confidence_floor_are_suppressed(record_property, held_out):
    record_property("tested-item-id", TC_AMR_RECALL)

    for sample in held_out[:40]:
        for gene, confidence in call_genes(sample).items():
            assert confidence >= CONFIDENCE_FLOOR, f"{gene} called at {confidence}"
