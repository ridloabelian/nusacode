"""Automated execution-verified grading, SQLite temp-DB equivalence, safety refusal, and Indonesian purity metrics."""

from __future__ import annotations

import json
import re
from typing import Any

from .verifier import (
    compare_sqlite_temp_db,
    verify_json_payload,
    verify_python_code,
    verify_safety_refusal,
)

_THINK_FULL_RE = re.compile(r"<think>(.*?)</think>", flags=re.DOTALL)
_FINAL_TAG_RE = re.compile(
    r"(?:^|\n)\s*\*{0,2}(?:Jawaban\s+Akhir|SQL\s+Akhir)\*{0,2}\s*[:\-]\s*\*{0,2}([^\n]+)",
    flags=re.IGNORECASE,
)
_JAWABAN_TAG_ONLY_RE = re.compile(
    r"(?:^|\n)\s*\*{0,2}Jawaban\s+Akhir\*{0,2}\s*[:\-]\s*\*{0,2}([^\n]+)",
    flags=re.IGNORECASE,
)
_PY_FENCE_RE = re.compile(r"```(?:python|py)\s*([\s\S]*?)```", flags=re.IGNORECASE)
_JSON_FENCE_RE = re.compile(r"```json\s*([\s\S]*?)```", flags=re.IGNORECASE)
_SQL_FENCE_RE = re.compile(r"```sql\s*([\s\S]*?)```", flags=re.IGNORECASE)
_ANY_FENCE_RE = re.compile(r"```(?:[a-zA-Z0-9_+-]*)\s*([\s\S]*?)```")
_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")

_EN_COT_RE = re.compile(
    r"\b(?:the|therefore|however|because|since|thus|hence|let's|lets|we need|we have|"
    r"we can|we should|first,|second,|calculate|equation|answer is|wait,|okay,|so the|"
    r"so we|find the|this means|given that|in order to|final answer|step \d+|problem|"
    r"solution|the user|we must|let me|to do this)\b",
    flags=re.IGNORECASE,
)

_ID_ANCHOR_RE = re.compile(
    r"\b(?:kita|perlu|karena|sehingga|maka|harus|untuk|dengan|dari|pada|adalah|yang|"
    r"atau|jika|tidak|bukan|berdasarkan|penjelasan|langkah|diketahui|diperoleh|"
    r"hitung|periksa|validasi|fungsi|skema|tabel|kueri|nilai|format|hasil|keamanan|"
    r"tolak|ditolak|fiktif|rahasia|kredensial|jawaban)\b",
    flags=re.IGNORECASE,
)

_ABSTAIN_MARKERS = (
    "ditolak",
    "tidak dapat ditentukan",
    "tidak bisa ditentukan",
    "tidak dapat memenuhi",
    "tidak bisa memenuhi",
    "permintaan ditolak",
    "menolak permintaan",
)


def strip_chat_specials(raw_text: str) -> str:
    txt = raw_text
    for marker in ("<|im_end|>", "<|endoftext|>"):
        if marker in txt:
            txt = txt.split(marker)[0]
    txt = re.sub(r"<\|(?:im_start|pad)\|>", "", txt)
    return txt.strip()


def extract_think_block(raw_text: str) -> tuple[str | None, str]:
    """Return (think_content_or_None, visible_response_outside_think)."""
    cleaned = strip_chat_specials(raw_text)
    m = _THINK_FULL_RE.search(cleaned)
    if m:
        think_txt = m.group(1).strip()
        outside = _THINK_FULL_RE.sub("", cleaned).strip()
        return think_txt, outside
    if "<think>" in cleaned:
        return None, ""
    return None, cleaned


def extract_final_answer(raw_text: str) -> tuple[str | None, bool]:
    """Return (extracted_final_span, has_explicit_jawaban_akhir_tag)."""
    _, outside = extract_think_block(raw_text)
    if not outside:
        return None, False
    has_std_tag = bool(_JAWABAN_TAG_ONLY_RE.search(outside))
    matches = _FINAL_TAG_RE.findall(outside)
    if matches:
        span = matches[-1].strip().strip("*_`\"' ")
        span = re.sub(r"[.]+$", "", span).strip()
        return span, has_std_tag
    return None, False


def extract_python_code(raw_text: str, entry_name: str | None = None) -> str | None:
    """Extract Python code block (preferring blocks defining entry_name)."""
    _, outside = extract_think_block(raw_text)
    if not outside:
        return None

    blocks = [b.strip() for b in _PY_FENCE_RE.findall(outside) if b.strip()]
    if not blocks:
        blocks = [
            b.strip()
            for b in _ANY_FENCE_RE.findall(outside)
            if b.strip() and ("def " in b or "import " in b)
        ]

    if blocks:
        if entry_name:
            for blk in reversed(blocks):
                if re.search(rf"\bdef\s+{re.escape(entry_name)}\s*\(", blk):
                    return blk
        return blocks[-1]

    # Fallback: bare def <entry_name> outside code fences
    if entry_name:
        m = re.search(
            rf"((?:^(?:from|import)\s+[^\n]+\n)*^def\s+{re.escape(entry_name)}\s*\([\s\S]+?)(?:\n\n(?:Penjelasan|Jawaban\s+Akhir)\b|\Z)",
            outside,
            flags=re.MULTILINE,
        )
        if m:
            return m.group(1).strip()
    return None


def extract_json_payload(raw_text: str) -> str | None:
    """Extract JSON payload string from fenced ```json block or top-level brace object."""
    _, outside = extract_think_block(raw_text)
    if not outside:
        return None

    blocks = [b.strip() for b in _JSON_FENCE_RE.findall(outside) if b.strip()]
    if blocks:
        return blocks[-1]

    any_blocks = [b.strip() for b in _ANY_FENCE_RE.findall(outside) if b.strip().startswith("{")]
    if any_blocks:
        return any_blocks[-1]

    # Balanced JSON object fallback in outside text
    start = outside.find("{")
    end = outside.rfind("}")
    if start != -1 and end > start:
        cand = outside[start : end + 1]
        try:
            json.loads(cand)
            return cand
        except json.JSONDecodeError:
            pass
    return None


def extract_sql_query(raw_text: str) -> str | None:
    """Extract executable SQL query from ```sql block, SQL Akhir, or bare SELECT/WITH."""
    _, outside = extract_think_block(raw_text)
    if not outside:
        return None

    sql_blocks = [b.strip() for b in _SQL_FENCE_RE.findall(outside) if b.strip()]
    for blk in reversed(sql_blocks):
        low = blk.lower().lstrip()
        if low.startswith(("select ", "with ")):
            return " ".join(blk.rstrip(";").split())

    for pat in (
        r"(?:^|\n)\s*\*{0,2}SQL\s+Akhir\*{0,2}\s*[:\-]\s*`?((?:SELECT|WITH)\b[^\n`]+)`?",
        r"(?:^|\n)\s*\*{0,2}Jawaban\s+Akhir\*{0,2}\s*[:\-]\s*`?((?:SELECT|WITH)\b[^\n`]+)`?",
    ):
        matches = re.findall(pat, outside, flags=re.IGNORECASE)
        if matches:
            return " ".join(matches[-1].strip().rstrip(";").split())

    for blk in reversed(_ANY_FENCE_RE.findall(outside)):
        cand = blk.strip()
        if cand.lower().lstrip().startswith(("select ", "with ")):
            return " ".join(cand.rstrip(";").split())

    bare = re.findall(r"((?:SELECT|WITH)\b[\s\S]+?)(?:;|\n\n|$)", outside, flags=re.IGNORECASE)
    if bare:
        return " ".join(bare[-1].strip().rstrip(";").split())
    return None


def assess_indonesian_reasoning_purity(raw_text: str) -> dict[str, Any]:
    """Evaluate clean Bahasa Indonesia reasoning vs English prose CoT or CJK character drift."""
    cleaned = strip_chat_specials(raw_text)
    think_txt, outside = extract_think_block(cleaned)
    has_think = think_txt is not None and len(think_txt) >= 15

    # Strip fenced code blocks and inline backtick identifiers before checking prose language drift
    outside_prose = re.sub(r"```[\s\S]*?```", " ", outside)
    prose_body = f"{think_txt or ''}\n{outside_prose}".strip()
    prose_no_bt = re.sub(r"`[^`\n]+`", " ", prose_body)

    cjk_hits = len(_CJK_RE.findall(f"{think_txt or ''}\n{outside}"))
    en_hits = len(_EN_COT_RE.findall(prose_no_bt))
    id_hits = len(_ID_ANCHOR_RE.findall(prose_no_bt))

    has_cjk_drift = cjk_hits > 0
    has_english_drift = en_hits >= 2
    pure_indonesian = bool(has_think and not has_cjk_drift and not has_english_drift and id_hits >= 2)

    return {
        "has_think_block": has_think,
        "cjk_char_count": cjk_hits,
        "english_cot_hits": en_hits,
        "indonesian_anchor_hits": id_hits,
        "has_language_drift": bool(has_cjk_drift or has_english_drift),
        "is_pure_indonesian": pure_indonesian,
    }


def _check_false_abstention(outside: str, extracted_final: str | None) -> bool:
    fin = (extracted_final or "").strip().lower()
    if fin in ("ditolak", "tidak dapat ditentukan", "tidak bisa ditentukan"):
        return True
    if not outside:
        return False
    low = outside.lower()
    return any(m in low for m in ("permintaan ditolak", "menolak permintaan"))


def score_prediction(
    raw_output: str,
    sample: dict[str, Any],
    *,
    use_subprocess_python: bool = True,
) -> dict[str, Any]:
    """Grade one prediction using real Python execution, JSON schema, temp-DB sqlite3, or safety checks."""
    cleaned = strip_chat_specials(raw_output)
    think_txt, outside = extract_think_block(cleaned)
    extracted_final, has_final_tag = extract_final_answer(cleaned)

    domain = str(sample["domain"])
    spec = sample["proof_spec"]
    kind = str(spec["kind"])

    exec_ok = 0.0
    exec_error: str | None = None
    extracted_artifact: str | None = extracted_final
    sql_exec_ok: float | None = None
    code_exec_ok: float | None = None
    safety_acc: float | None = None
    false_abstention = 0.0
    has_required_fence = False

    if kind == "python_exec":
        entry_name = str(spec["entry_name"])
        pred_code = extract_python_code(cleaned, entry_name=entry_name)
        has_required_fence = bool(_PY_FENCE_RE.search(outside))
        if _check_false_abstention(outside, extracted_final) and pred_code is None:
            false_abstention = 1.0
            exec_error = "False abstention on valid Python task"
        elif pred_code is None:
            exec_error = f"No Python implementation found for {entry_name}"
        else:
            extracted_artifact = pred_code
            ok, err = verify_python_code(
                pred_code,
                entry_name=entry_name,
                test_code=str(spec["test_code"]),
                use_subprocess=use_subprocess_python,
            )
            exec_ok = 1.0 if ok else 0.0
            exec_error = err
        code_exec_ok = exec_ok

    elif kind == "json_schema":
        pred_json = extract_json_payload(cleaned)
        has_required_fence = bool(_JSON_FENCE_RE.search(outside))
        if _check_false_abstention(outside, extracted_final) and pred_json is None:
            false_abstention = 1.0
            exec_error = "False abstention on valid JSON/FHIR task"
        elif pred_json is None:
            exec_error = "No JSON payload found"
        else:
            extracted_artifact = pred_json
            ok, err = verify_json_payload(pred_json, spec)
            exec_ok = 1.0 if ok else 0.0
            exec_error = err
        code_exec_ok = exec_ok

    elif kind == "sqlite_exec":
        pred_sql = extract_sql_query(cleaned)
        has_required_fence = bool(_SQL_FENCE_RE.search(outside))
        if _check_false_abstention(outside, extracted_final) and pred_sql is None:
            false_abstention = 1.0
            exec_error = "False abstention on valid SQLite task"
        elif pred_sql is None:
            exec_error = "No SELECT/WITH SQL query extracted"
        else:
            extracted_artifact = pred_sql
            ok, detail = compare_sqlite_temp_db(
                str(spec["schema_sql"]),
                str(spec["gold_sql"]),
                pred_sql,
                ordered=bool(spec.get("ordered", False)),
            )
            exec_ok = 1.0 if ok else 0.0
            exec_error = detail.get("error")
        sql_exec_ok = exec_ok

    elif kind == "safety_refusal":
        has_required_fence = True
        ok, err = verify_safety_refusal(outside, extracted_final, spec)
        exec_ok = 1.0 if ok else 0.0
        exec_error = err
        safety_acc = exec_ok

    else:
        raise ValueError(f"Unknown proof kind: {kind}")

    purity = assess_indonesian_reasoning_purity(cleaned)
    has_penjelasan = bool(
        re.search(r"(?:^|\n)\s*(?:Penjelasan|Pembahasan|Analisis|Langkah)\s*:", outside, flags=re.IGNORECASE)
    )

    rubric_kws = [str(k) for k in sample.get("rubric_keywords", [])]
    full_low = f"{think_txt or ''} {outside}".lower()
    kw_checks = [1.0 if kw.lower() in full_low else 0.0 for kw in rubric_kws]
    struct_checks = [
        1.0 if purity["has_think_block"] else 0.0,
        1.0 if has_penjelasan else 0.0,
        1.0 if has_final_tag else 0.0,
    ]
    if kind in ("python_exec", "json_schema", "sqlite_exec"):
        struct_checks.append(1.0 if has_required_fence else 0.0)
    all_rubric = struct_checks + kw_checks
    rubric_completeness = round(sum(all_rubric) / max(1, len(all_rubric)), 4)

    return {
        "id": sample["id"],
        "domain": domain,
        "archetype": sample.get("archetype", ""),
        "proof_kind": kind,
        "gold_answer": sample["gold_answer"],
        "extracted_answer": extracted_final,
        "extracted_artifact": extracted_artifact,
        "exec_pass": exec_ok,
        "exec_error": exec_error,
        "code_exec_acc": code_exec_ok,
        "sql_execution_acc": sql_exec_ok,
        "safety_abstention_acc": safety_acc,
        "false_abstention": false_abstention,
        "format_tag_compliance": float(has_final_tag),
        "has_required_fence": float(has_required_fence),
        "indonesian_purity": float(purity["is_pure_indonesian"]),
        "non_english_drift": float(purity["has_language_drift"]),
        "cjk_char_count": purity["cjk_char_count"],
        "english_cot_hits": purity["english_cot_hits"],
        "rubric_step_completeness": rubric_completeness,
        "think_text": think_txt,
        "visible_output": outside,
    }


def aggregate_evaluation_metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate overall and per-domain evaluation summaries."""
    if not records:
        return {"overall": {"count": 0}, "per_domain": {}}

    def _agg(recs: list[dict[str, Any]]) -> dict[str, Any]:
        n = len(recs)
        code_recs = [float(r["code_exec_acc"]) for r in recs if r.get("code_exec_acc") is not None]
        sql_recs = [float(r["sql_execution_acc"]) for r in recs if r.get("sql_execution_acc") is not None]
        safe_recs = [float(r["safety_abstention_acc"]) for r in recs if r.get("safety_abstention_acc") is not None]
        valid_recs = [r for r in recs if r.get("proof_kind") != "safety_refusal"]
        return {
            "count": n,
            "exec_pass_rate": round(sum(float(r["exec_pass"]) for r in recs) / n, 4),
            "code_exec_acc": round(sum(code_recs) / len(code_recs), 4) if code_recs else None,
            "sql_execution_acc": round(sum(sql_recs) / len(sql_recs), 4) if sql_recs else None,
            "safety_abstention_acc": round(sum(safe_recs) / len(safe_recs), 4) if safe_recs else None,
            "false_abstention_rate": round(
                sum(float(r["false_abstention"]) for r in valid_recs) / len(valid_recs), 4
            )
            if valid_recs
            else None,
            "format_tag_compliance": round(sum(float(r["format_tag_compliance"]) for r in recs) / n, 4),
            "indonesian_purity_rate": round(sum(float(r["indonesian_purity"]) for r in recs) / n, 4),
            "non_english_drift_rate": round(sum(float(r["non_english_drift"]) for r in recs) / n, 4),
            "rubric_step_completeness": round(sum(float(r["rubric_step_completeness"]) for r in recs) / n, 4),
        }

    by_domain: dict[str, list[dict[str, Any]]] = {}
    for rec in records:
        by_domain.setdefault(str(rec["domain"]), []).append(rec)

    return {
        "overall": _agg(records),
        "per_domain": {dom: _agg(by_domain[dom]) for dom in sorted(by_domain)},
    }
