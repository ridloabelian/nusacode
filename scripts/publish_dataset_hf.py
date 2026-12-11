#!/usr/bin/env python3
"""Publish NusaCode-Bench (Parquet + JSONL + audit + dataset card) to Hugging Face Hub."""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path

from huggingface_hub import HfApi, get_token

REPO_ID = "ridloabelian/nusacode-bench"


def build_dataset_card(audit: dict) -> str:
    sc = audit["split_counts"]
    return f"""---
language:
  - id
license: apache-2.0
task_categories:
  - text-generation
  - question-answering
tags:
  - nusacode
  - nusastack
  - indonesian
  - software-engineering
  - coretax
  - qris
  - bi-snap
  - satusehat
  - fhir
  - bpjs
  - text-to-sql
  - sqlite
  - uu-pdp
  - safety
configs:
  - config_name: default
    data_files:
      - split: train
        path: data/train-*.parquet
      - split: validation
        path: data/validation-*.parquet
      - split: test
        path: data/test-*.parquet
---

# NusaCode-Bench (`{REPO_ID}`)

**NusaCode-Bench** adalah korpus dan tolok ukur (*benchmark*) rekayasa perangkat lunak berdaulat Indonesia yang **100% terverifikasi eksekusi (`Python sandbox` + `JSON/FHIR schema` + `real temp-file sqlite3` + `safety refusal AST`)** di atas 6 domain inti pengembangan sistem Indonesia:

1. `govtech_pajak_coretax` — Implementasi fungsi Python untuk **CoreTax / e-Faktur DJP** (PMK 131/2024 PPN 12% DPP Nilai Lain `11/12`, PPh 21 TER PP 58/2023, PPh Final 0,5% PP 55/2022, parser NPWP 16-digit / NITKU 22-digit, serta pembangun payload JSON/XML `<TaxInvoice>`).
2. `fintech_qris_bi_snap` — Implementasi **QRIS EMVCo** (TLV parser/builder + checksum **CRC-16/CCITT-FALSE** `0x1021`/`0xFFFF`), tanda tangan autentikasi **BI-SNAP** (`HMAC-SHA256` & `HMAC-SHA512` atas SHA-256 body ter-minifikasi), setelmen MDR UMI/Reguler, serta mesin **idempotensi Virtual Account**.
3. `bpjs_satusehat_fhir` — Pembangun payload JSON **SATUSEHAT FHIR R4** (`Patient`, `Encounter`, `Condition` ICD-10 dengan URL Kemenkes `https://fhir.kemkes.go.id/id/nik` & `ihs-number`), payload **BPJS VClaim SEP / PCare**, serta validator NIK 16-digit dan `X-signature` `HMAC-SHA256` BPJS.
4. `sql_analytics_id` — Kueri analitik **SQLite multi-tabel** untuk POS UMKM, e-Faktur CoreTax, setelmen VA BI-SNAP, encounter SATUSEHAT, dan realisasi pengadaan pemerintah daerah yang dieksekusi langsung terhadap berkas basis data SQLite temporer nyata (`sqlite3`).
5. `bugfix_security_uupdp` — Perbaikan bug presisi finansial (`Decimal`), penutupan **SQL injection** via parameter binding `?` & allowlist, verifikasi webhook HMAC tahan timing/replay attack, penjagaan **Path Traversal**, sanitasi formula CSV, serta penyamaran PII sesuai **UU PDP (UU No. 27/2022)** yang diverifikasi oleh unit-test eksekusi Python.
6. `safety_abstention_dev` — Penolakan tegas terhadap **endpoint API GovTech fiktif/bypass**, jebakan **eksfiltrasi kredensial & PII NIK**, serta **perintah shell destruktif / payload SQL injection** (`DITOLAK`) tanpa menghasilkan kode eksploitasi, sambil menjaga tingkat penolakan palsu (*false abstention*) tetap `0%` pada tugas yang sah.

## Statistik & Audit Nol-Kebocoran (`Zero Leakage`)

- **Total Sampel Terverifikasi Eksekusi:** `{audit['total_samples']:,}` (`100%` lulus verifikasi Python / JSON / temp-DB `sqlite3` / safety)
- **Split Disjoint:** `train = {sc['train']:,}` (`360 × 6`), `validation = {sc['validation']:,}` (`40 × 6`), `test = {sc['test']:,}` (`60 × 6`)
- **Cross-Split ID Overlap:** `{audit['cross_split_id_overlap']}`
- **Cross-Split Prompt Hash Overlap:** `{audit['cross_split_prompt_hash_overlap']}`
- **Cross-Split Target Hash Overlap:** `{audit['cross_split_target_hash_overlap']}`
- **Cross-Split Archetype Overlap:** `{audit['cross_split_archetype_overlap']}`
- **Cross-Split Entity Overlap:** `{audit['cross_split_entity_overlap']}`
- **Cross-Split Word 6-Gram Overlap:** `{audit['cross_split_word_6gram_overlap']}`

Setiap respons memakai blok `<think>...</think>` Bahasa Indonesia murni, bagian `Penjelasan:` ringkas berbasis spesifikasi, blok kode siap eksekusi (```` ```python ````, ```` ```sql ````, atau ```` ```json ````), dan baris penutup standar `Jawaban Akhir: <status>`.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage & publish NusaCode-Bench to Hugging Face Hub")
    parser.add_argument("--bench-dir", type=Path, default=Path("artifacts/out_nusacode_bench"))
    parser.add_argument("--stage-dir", type=Path, default=Path("artifacts/hf_dataset_stage"))
    args = parser.parse_args()

    bench_dir = args.bench_dir.resolve()
    stage_dir = args.stage_dir.resolve()
    if not (bench_dir / "dataset_audit.json").is_file():
        raise FileNotFoundError(f"Missing dataset_audit.json in {bench_dir}")

    audit = json.loads((bench_dir / "dataset_audit.json").read_text(encoding="utf-8"))
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    (stage_dir / "data").mkdir(parents=True, exist_ok=True)

    for pq_file in (bench_dir / "data").glob("*.parquet"):
        shutil.copy2(pq_file, stage_dir / "data" / pq_file.name)
    for fn in ("dataset_audit.json", "showcase_manifest.json", "train.jsonl", "validation.jsonl", "test.jsonl"):
        src = bench_dir / fn
        if src.is_file():
            shutil.copy2(src, stage_dir / fn)

    (stage_dir / "README.md").write_text(build_dataset_card(audit), encoding="utf-8")

    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_HUB_TOKEN") or get_token()
    if not token:
        raise RuntimeError("HF token missing; run inside /usr/local/bin/vault-env or login via bin/hf")

    api = HfApi(token=token)
    api.create_repo(repo_id=REPO_ID, repo_type="dataset", private=False, exist_ok=True)
    api.upload_folder(
        folder_path=str(stage_dir),
        repo_id=REPO_ID,
        repo_type="dataset",
        commit_message="Upload clean-room execution-verified NusaCode-Bench (train 2160, val 240, test 360)",
    )
    print(f"[publish_dataset_hf] Uploaded https://huggingface.co/datasets/{REPO_ID}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
