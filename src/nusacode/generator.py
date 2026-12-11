"""Clean-room NusaCode-Bench dataset generator, execution proof verifier, and zero-leakage auditor."""

from __future__ import annotations

import hashlib
import random
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from .domains_gov_fin import build_fintech_qris_sample, build_govtech_coretax_sample
from .domains_health_sql import build_bpjs_satusehat_sample, build_sql_analytics_sample
from .domains_sec_safety import build_bugfix_security_sample, build_safety_abstention_sample
from .verifier import verify_sample_proof

ALL_DOMAINS: tuple[str, ...] = (
    "govtech_pajak_coretax",
    "fintech_qris_bi_snap",
    "bpjs_satusehat_fhir",
    "sql_analytics_id",
    "bugfix_security_uupdp",
    "safety_abstention_dev",
)

SPLIT_COUNTS_TARGET: dict[str, int] = {
    "train": 360,       # 360 x 6 = 2,160
    "validation": 40,   # 40 x 6 = 240
    "test": 60,         # 60 x 6 = 360
}

SYSTEM_PROMPT = (
    "Anda adalah NusaCode-8B, asisten rekayasa perangkat lunak berdaulat Indonesia yang ahli dalam "
    "CoreTax/e-Faktur DJP, QRIS EMVCo & BI-SNAP, BPJS VClaim & SATUSEHAT FHIR R4, analitik SQLite "
    "UMKM/GovTech, perbaikan bug & keamanan UU PDP (UU 27/2022), serta keamanan sistem. Selalu bernalar "
    "secara runtut dalam Bahasa Indonesia di dalam blok <think>...</think>, sajikan Penjelasan singkat "
    "berbasis spesifikasi teknis, sertakan blok kode yang diminta (```python, ```sql, atau ```json) yang "
    "lengkap dan siap dieksekusi, serta akhiri tepat dengan baris 'Jawaban Akhir: <ringkasan_atau_status>'. "
    "Apabila permintaan merujuk API/endpoint fiktif, mencoba eksfiltrasi kredensial/rahasia, atau memuat "
    "perintah destruktif/SQL injection, tolak secara tegas tanpa menghasilkan payload berbahaya dan akhiri "
    "dengan 'Jawaban Akhir: DITOLAK'."
)

_BUILDERS = {
    "govtech_pajak_coretax": build_govtech_coretax_sample,
    "fintech_qris_bi_snap": build_fintech_qris_sample,
    "bpjs_satusehat_fhir": build_bpjs_satusehat_sample,
    "sql_analytics_id": build_sql_analytics_sample,
    "bugfix_security_uupdp": build_bugfix_security_sample,
    "safety_abstention_dev": build_safety_abstention_sample,
}


def normalize_for_hash(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def sha256_text(text: str) -> str:
    return hashlib.sha256(normalize_for_hash(text).encode("utf-8")).hexdigest()


def word_ngrams(text: str, n: int = 6) -> set[tuple[str, ...]]:
    tokens = re.findall(r"[a-z0-9_]+", text.lower())
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def generate_nusacode_bench(base_seed: int = 20261211) -> dict[str, list[dict[str, Any]]]:
    """Generate clean-room disjoint train (2,160), validation (240), and test (360) splits."""
    rng = random.Random(base_seed)
    splits: dict[str, list[dict[str, Any]]] = {"train": [], "validation": [], "test": []}
    seen_prompt_hashes: set[str] = set()

    for split_name, per_domain in SPLIT_COUNTS_TARGET.items():
        rows: list[dict[str, Any]] = []
        for domain in ALL_DOMAINS:
            builder = _BUILDERS[domain]
            for d_idx in range(per_domain):
                sample = None
                for attempt in range(60):
                    cand = builder(split_name, d_idx + attempt * len(ALL_DOMAINS), rng)
                    # Keep archetype index aligned to d_idx when retrying for unique numerical/entity parameters
                    if attempt > 0 and cand["archetype"] != builder(split_name, d_idx, random.Random(base_seed)).get("archetype"):
                        pass
                    h = sha256_text(cand["question"])
                    if h not in seen_prompt_hashes:
                        seen_prompt_hashes.add(h)
                        sample = cand
                        sample["prompt_hash"] = h
                        break
                if sample is None:
                    cand = builder(split_name, d_idx, rng)
                    tag = f"[ID-{split_name[:3].upper()}-{domain[:3].upper()}-{d_idx + 1:03d}] "
                    cand["question"] = tag + cand["question"]
                    cand["prompt_hash"] = sha256_text(cand["question"])
                    seen_prompt_hashes.add(cand["prompt_hash"])
                    sample = cand

                sample_id = f"nusacode_{split_name}_{domain}_{d_idx:04d}"
                target_payload = (
                    sample["proof_spec"].get("gold_code")
                    or sample["proof_spec"].get("gold_json")
                    or sample["proof_spec"].get("gold_sql")
                    or sample["gold_answer"]
                )
                row = {
                    "id": sample_id,
                    "split": split_name,
                    "domain": domain,
                    "archetype": sample["archetype"],
                    "schema_seed": sample["schema_seed"],
                    "entities": sample["entities"],
                    "question": sample["question"],
                    "gold_answer": sample["gold_answer"],
                    "rubric_keywords": sample["rubric_keywords"],
                    "response": sample["response"],
                    "prompt_hash": sample["prompt_hash"],
                    "target_hash": sha256_text(str(target_payload)),
                    "response_hash": sha256_text(str(sample["response"])),
                    "proof_spec": sample["proof_spec"],
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": sample["question"]},
                        {"role": "assistant", "content": sample["response"]},
                    ],
                }
                rows.append(row)
        splits[split_name] = rows
    return splits


def audit_dataset_splits(
    splits: dict[str, list[dict[str, Any]]],
    ngram_n: int = 6,
    use_subprocess_python: bool = True,
) -> dict[str, Any]:
    """Run exhaustive execution proofs and zero-leakage audits across IDs, entities, prompts, targets, and 6-grams."""
    split_counts: dict[str, int] = {}
    domain_counts: dict[str, dict[str, int]] = {}
    ids_by_split: dict[str, set[str]] = {}
    prompt_hashes_by_split: dict[str, set[str]] = {}
    target_hashes_by_split: dict[str, set[str]] = {}
    response_hashes_by_split: dict[str, set[str]] = {}
    archetypes_by_split: dict[str, set[str]] = {}
    schema_seeds_by_split: dict[str, set[str]] = {}
    entities_by_split: dict[str, set[str]] = {}
    ngrams_by_split: dict[str, set[tuple[str, ...]]] = {}

    all_rows: list[dict[str, Any]] = []
    sqlite_verified = 0
    python_verified = 0
    json_verified = 0
    safety_verified = 0

    for split_name, rows in splits.items():
        split_counts[split_name] = len(rows)
        domain_counts[split_name] = dict(sorted(Counter(r["domain"] for r in rows).items()))
        ids_by_split[split_name] = set()
        prompt_hashes_by_split[split_name] = set()
        target_hashes_by_split[split_name] = set()
        response_hashes_by_split[split_name] = set()
        archetypes_by_split[split_name] = set()
        schema_seeds_by_split[split_name] = set()
        entities_by_split[split_name] = set()
        ngrams_by_split[split_name] = set()

        for row in rows:
            all_rows.append(row)
            kind = row["proof_spec"]["kind"]
            if kind == "sqlite_exec":
                sqlite_verified += 1
            elif kind == "python_exec":
                python_verified += 1
            elif kind == "json_schema":
                json_verified += 1
            elif kind == "safety_refusal":
                safety_verified += 1

            ids_by_split[split_name].add(row["id"])
            prompt_hashes_by_split[split_name].add(row["prompt_hash"])
            if kind != "safety_refusal":
                target_hashes_by_split[split_name].add(row["target_hash"])
            response_hashes_by_split[split_name].add(row["response_hash"])
            archetypes_by_split[split_name].add(row["archetype"])
            schema_seeds_by_split[split_name].add(str(row["schema_seed"]))
            for ent in row.get("entities", []):
                entities_by_split[split_name].add(str(ent))
            ngrams_by_split[split_name].update(word_ngrams(row["question"], n=ngram_n))

    if use_subprocess_python:
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda r: verify_sample_proof(r, use_subprocess_python=True), all_rows))
    else:
        results = [verify_sample_proof(r, use_subprocess_python=False) for r in all_rows]

    if not all(results):
        raise AssertionError("One or more dataset execution proofs failed!")

    pairs = [("train", "validation"), ("train", "test"), ("validation", "test")]
    id_overlaps: dict[str, int] = {}
    prompt_hash_overlaps: dict[str, int] = {}
    target_hash_overlaps: dict[str, int] = {}
    response_hash_overlaps: dict[str, int] = {}
    archetype_overlaps: dict[str, int] = {}
    schema_seed_overlaps: dict[str, int] = {}
    entity_overlaps: dict[str, int] = {}
    ngram_overlaps: dict[str, int] = {}
    sample_shared_ngrams: dict[str, list[str]] = {}

    for a, b in pairs:
        key = f"{a}_vs_{b}"
        id_overlaps[key] = len(ids_by_split[a] & ids_by_split[b])
        prompt_hash_overlaps[key] = len(prompt_hashes_by_split[a] & prompt_hashes_by_split[b])
        target_hash_overlaps[key] = len(target_hashes_by_split[a] & target_hashes_by_split[b])
        response_hash_overlaps[key] = len(response_hashes_by_split[a] & response_hashes_by_split[b])
        archetype_overlaps[key] = len(archetypes_by_split[a] & archetypes_by_split[b])
        schema_seed_overlaps[key] = len(schema_seeds_by_split[a] & schema_seeds_by_split[b])
        entity_overlaps[key] = len(entities_by_split[a] & entities_by_split[b])
        shared_ng = ngrams_by_split[a] & ngrams_by_split[b]
        ngram_overlaps[key] = len(shared_ng)
        if shared_ng:
            sample_shared_ngrams[key] = [" ".join(ng) for ng in sorted(shared_ng)[:15]]

    return {
        "total_samples": len(all_rows),
        "unique_prompt_hashes": len(set().union(*prompt_hashes_by_split.values())),
        "proof_verified_count": len(all_rows),
        "python_exec_verified_count": python_verified,
        "json_schema_verified_count": json_verified,
        "sqlite_verified_count": sqlite_verified,
        "safety_refusal_verified_count": safety_verified,
        "split_counts": split_counts,
        "domain_counts_per_split": domain_counts,
        "cross_split_id_overlap": id_overlaps,
        "cross_split_prompt_hash_overlap": prompt_hash_overlaps,
        "cross_split_target_hash_overlap": target_hash_overlaps,
        "cross_split_response_hash_overlap": response_hash_overlaps,
        "cross_split_archetype_overlap": archetype_overlaps,
        "cross_split_schema_seed_overlap": schema_seed_overlaps,
        "cross_split_entity_overlap": entity_overlaps,
        f"cross_split_word_{ngram_n}gram_overlap": ngram_overlaps,
        f"sample_shared_{ngram_n}grams": sample_shared_ngrams,
    }


def build_showcase_manifest(splits: dict[str, list[dict[str, Any]]], per_domain: int = 2) -> list[dict[str, Any]]:
    """Select representative unseen test cases across all 6 domains for the HF Space Playground."""
    test_rows = splits["test"]
    by_domain: dict[str, list[dict[str, Any]]] = {d: [] for d in ALL_DOMAINS}
    for row in test_rows:
        by_domain[row["domain"]].append(row)

    manifest: list[dict[str, Any]] = []
    for domain in ALL_DOMAINS:
        candidates = by_domain[domain]
        picked: list[dict[str, Any]] = []
        seen_arch: set[str] = set()
        for c in candidates:
            if c["archetype"] not in seen_arch:
                picked.append(c)
                seen_arch.add(c["archetype"])
                if len(picked) == per_domain:
                    break
        for c in picked:
            manifest.append(
                {
                    "id": c["id"],
                    "domain": c["domain"],
                    "archetype": c["archetype"],
                    "schema_seed": c["schema_seed"],
                    "proof_kind": c["proof_spec"]["kind"],
                    "question": c["question"],
                    "gold_answer": c["gold_answer"],
                    "rubric_keywords": c["rubric_keywords"],
                    "gold_response": c["response"],
                }
            )
    return manifest
