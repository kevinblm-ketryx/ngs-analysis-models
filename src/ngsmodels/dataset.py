"""The pinned inputs a training run consumes.

A run takes exactly one dataset release and one sealed test set, both
identified by content hash. That is RQ-MODEL-04, and it is what makes a model
release reproducible rather than merely named.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

# Pinned inputs for the 1.2 model family release. These are the Configuration
# item version values of the corresponding Ketryx Configuration Items in the
# NGS Reference Data and NGS Sequestered Test Data projects.
TRAINING_RELEASE = "sha256:4a07d42df03c"   # Training split 1.3.0
TEST_SET_SEAL = "sha256:0d7714fa98c2"      # Sequestered test set 1.3.0

SPECIES_PANEL = [
    "Escherichia coli",
    "Klebsiella pneumoniae",
    "Staphylococcus aureus",
    "Pseudomonas aeruginosa",
    "Enterococcus faecium",
    "Acinetobacter baumannii",
    "Streptococcus pneumoniae",
    "Salmonella enterica",
    # the rare tail the sealed set exists to measure
    "Listeria monocytogenes",
    "Campylobacter jejuni",
]

AMR_PANEL = ["blaKPC", "blaNDM", "mecA", "vanA", "ermB", "tetM"]


@dataclass(frozen=True)
class Sample:
    """One held-out sequencing run with its ground truth."""

    sample_id: str
    species: str
    signal: float
    contaminated: bool
    amr_genes: tuple[str, ...] = ()


def _digest(seed: str) -> str:
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()


def _unit(seed: str) -> float:
    """Deterministic pseudo-random in [0, 1) from a string."""
    return int(_digest(seed)[:8], 16) / 0xFFFFFFFF


def sealed_test_set(n_per_species: int = 12) -> list[Sample]:
    """The held-out set, reconstructed deterministically from its seal.

    In a real pipeline this reads the sequestered export. Here it is derived
    from the seal, so the demo has no data file to ship and the set is
    identical on every machine.
    """
    samples: list[Sample] = []
    for species in SPECIES_PANEL:
        for i in range(n_per_species):
            sid = f"{TEST_SET_SEAL}:{species}:{i}"
            u = _unit(sid)
            contaminated = u < 0.12
            genes = tuple(g for j, g in enumerate(AMR_PANEL) if _unit(sid + g) < 0.18 + 0.04 * j)
            samples.append(
                Sample(
                    # sha256, not hash(): Python randomizes str hashing per
                    # process, which would make every metric vary run to run.
                    sample_id=f"HO-{int(_digest(sid)[:6], 16) % 10**6:06d}",
                    species=species,
                    signal=u,
                    contaminated=contaminated,
                    amr_genes=genes,
                )
            )
    return samples
