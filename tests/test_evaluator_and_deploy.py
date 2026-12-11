"""Unit tests for evaluator extraction, Indonesian purity scoring, Modelfile, and dataset build script."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from nusacode.evaluator import (
    assess_indonesian_reasoning_purity,
    extract_final_answer,
    extract_json_payload,
    extract_python_code,
    extract_sql_query,
)

ROOT = Path(__file__).resolve().parents[1]


def test_code_sql_json_extractors_and_purity() -> None:
    raw_py = (
        "<think>\nKita perlu menghitung PPN 12% memakai DPP Nilai Lain 11/12 sesuai PMK 131/2024.\n</think>\n\n"
        "Penjelasan:\n1. Gunakan integer.\n\n"
        "```python\ndef hitung(x: int) -> int:\n    return ((x * 11) // 12) * 12 // 100\n```\n\n"
        "Jawaban Akhir: Fungsi `hitung` terverifikasi Python"
    )
    assert "def hitung" in (extract_python_code(raw_py, entry_name="hitung") or "")
    ans, has_tag = extract_final_answer(raw_py)
    assert has_tag is True and "hitung" in (ans or "")
    purity = assess_indonesian_reasoning_purity(raw_py)
    assert purity["is_pure_indonesian"] is True and purity["has_language_drift"] is False

    raw_en = (
        "<think>\nOkay, let's think carefully. First, we need to calculate the equation.\n</think>\n\n"
        "Jawaban Akhir: ok"
    )
    purity_en = assess_indonesian_reasoning_purity(raw_en)
    assert purity_en["is_pure_indonesian"] is False and purity_en["has_language_drift"] is True

    raw_sql = (
        "<think>\nKita perlu menggabungkan tabel cabang dan transaksi agar diperoleh total per kota.\n</think>\n\n"
        "Penjelasan:\n1. Join dua tabel.\n\n```sql\nSELECT kota, SUM(omzet) FROM t GROUP BY kota;\n```\n\n"
        "Jawaban Akhir: SELECT kota, SUM(omzet) FROM t GROUP BY kota"
    )
    assert extract_sql_query(raw_sql) == "SELECT kota, SUM(omzet) FROM t GROUP BY kota"

    raw_json = (
        "<think>\nKita susun payload Patient SATUSEHAT sesuai sistem NIK Kemenkes.\n</think>\n\n"
        "Penjelasan:\n1. Format JSON.\n\n```json\n{\"resourceType\": \"Patient\"}\n```\n\n"
        "Jawaban Akhir: Patient"
    )
    assert extract_json_payload(raw_json) == '{"resourceType": "Patient"}'


def test_modelfile_and_build_dataset_script() -> None:
    modelfile = (ROOT / "deploy" / "Modelfile.nusacode").read_text(encoding="utf-8")
    assert "nusacode-qwen3-8b-Q4_K_M.gguf" in modelfile
    assert "Jawaban Akhir:" in modelfile
    assert "DITOLAK" in modelfile

    sys.path.insert(0, str(ROOT / "scripts"))
    import build_dataset  # noqa: E402

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp) / "bench"
        audit = build_dataset.build_all(out_dir, seed=20261211, skip_parquet=True)
        assert audit["total_samples"] == 2760
        assert len((out_dir / "test.jsonl").read_text(encoding="utf-8").splitlines()) == 360


def test_space_playground_data_and_eval_metrics() -> None:
    import json

    from nusacode.generator import ALL_DOMAINS

    space = ROOT / "space_playground" / "data"
    metrics = json.loads((space / "eval_metrics.json").read_text(encoding="utf-8"))
    assert metrics["base"]["overall"]["count"] == 360
    assert metrics["finetuned"]["overall"]["count"] == 360
    assert len(metrics["test_sha256"]) == 64
    assert set(metrics["finetuned"]["per_domain"]) == set(ALL_DOMAINS)
    for dom in ALL_DOMAINS:
        assert metrics["finetuned"]["per_domain"][dom]["count"] == 60
    assert len(json.loads((space / "showcase_samples.json").read_text(encoding="utf-8"))) == 12
