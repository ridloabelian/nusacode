"""NusaCode-8B v1.0: Sovereign Indonesian Software Engineering & Execution-Verified Benchmark."""

from __future__ import annotations

__version__ = "1.0.0"

from .generator import (
    ALL_DOMAINS,
    SPLIT_COUNTS_TARGET,
    SYSTEM_PROMPT,
    audit_dataset_splits,
    build_showcase_manifest,
    generate_nusacode_bench,
)

__all__ = [
    "__version__",
    "ALL_DOMAINS",
    "SPLIT_COUNTS_TARGET",
    "SYSTEM_PROMPT",
    "audit_dataset_splits",
    "build_showcase_manifest",
    "generate_nusacode_bench",
]
