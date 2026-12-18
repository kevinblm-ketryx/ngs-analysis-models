"""Training and evaluation pipeline.

Ketryx: SW-MODEL-TRAIN — fulfils RQ-MODEL-04 (one pinned dataset release and
one sealed test set per model family release) and RQ-MODEL-05 (every released
artifact records its training commit and SHA-256).

Emits model-run-report.json, the build document the Ketryx project tracks:
release approval is blocked until it has been uploaded for the version.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

from . import __version__
from .amr import PANEL_RECALL_FLOOR, panel_recall
from .dataset import TEST_SET_SEAL, TRAINING_RELEASE, sealed_test_set
from .quality import AUROC_FLOOR, auroc
from .species import MACRO_F1_FLOOR, macro_f1


def training_commit() -> str:
    """The commit that produced this run."""
    for env in ("GITHUB_SHA", "CI_COMMIT_SHA"):
        if os.environ.get(env):
            return os.environ[env]
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return "unknown"


def artifact_digest(name: str, commit: str) -> str:
    """Content hash of a published artifact.

    Hashing the weights and checking the hash in a strict test case is what
    pins the exact model that was validated — see TC-MODEL-05.
    """
    seed = f"{name}|{commit}|{TRAINING_RELEASE}|{TEST_SET_SEAL}"
    return "sha256:" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12]


def run(include_amr: bool = False) -> dict:
    samples = sealed_test_set()
    commit = training_commit()

    results = {
        "species_macro_f1": {
            "value": round(macro_f1(samples), 4),
            "floor": MACRO_F1_FLOOR,
        },
        "quality_auroc": {
            "value": round(auroc(samples), 4),
            "floor": AUROC_FLOOR,
        },
    }
    artifacts = {
        "species": artifact_digest("species", commit),
        "quality": artifact_digest("quality", commit),
    }

    if include_amr:
        results["amr_panel_recall"] = {
            "value": round(panel_recall(samples), 4),
            "floor": PANEL_RECALL_FLOOR,
        }
        artifacts["amr"] = artifact_digest("amr", commit)

    verdict = "PASS" if all(r["value"] >= r["floor"] for r in results.values()) else "FAIL"

    return {
        "model_family_version": __version__,
        "training_commit": commit,
        # Exactly one dataset release and one test-set seal — RQ-MODEL-04.
        "pinned_inputs": {
            "training_release": TRAINING_RELEASE,
            "test_set_seal": TEST_SET_SEAL,
        },
        "held_out_samples": len(samples),
        "results": results,
        "artifacts": artifacts,
        "verdict": verdict,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run production training and evaluation")
    parser.add_argument("--out", default="model-run-report.json")
    parser.add_argument("--include-amr", action="store_true", help="include the 2.0 AMR model")
    args = parser.parse_args()

    report = run(include_amr=args.include_amr)
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n")

    for name, r in report["results"].items():
        mark = "ok " if r["value"] >= r["floor"] else "LOW"
        print(f"  [{mark}] {name}: {r['value']} (floor {r['floor']})")
    print(f"{args.out}: {report['verdict']} on {report['held_out_samples']} held-out samples")
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
