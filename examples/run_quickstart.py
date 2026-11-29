#!/usr/bin/env python3
"""Normalize a bundled music catalog, validate its joins, and report D1-D5."""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples" / "reviewer_quickstart_data"


def run(*args: str | Path) -> None:
    cmd = [sys.executable, *map(str, args)]
    print("+ " + shlex.join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def main(default_output: Path = ROOT / "runs" / "quickstart") -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=default_output)
    args = parser.parse_args()
    out = args.output_dir.resolve()
    normalized = out / "normalized"
    diagnostics = out / "diagnostics"
    run(
        "examples/minimal_adapter.py",
        "--input-csv", DATA / "sid_codes.csv",
        "--output-dir", normalized,
        "--method", "mini_music_export",
        "--dataset", "mini_music",
    )

    metadata_path = normalized / "item_metadata.parquet"
    interactions_path = normalized / "interactions.parquet"
    pd.read_csv(DATA / "item_metadata.csv").to_parquet(metadata_path, index=False)
    pd.read_csv(DATA / "interactions.csv").to_parquet(interactions_path, index=False)

    probe_args = [
        "--sid-assignments", normalized / "sid_assignments.parquet",
        "--item-metadata", metadata_path,
        "--interactions", interactions_path,
        "--d3-top-k", "2",
        "--d3-max-pair-events", "1000",
    ]
    preflight_json = out / "preflight_summary.json"
    run("-m", "sidinspector.preflight", *probe_args, "--output-json", preflight_json, "--run-metric-smoke")
    run("-m", "sidinspector.metrics", *probe_args, "--output-dir", diagnostics)

    d2 = pd.read_csv(diagnostics / "d2_collision.csv")
    d3 = pd.read_csv(diagnostics / "d3_alignment.csv")
    d5 = pd.read_csv(diagnostics / "d5a_deployment_cost.csv")
    full_collision_rate = d2["full_collision_rate"].iloc[0]
    d3_depth1 = d3[d3["prefix_depth"] == 1].iloc[0]
    d5_row = d5.iloc[0]

    print("\nQuickstart summary")
    print(f"- preflight: {preflight_json}")
    print(f"- D1-D5 reports: {diagnostics}")
    print(f"- D2 full aliasing rate: {full_collision_rate:.3f}")
    print(f"- D3 depth-1 weighted co-occurrence recall: {d3_depth1['weighted_collab_prefix_recall']:.3f}")
    print(f"- D5 active prefix counts: {d5_row['prefix_counts']}")


if __name__ == "__main__":
    main()
