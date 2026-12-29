"""Fail when a locked runtime dependency uses a license Principle VI disallows.

Run from the repository root after installing ``backend/requirements.txt``:

    python backend/tools/check_licenses.py

Permissive licenses pass. Weak-copyleft licenses (LGPL, MPL) need an entry with a
written justification in ``third-party/license-exceptions.json``. GPL, AGPL,
unknown, and restrictive licenses need an entry with ``maintainer_approved`` set
to true.
"""

from __future__ import annotations

import importlib.metadata as metadata
import json
import re
import sys
from pathlib import Path

REPOSITORY_DIR = Path(__file__).resolve().parents[2]
REQUIREMENTS = REPOSITORY_DIR / "backend" / "requirements.txt"
EXCEPTIONS = REPOSITORY_DIR / "third-party" / "license-exceptions.json"

PERMISSIVE = {
    "mit", "bsd", "bsd-2-clause", "bsd-3-clause", "apache-2.0", "isc", "psf-2.0",
    "python-2.0", "0bsd", "unlicense", "zlib", "postgresql",
}
WEAK_COPYLEFT_PREFIXES = ("lgpl", "mpl")
CLASSIFIER_NAMES = {
    "mit license": "mit",
    "bsd license": "bsd",
    "apache software license": "apache-2.0",
    "isc license (iscl)": "isc",
    "python software foundation license": "psf-2.0",
    "gnu lesser general public license v3 (lgplv3)": "lgpl-3.0",
    "gnu lesser general public license v2 or later (lgplv2+)": "lgpl-2.1",
    "mozilla public license 2.0 (mpl 2.0)": "mpl-2.0",
}


def locked_packages(path: Path = REQUIREMENTS) -> list[str]:
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^([A-Za-z0-9_.\-]+)==", line)
        if match:
            names.append(match.group(1))
    return names


def declared_licenses(name: str) -> list[str]:
    meta = metadata.metadata(name)
    expression = meta.get("License-Expression")
    if expression:
        return [expression]
    classified = []
    for classifier in meta.get_all("Classifier", []):
        if not classifier.startswith("License ::"):
            continue
        label = classifier.split("::")[-1].strip().lower()
        if label == "osi approved":
            continue
        classified.append(CLASSIFIER_NAMES.get(label, label))
    if classified:
        return classified
    free_text = meta.get("License")
    return [free_text] if free_text and len(free_text) < 80 else []


def normalise(token: str) -> str:
    token = token.strip().lower().replace(" license", "").replace(" ", "-")
    return token.strip("()")


def classify(licenses: list[str]) -> str:
    """Return ``permissive``, ``weak-copyleft``, or ``blocked``."""
    best = "blocked"
    for declared in licenses:
        for alternative in re.split(r"\s+OR\s+", declared, flags=re.IGNORECASE):
            parts = [normalise(p) for p in re.split(r"\s+AND\s+", alternative, flags=re.IGNORECASE)]
            if all(p in PERMISSIVE for p in parts):
                return "permissive"
            if all(p in PERMISSIVE or p.startswith(WEAK_COPYLEFT_PREFIXES) for p in parts):
                best = "weak-copyleft"
    return best


def load_exceptions(path: Path = EXCEPTIONS) -> dict[str, dict]:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {entry["package"].lower(): entry for entry in data.get("exceptions", [])}


def evaluate(names: list[str], exceptions: dict[str, dict]) -> list[str]:
    problems = []
    for name in names:
        licenses = declared_licenses(name)
        category = classify(licenses)
        recorded = exceptions.get(name.lower())
        if category == "permissive":
            continue
        if category == "weak-copyleft":
            if not (recorded and recorded.get("justification") and recorded.get("plan_reference")):
                problems.append(
                    f"{name}: weak-copyleft license {licenses} needs a justified entry "
                    "with a plan reference in third-party/license-exceptions.json"
                )
            continue
        if not (recorded and recorded.get("maintainer_approved") is True and recorded.get("justification")):
            problems.append(
                f"{name}: license {licenses or 'unknown'} is disallowed without a "
                "maintainer-approved recorded exception"
            )
    return problems


def main() -> int:
    names = locked_packages()
    problems = evaluate(names, load_exceptions())
    for name in names:
        print(f"{name}: {declared_licenses(name) or 'unknown'}")
    if problems:
        print("\nLicense check failed:", *problems, sep="\n- ", file=sys.stderr)
        return 1
    print(f"\nLicense check passed for {len(names)} locked packages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
