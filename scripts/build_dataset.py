#!/usr/bin/env python3
"""Build clean-room NusaCode-Bench JSONL, Parquet shards, showcase manifest, and zero-leakage audit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nusacode.generator import (  # noqa: E402
    audit_dataset_splits,
    build_showcase_manifest,
    generate_nusacode_bench,
)


def _write_parquet_split(rows: list[dict[str, Any]], out_path: Path) -> bool:
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError:
        return False

    table = pa.table(
        {
            "id": pa.array([r["id"] for r in rows], type=pa.string()),
            "split": pa.array([r["split"] for r in rows], type=pa.string()),
            "domain": pa.array([r["domain"] for r in rows], type=pa.string()),
            "archetype": pa.array([r["archetype"] for r in rows], type=pa.string()),
            "schema_seed": pa.array([r["schema_seed"] for r in rows], type=pa.string()),
            "question": pa.array([r["question"] for r in rows], type=pa.string()),
            "gold_answer": pa.array([r["gold_answer"] for r in rows], type=pa.string()),
            "response": pa.array([r["response"] for r in rows], type=pa.string()),
            "rubric_keywords": pa.array([r["rubric_keywords"] for r in rows], type=pa.list_(pa.string())),
            "entities": pa.array([r["entities"] for r in rows], type=pa.list_(pa.string())),
            "prompt_hash": pa.array([r["prompt_hash"] for r in rows], type=pa.string()),
            "target_hash": pa.array([r["target_hash"] for r in rows], type=pa.string()),
            "response_hash": pa.array([r["response_hash"] for r in rows], type=pa.string()),
            "messages_json": pa.array(
                [json.dumps(r["messages"], ensure_ascii=False) for r in rows], type=pa.string()
            ),
            "proof_spec_json": pa.array(
                [json.dumps(r["proof_spec"], ensure_ascii=False) for r in rows], type=pa.string()
            ),
        }
    )
    pq.write_table(table, out_path, compression="snappy")
    return True


def build_all(
    out_dir: Path,
    seed: int = 20261211,
    audit_only: bool = False,
    skip_parquet: bool = False,
) -> dict[str, Any]:
    """Generate NusaCode-Bench splits, verify 100% execution proofs, and export JSONL + Parquet."""
    splits = generate_nusacode_bench(base_seed=seed)
    audit = audit_dataset_splits(splits, ngram_n=6, use_subprocess_python=True)
    audit["base_seed"] = seed
    showcase = build_showcase_manifest(splits, per_domain=2)
    audit["showcase_count"] = len(showcase)

    if audit_only:
        audit["parquet_exported"] = False
        audit["mode"] = "audit_only"
        print(json.dumps(audit, indent=2, ensure_ascii=False), flush=True)
        return audit

    out_dir.mkdir(parents=True, exist_ok=True)
    parquet_dir = out_dir / "data"
    if not skip_parquet:
        parquet_dir.mkdir(parents=True, exist_ok=True)

    pq_ok = True
    for split_name, rows in splits.items():
        jsonl_path = out_dir / f"{split_name}.jsonl"
        lines = [json.dumps(r, ensure_ascii=False) for r in rows]
        jsonl_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        if not skip_parquet:
            wrote = _write_parquet_split(rows, parquet_dir / f"{split_name}-00000-of-00001.parquet")
            pq_ok = pq_ok and wrote

        print(f"[build_dataset] {split_name}: {len(rows)} samples", flush=True)

    audit["parquet_exported"] = (not skip_parquet) and pq_ok
    (out_dir / "dataset_audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "showcase_manifest.json").write_text(
        json.dumps(showcase, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"[build_dataset] Audit passed: {json.dumps(audit, ensure_ascii=False)}", flush=True)
    return audit


def main() -> int:
    parser = argparse.ArgumentParser(description="Build NusaCode-Bench Indonesian software engineering dataset")
    parser.add_argument("--out-dir", type=Path, default=Path("artifacts/out_nusacode_bench"))
    parser.add_argument("--seed", type=int, default=20261211)
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument("--skip-parquet", action="store_true")
    args = parser.parse_args()
    build_all(args.out_dir, seed=args.seed, audit_only=args.audit_only, skip_parquet=args.skip_parquet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
