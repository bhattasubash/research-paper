#!/usr/bin/env python3
"""Merge Track B experiment manifests, probe any unprobed HTML pages, score (incl. CLIP), analyze, and build human eval UI."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "research" / "scripts"
PY = sys.executable


def run_step(cmd: list[str]) -> None:
    print("[STEP]", " ".join(cmd), flush=True)
    proc = subprocess.run(cmd, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Step failed ({proc.returncode}): {' '.join(cmd)}")


def merge_and_score(exp_dirs: list[Path], out_dir: Path, per_cell_human: int = 2, num_pairs: int = 60) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    merged: dict[str, dict] = {}
    for ed in exp_dirs:
        mpath = ed / "manifest.json"
        if not mpath.exists():
            continue
        for rec in json.loads(mpath.read_text(encoding="utf-8")):
            merged[rec["id"]] = rec

    all_recs = list(merged.values())
    all_man = out_dir / "manifest_all.json"
    all_man.write_text(json.dumps(all_recs, indent=2), encoding="utf-8")

    valid_unprobed = [
        r for r in all_recs
        if r.get("status") == "ok"
        and Path(r["htmlPath"]).exists()
        and not (Path(r["outDir"]) / "probe.json").exists()
    ]
    if valid_unprobed:
        probe_man = out_dir / "manifest_to_probe.json"
        probe_man.write_text(json.dumps(valid_unprobed, indent=2), encoding="utf-8")
        run_step(["node", str(SCRIPTS / "dom_probe.mjs"), str(probe_man)])

    valid_all = [r for r in all_recs if r.get("status") == "ok" and (Path(r["outDir"]) / "probe.json").exists()]
    valid_man = out_dir / "manifest_valid.json"
    valid_man.write_text(json.dumps(valid_all, indent=2), encoding="utf-8")

    scored_dir = out_dir / "scored"
    run_step([PY, str(SCRIPTS / "score_pages.py"), "--manifest", str(valid_man), "--out-dir", str(scored_dir)])
    run_step([PY, str(SCRIPTS / "analyze_results.py"), "--scored-dir", str(scored_dir), "--manifest", str(all_man)])

    human_dir = out_dir / "human_eval"
    run_step([
        PY, str(SCRIPTS / "human_eval_ui.py"),
        "--manifest", str(valid_man),
        "--scored-dir", str(scored_dir),
        "--out-dir", str(human_dir),
        "--raters", "3",
        "--per-cell-sample", str(per_cell_human),
        "--num-pairs", str(num_pairs),
    ])
    print(f"Track B merge + probe + CLIP scoring + stats + human UI complete -> {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp-dirs", nargs="+", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--per-cell-human", type=int, default=2)
    parser.add_argument("--num-pairs", type=int, default=60)
    args = parser.parse_args()
    merge_and_score(
        [Path(p) for p in args.exp_dirs],
        Path(args.out_dir),
        per_cell_human=args.per_cell_human,
        num_pairs=args.num_pairs,
    )


if __name__ == "__main__":
    main()
