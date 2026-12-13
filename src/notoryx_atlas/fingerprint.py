"""Stable content fingerprints for normalized ATLAS datasets."""
from __future__ import annotations

import hashlib
import re

from .adapters import ImportedDataset
from .serialization import dataset_to_json


def dataset_fingerprint(dataset: ImportedDataset) -> str:
    """Return a SHA-256 fingerprint of the canonical serialized dataset.

    The fingerprint is order-sensitive and covers protocol plus every
    serialized node, link, and observation field.
    """
    canonical = dataset_to_json(dataset, indent=None).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def verify_dataset_fingerprint(dataset: ImportedDataset, fingerprint: str) -> bool:
    """Compare a supplied 64-character hexadecimal SHA-256 fingerprint."""
    if not isinstance(fingerprint, str) or re.fullmatch(r"[0-9a-fA-F]{64}", fingerprint) is None:
        raise ValueError("fingerprint must be a 64-character hexadecimal SHA-256 digest")
    return dataset_fingerprint(dataset).lower() == fingerprint.lower()
