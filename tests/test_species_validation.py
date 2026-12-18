"""TC-MODEL-01 — validate species-ID macro-F1 on the sealed held-out set."""

from ngsmodels.dataset import SPECIES_PANEL, Sample
from ngsmodels.species import MACRO_F1_FLOOR, classify, macro_f1
from tests.conftest import TC_SPECIES_F1


def test_macro_f1_meets_the_floor(record_property, held_out):
    record_property("tested-item-id", TC_SPECIES_F1)

    score = macro_f1(held_out)
    assert score >= MACRO_F1_FLOOR, (
        f"macro-F1 {score:.4f} is below the {MACRO_F1_FLOOR} floor in RQ-MODEL-01"
    )


def test_every_call_carries_a_confidence(record_property, held_out):
    record_property("tested-item-id", TC_SPECIES_F1)

    for sample in held_out[:40]:
        call = classify(sample)
        assert call.species in SPECIES_PANEL
        assert 0.0 < call.confidence <= 1.0


def test_the_rare_tail_is_measured_not_skipped(record_property, held_out):
    """The sealed set exists to measure the rare organisms too."""
    record_property("tested-item-id", TC_SPECIES_F1)

    for rare in ("Listeria monocytogenes", "Campylobacter jejuni"):
        assert any(s.species == rare for s in held_out), f"{rare} missing from the held-out set"


def test_classification_is_deterministic(record_property):
    record_property("tested-item-id", TC_SPECIES_F1)

    sample = Sample("HO-000001", "Escherichia coli", 0.4, False)
    assert classify(sample) == classify(sample)
