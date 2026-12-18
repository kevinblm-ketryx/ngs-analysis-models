"""Shared fixtures.

Each test names the Ketryx Test Case it executes with
`record_property('tested-item-id', ...)`, so CI runs land as automated test
executions against those Test Cases.
"""

import pytest

from ngsmodels.dataset import sealed_test_set

# Ketryx Test Case item IDs, project NGS Analysis Models
# (KXPRJ01MA4V0TN0EF684GE0VP7X6FF6).
TC_SPECIES_F1 = "KXITM0DT0PCC8AJ97JVAE6WGA1T640A"       # TC-MODEL-01
TC_QUALITY_AUROC = "KXITM6SJ2BV26P88C8ADT507D4F0NFH"    # TC-MODEL-02
TC_AMR_RECALL = "KXITM7N0D8KHSCT864R67EWJ3D2YZBX"       # TC-MODEL-03
TC_RUN_REPORT_PINS = "KXITM09CPGXCZSA8Y181B7ABETT25ME"  # TC-MODEL-04
TC_ARTIFACT_HASH = "KXITM5F9TV1GMT5871B3YYHQXVQBJ2V"    # TC-MODEL-05


@pytest.fixture(scope="session")
def held_out():
    return sealed_test_set()
