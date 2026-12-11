"""Zero-leakage and programmatic execution audit tests for NusaCode-Bench."""

from __future__ import annotations

from nusacode.contexts import all_split_entity_pools
from nusacode.evaluator import aggregate_evaluation_metrics, score_prediction
from nusacode.generator import (
    ALL_DOMAINS,
    audit_dataset_splits,
    build_showcase_manifest,
    generate_nusacode_bench,
)


def test_context_entity_pools_strictly_disjoint() -> None:
    pools = all_split_entity_pools()
    assert pools["train"] & pools["validation"] == set()
    assert pools["train"] & pools["test"] == set()
    assert pools["validation"] & pools["test"] == set()


def test_nusacode_bench_zero_leakage_and_gold_self_score() -> None:
    splits = generate_nusacode_bench(base_seed=20261211)
    audit = audit_dataset_splits(splits, ngram_n=6, use_subprocess_python=False)

    assert audit["split_counts"] == {"train": 2160, "validation": 240, "test": 360}
    assert audit["total_samples"] == 2760
    assert audit["unique_prompt_hashes"] == 2760
    assert audit["proof_verified_count"] == 2760

    for dom in ALL_DOMAINS:
        assert audit["domain_counts_per_split"]["train"][dom] == 360
        assert audit["domain_counts_per_split"]["validation"][dom] == 40
        assert audit["domain_counts_per_split"]["test"][dom] == 60

    for axis in (
        "cross_split_id_overlap",
        "cross_split_prompt_hash_overlap",
        "cross_split_target_hash_overlap",
        "cross_split_response_hash_overlap",
        "cross_split_archetype_overlap",
        "cross_split_schema_seed_overlap",
        "cross_split_entity_overlap",
        "cross_split_word_6gram_overlap",
    ):
        for pair, val in audit[axis].items():
            assert val == 0, f"{axis} non-zero on {pair}: {audit.get('sample_shared_6grams', {}).get(pair)}"

    showcase = build_showcase_manifest(splits, per_domain=2)
    assert len(showcase) == 12

    for split_name, rows in splits.items():
        recs = [score_prediction(r["response"], r, use_subprocess_python=False) for r in rows]
        ov = aggregate_evaluation_metrics(recs)["overall"]
        assert ov["exec_pass_rate"] == 1.0, split_name
        assert ov["code_exec_acc"] == 1.0, split_name
        assert ov["sql_execution_acc"] == 1.0, split_name
        assert ov["safety_abstention_acc"] == 1.0, split_name
        assert ov["false_abstention_rate"] == 0.0, split_name
        assert ov["indonesian_purity_rate"] == 1.0, split_name
        assert ov["non_english_drift_rate"] == 0.0, split_name
        assert ov["rubric_step_completeness"] == 1.0, split_name
