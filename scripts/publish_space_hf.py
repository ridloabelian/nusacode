#!/usr/bin/env python3
"""Publish NusaCode-8B Space Playground to Hugging Face Spaces (spaces/ridloabelian/nusacode-playground)."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from huggingface_hub import HfApi, get_token

SPACE_ID = "ridloabelian/nusacode-playground"


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish NusaCode-8B Playground to HF Spaces")
    parser.add_argument("--space-dir", type=Path, default=Path("space_playground"))
    args = parser.parse_args()

    space_dir = args.space_dir.resolve()
    required = [
        space_dir / "README.md",
        space_dir / "index.html",
        space_dir / "styles.css",
        space_dir / "app.js",
        space_dir / "data" / "eval_metrics.json",
        space_dir / "data" / "showcase_samples.json",
    ]
    for fpath in required:
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing required Space file: {fpath}")

    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_HUB_TOKEN") or get_token()
    if not token:
        raise RuntimeError("HF token missing; run inside /usr/local/bin/vault-env or login via bin/hf")

    api = HfApi(token=token)
    api.create_repo(
        repo_id=SPACE_ID,
        repo_type="space",
        space_sdk="static",
        private=False,
        exist_ok=True,
    )
    api.upload_folder(
        folder_path=str(space_dir),
        repo_id=SPACE_ID,
        repo_type="space",
        commit_message="Deploy NusaCode-8B v1.0 interactive Indonesian software engineering benchmark playground",
    )
    print(f"[publish_space_hf] Deployed https://huggingface.co/spaces/{SPACE_ID}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
