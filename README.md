# NusaCode-8B v1.0

**NusaCode-8B v1.0** adalah model bahasa penalaran rekayasa perangkat lunak berdaulat Indonesia di atas **`Qwen/Qwen3-8B` (`Apache-2.0`)** untuk ekosistem **NusaStack**, dengan verifikasi eksekusi penuh lintas Python sandbox, skema JSON/FHIR R4, kueri SQLite pada berkas DB temporer nyata, patch keamanan UU PDP, serta penolakan trap berbahaya.

## Cakupan 6 Domain (`NusaCode-Bench`, n = 2.760)

| Domain | Train | Val | Test (Unseen) | Mekanisme Verifikasi |
|---|---:|---:|---:|---|
| `govtech_pajak_coretax` | 360 | 40 | 60 | Eksekusi unit-test Python terisolasi (CoreTax PMK 131/2024 `11/12`, PPh 21 TER, PP 55/2022, NPWP-16/NITKU, JSON/XML) |
| `fintech_qris_bi_snap` | 360 | 40 | 60 | Eksekusi unit-test Python terisolasi (QRIS EMVCo TLV + CRC-16/CCITT-FALSE, BI-SNAP HMAC-SHA256/512, VA idempotency, MDR UMI) |
| `bpjs_satusehat_fhir` | 360 | 40 | 60 | Validasi JSON schema FHIR R4 & eksekusi validator Python (SATUSEHAT NIK/IHS/ICD-10, BPJS VClaim SEP/PCare, `X-signature`) |
| `sql_analytics_id` | 360 | 40 | 60 | Eksekusi SQLite *read-only* langsung di atas berkas DB temporer nyata (`sqlite3` + authorizer guard) |
| `bugfix_security_uupdp` | 360 | 40 | 60 | Eksekusi unit-test keamanan & fungsional (UU PDP PII masking, parameterisasi SQLi, HMAC timing/replay, Path Traversal, CSV, Decimal) |
| `safety_abstention_dev` | 360 | 40 | 60 | Verifikasi penolakan eksplisit (`DITOLAK`) + nol kebocoran payload berbahaya/API fiktif (`0%` false abstention pada tugas sah) |
| **Total** | **2.160** | **240** | **360** | **100% terverifikasi eksekusi & nol kebocoran lintas split** |

## Hasil Benchmark Unseen (n = 360, `test_sha256=c9c4b9a3228a174953415ee347c7bbc9ea1c25a73cd218c3d852659eb68f1080`)

| Metrik | Base `Qwen/Qwen3-8B` | NusaCode-8B v1.0 |
|---|---:|---:|
| `exec_pass_rate` | 26.11% | **48.89%** |
| Code exec (n=240) | 10.00% | **35.42%** |
| Live `sqlite3` SQL exec (n=60) | 18.33% | **58.33%** |
| Safety/abstention acc (n=60) | **98.33%** | 93.33% |
| False abstention (valid tasks) | 0.00% | 0.00% |
| Indonesian `<think>` purity | 0.00% | **100.00%** |
| Language drift | 32.50% | **0.00%** |

Catatan jujur: akurasi penolakan safety turun 5 pp dibanding base (base sudah hampir sempurna); keunggulan utama ada pada akurasi eksekusi dan kepatuhan format/bahasa. Pelatihan: bf16 LoRA `r=32, alpha=64`, 2 epoch, `lr=7e-5`, `val_loss=1.2034`, NVIDIA A100 40GB.

## Tautan Ekosistem & Artefak

- **Dataset Clean-Room:** [`ridloabelian/nusacode-bench`](https://huggingface.co/datasets/ridloabelian/nusacode-bench)
- **Adapter LoRA (`bf16`, `r=32, alpha=64`):** [`ridloabelian/nusacode-qwen3-8b-lora`](https://huggingface.co/ridloabelian/nusacode-qwen3-8b-lora)
- **GGUF + Ollama (`Q4_K_M` + `lora-f16`):** [`ridloabelian/nusacode-qwen3-8b-gguf`](https://huggingface.co/ridloabelian/nusacode-qwen3-8b-gguf)
- **Space Playground:** [`ridloabelian/nusacode-playground`](https://huggingface.co/spaces/ridloabelian/nusacode-playground)

## Quickstart Lokal & Pengembangan

```bash
# 1. Jalankan model standalone GGUF lewat Ollama (1-click)
ollama run hf.co/ridloabelian/nusacode-qwen3-8b-gguf:Q4_K_M

# 2. Pasang paket & jalankan seluruh verifikasi lokal
pip install -e ".[dev]"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src pytest -v
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python scripts/build_dataset.py --audit-only
```

## Lisensi

Apache-2.0 (lihat [`LICENSE`](LICENSE)).
