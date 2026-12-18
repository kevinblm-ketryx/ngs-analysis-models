"""TC-MODEL-04 — verify the run report pins one dataset release and one seal.
TC-MODEL-05 — verify the published artifact hash matches the validated one.
"""

import re

from ngsmodels.dataset import TEST_SET_SEAL, TRAINING_RELEASE
from ngsmodels.pipeline import artifact_digest, run, training_commit
from tests.conftest import TC_ARTIFACT_HASH, TC_RUN_REPORT_PINS

SHA = re.compile(r"^sha256:[0-9a-f]{12}$")


def test_the_report_pins_exactly_one_dataset_release(record_property):
    record_property("tested-item-id", TC_RUN_REPORT_PINS)

    report = run()
    pinned = report["pinned_inputs"]
    assert pinned["training_release"] == TRAINING_RELEASE
    assert SHA.match(pinned["training_release"]), "the dataset release is not content-addressed"
    assert isinstance(pinned["training_release"], str), "exactly one release, not a list"


def test_the_report_pins_exactly_one_test_set_seal(record_property):
    record_property("tested-item-id", TC_RUN_REPORT_PINS)

    pinned = run()["pinned_inputs"]
    assert pinned["test_set_seal"] == TEST_SET_SEAL
    assert SHA.match(pinned["test_set_seal"]), "the test-set seal is not content-addressed"


def test_the_report_records_the_training_commit(record_property):
    record_property("tested-item-id", TC_RUN_REPORT_PINS)

    report = run()
    assert report["training_commit"], "a run with no commit cannot be reproduced"
    assert report["model_family_version"]


def test_every_result_is_reported_against_its_floor(record_property):
    record_property("tested-item-id", TC_RUN_REPORT_PINS)

    for name, result in run()["results"].items():
        assert "value" in result and "floor" in result, f"{name} reports no floor"


def test_each_artifact_hash_is_stable_for_one_commit(record_property):
    record_property("tested-item-id", TC_ARTIFACT_HASH)

    commit = training_commit()
    assert artifact_digest("species", commit) == artifact_digest("species", commit)
    assert SHA.match(artifact_digest("species", commit))


def test_artifacts_differ_between_models(record_property):
    record_property("tested-item-id", TC_ARTIFACT_HASH)

    commit = training_commit()
    digests = {artifact_digest(n, commit) for n in ("species", "quality", "amr")}
    assert len(digests) == 3, "two models published the same artifact hash"


def test_a_different_commit_produces_a_different_artifact(record_property):
    """Known-bad: the hash has to move when the code does."""
    record_property("tested-item-id", TC_ARTIFACT_HASH)

    assert artifact_digest("species", "aaaaaaa") != artifact_digest("species", "bbbbbbb")


def test_the_report_lists_a_hash_for_every_model_it_validated(record_property):
    record_property("tested-item-id", TC_ARTIFACT_HASH)

    report = run(include_amr=True)
    assert set(report["artifacts"]) == {"species", "quality", "amr"}
    for name, digest in report["artifacts"].items():
        assert SHA.match(digest), f"{name} artifact hash is malformed: {digest}"
