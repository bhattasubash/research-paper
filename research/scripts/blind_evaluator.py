#!/usr/bin/env python3
"""Blinded quality evaluation helper.

1. Strips model and condition identifiers from runs and assigns deterministic shuffled blind IDs.
2. Packages anonymized screenshots (`shot_1440.png`, `shot_1200.png`) + task prompt into `blind_manifest.json`.
3. Supports evaluating each blinded screenshot via a fresh isolated `agy` multimodal call (seeing ONLY the
   rendered screenshots and the original Design Theater task prompt — never the condition, SKILL.md, or HTML source
   labels) to score Visual Hierarchy, Typography/Contrast, Domain Fit, and Functional Completeness (1-5 each).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import shutil
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(r"c:\Users\SUBASH\Desktop\research paper")
PROMPTS_JSON = ROOT / "research" / "raw" / "design_theater_24_prompts.json"


def create_blind_packet(run_manifest: Path, blind_dir: Path, seed: int = 2026) -> Path:
    items = [r for r in json.loads(run_manifest.read_text(encoding="utf-8")) if r.get("status") == "ok"]
    tasks = {t["id"]: t for t in json.loads(PROMPTS_JSON.read_text(encoding="utf-8"))}

    blind_dir.mkdir(parents=True, exist_ok=True)
    shots_dir = blind_dir / "shots"
    shots_dir.mkdir(exist_ok=True)

    rng = random.Random(seed)
    indices = list(range(len(items)))
    rng.shuffle(indices)

    key_rows = []
    blind_items = []
    for order, idx in enumerate(indices, 1):
        it = items[idx]
        digest = hashlib.sha256(f"{seed}:{it['id']}".encode()).hexdigest()[:8]
        blind_id = f"B{order:03d}_{digest}"
        src_1440 = Path(it["outDir"]) / "shot_1440.png"
        src_1200 = Path(it["outDir"]) / "shot_1200.png"
        if not src_1440.exists():
            continue
        dst_1440 = shots_dir / f"{blind_id}_1440.png"
        dst_1200 = shots_dir / f"{blind_id}_1200.png"
        shutil.copy2(src_1440, dst_1440)
        if src_1200.exists():
            shutil.copy2(src_1200, dst_1200)

        t = tasks[it["task_id"]]
        blind_items.append({
            "blind_id": blind_id,
            "task_id": it["task_id"],
            "tier": it["tier"],
            "prompt": t["prompt"],
            "uxprinciple": t.get("uxprinciple"),
            "shot_1440": str(dst_1440),
            "shot_1200": str(dst_1200),
        })
        key_rows.append({
            "blind_id": blind_id,
            "id": it["id"],
            "model": it["model"],
            "condition": it["condition"],
            "task_id": it["task_id"],
            "tier": it["tier"],
            "replicate": it["replicate"],
        })

    (blind_dir / "blind_manifest.json").write_text(json.dumps(blind_items, indent=2), encoding="utf-8")
    pd.DataFrame(key_rows).to_csv(blind_dir / "blind_key_PRIVATE.csv", index=False)
    print(f"Created blinded packet: {len(blind_items)} items -> {blind_dir}")
    return blind_dir / "blind_manifest.json"


def score_blind_batch_with_agy(blind_manifest: Path, out_csv: Path, model_id: str = "gemini-4-hydrogen-low") -> None:
    """Score blinded screenshots in fresh isolated agy turns (only sees blind screenshots + task prompt)."""
    items = json.loads(blind_manifest.read_text(encoding="utf-8"))
    key_df = pd.read_csv(blind_manifest.parent / "blind_key_PRIVATE.csv")
    done = {}
    if out_csv.exists():
        for _, row in pd.read_csv(out_csv).iterrows():
            done[row["blind_id"]] = row.to_dict()

    eval_work = blind_manifest.parent / "_eval_sandbox"
    eval_work.mkdir(exist_ok=True)

    for it in items:
        bid = it["blind_id"]
        if bid in done:
            continue
        # Stage only the single blind screenshot inside sandbox so evaluator has zero access to other artifacts.
        for f in eval_work.glob("*.png"):
            f.unlink()
        target_png = eval_work / f"{bid}_1440.png"
        shutil.copy2(it["shot_1440"], target_png)

        rubric_prompt = (
            f"Inspect ONLY the rendered webpage screenshot `{target_png.name}` in this directory using `read_file`. "
            "Do not read any other files. Rate how well this rendered homepage fulfills the following user brief on 4 independent 1-5 scales "
            "(1=poor/broken, 3=competent/standard, 5=strong/publication-grade craft):\n"
            "1) visual_hierarchy (1-5): layout balance, whitespace, section clarity, focal point\n"
            "2) typography_contrast (1-5): legible type scale, crisp contrast, clean spacing\n"
            "3) domain_fit (1-5): aesthetic tone and visual direction fit the stated business/audience\n"
            "4) functional_completeness (1-5): covers requested sections, navigation, and interactive cues\n"
            "5) pas_adherence (0.0, 0.5, or 1.0): fraction of implied UX principles clearly satisfied visually\n"
            f"User brief: {it['prompt']}\n\n"
            'Return ONLY valid JSON: {"visual_hierarchy":int,"typography_contrast":int,"domain_fit":int,"functional_completeness":int,"pas_adherence":float,"notes":"short 1-sentence justification"}'
        )
        proc = subprocess.run(
            [
                "agy",
                f"--model={model_id}",
                "--disable-slash-commands",
                "--mode=plan",
                "--dangerously-skip-permissions",
                "--output-format=json",
                "--print-timeout=60s",
                f"--print={rubric_prompt}",
            ],
            cwd=str(eval_work),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
        )
        raw = proc.stdout.strip()
        try:
            outer = json.loads(raw.splitlines()[-1]) if raw else {}
            resp_txt = outer.get("response", "")
            start = resp_txt.find("{")
            end = resp_txt.rfind("}")
            parsed = json.loads(resp_txt[start:end + 1]) if start >= 0 and end > start else {}
        except Exception:
            parsed = {}

        if "visual_hierarchy" in parsed:
            mean_q = (
                parsed["visual_hierarchy"]
                + parsed["typography_contrast"]
                + parsed["domain_fit"]
                + parsed["functional_completeness"]
            ) / 4.0
            done[bid] = {
                "blind_id": bid,
                "visual_hierarchy": parsed["visual_hierarchy"],
                "typography_contrast": parsed["typography_contrast"],
                "domain_fit": parsed["domain_fit"],
                "functional_completeness": parsed["functional_completeness"],
                "blind_quality_score": mean_q,
                "blind_pas_score": float(parsed.get("pas_adherence", 0.5)),
                "notes": str(parsed.get("notes", ""))[:200],
            }
            df_out = pd.DataFrame(list(done.values()))
            df_merged = df_out.merge(key_df[["blind_id", "id"]], on="blind_id", how="left")
            df_merged.to_csv(out_csv, index=False)
            print(f"  [BLIND] {bid}: Q={mean_q:.2f}, PAS={done[bid]['blind_pas_score']}", flush=True)
        else:
            print(f"  [BLIND] {bid}: PARSE_FAIL", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("prepare")
    p1.add_argument("--manifest", required=True)
    p1.add_argument("--blind-dir", required=True)
    p1.add_argument("--seed", type=int, default=2026)

    p2 = sub.add_parser("score")
    p2.add_argument("--blind-manifest", required=True)
    p2.add_argument("--out-csv", required=True)
    p2.add_argument("--model", default="gemini-4-hydrogen-low")

    args = parser.parse_args()
    if args.cmd == "prepare":
        create_blind_packet(Path(args.manifest), Path(args.blind_dir), args.seed)
    else:
        score_blind_batch_with_agy(Path(args.blind_manifest), Path(args.out_csv), args.model)


if __name__ == "__main__":
    main()
