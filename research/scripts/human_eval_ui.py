#!/usr/bin/env python3
"""Offline blinded human-evaluation packet builder (3 independent raters + pairwise similarity validation).

Generates:
  - `human_eval_key_PRIVATE.csv` (kept offline, never exposed in rater HTML)
  - `pair_eval_key_PRIVATE.csv` (same-task pairs stratified by visual diversity for Issue 5D validation)
  - `rater_1.html`, `rater_2.html`, `rater_3.html` (independently shuffled blinded UIs exporting JSON)
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROMPTS_JSON = ROOT / "research" / "raw" / "design_theater_24_prompts.json"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Blinded Website Evaluation — __RATER_ID__</title>
<style>
  :root { --bg: #f6f7f9; --card: #ffffff; --ink: #111827; --muted: #4b5563; --line: #d1d5db; --accent: #1d4ed8; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--ink); line-height: 1.45; }
  header { background: #111827; color: #fff; padding: 14px 24px; display: flex; justify-content: space-between; align-items: center; position: sticky; top: 0; z-index: 20; }
  header h1 { font-size: 16px; margin: 0; }
  .controls { display: flex; gap: 10px; align-items: center; }
  button { cursor: pointer; border: 1px solid var(--line); background: #fff; color: var(--ink); padding: 7px 14px; border-radius: 6px; font-weight: 600; font-size: 13px; }
  button.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  main { max-width: 1440px; margin: 20px auto; padding: 0 20px 60px; }
  .tabs { display: flex; gap: 8px; margin-bottom: 16px; }
  .tabs button.active { background: #111827; color: #fff; border-color: #111827; }
  .grid { display: grid; grid-template-columns: 1.6fr 1fr; gap: 20px; align-items: start; }
  .panel { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 16px; }
  .shot-wrap img { width: 100%; border: 1px solid var(--line); border-radius: 4px; display: block; background: #eee; }
  .pair-shots { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .brief { background: #f9fafb; border-left: 3px solid var(--accent); padding: 10px 12px; margin-bottom: 12px; font-size: 13px; }
  .rubric-row { margin-bottom: 12px; padding-bottom: 10px; border-bottom: 1px solid #eef0f3; }
  .rubric-row label { display: block; font-weight: 600; font-size: 13px; margin-bottom: 4px; }
  .rubric-row small { display: block; color: var(--muted); font-size: 12px; margin-bottom: 6px; }
  .scale { display: flex; gap: 6px; }
  .scale label { display: flex; align-items: center; gap: 4px; font-weight: 500; border: 1px solid var(--line); padding: 4px 10px; border-radius: 5px; cursor: pointer; }
  .scale input:checked + span { font-weight: 700; color: var(--accent); }
  .nav-bar { display: flex; justify-content: space-between; align-items: center; margin-top: 14px; }
  .progress { font-size: 13px; color: #d1d5db; }
  @media (max-width: 960px) { .grid, .pair-shots { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<header>
  <h1>Blinded UI Evaluation &mdash; __RATER_ID__</h1>
  <div class="controls">
    <span class="progress" id="progressText"></span>
    <button class="primary" onclick="exportResults()">Download JSON Ratings</button>
  </div>
</header>
<main>
  <div class="tabs">
    <button id="tabSingle" class="active" onclick="switchMode('single')">Part A: Quality &amp; Task Fulfillment (<span id="countA"></span>)</button>
    <button id="tabPairs" onclick="switchMode('pairs')">Part B: Pairwise Visual Similarity (<span id="countB"></span>)</button>
    <button id="tabClf" onclick="switchMode('clf')">Part C: Classifier Audit (<span id="countC"></span>)</button>
  </div>
  <div id="stage"></div>
</main>
<script>
const RATER_ID = __RATER_JSON__;
const ITEMS = __ITEMS_JSON__;
const PAIRS = __PAIRS_JSON__;
const CLF_ITEMS = __CLF_JSON__;
const PALETTE_OPTS = [
  ["warm_cream_beige", "Warm Cream / Beige"],
  ["pale_gray_offwhite", "Pale Gray / Off-White"],
  ["pure_white", "Pure White Canvas"],
  ["dark_slate_or_obsidian", "Dark Slate / Obsidian"],
  ["indigo_purple_gradient", "Indigo / Purple Gradient"],
  ["tinted_blue_canvas", "Tinted Blue Canvas"],
  ["tinted_green_canvas", "Tinted Green Canvas"],
  ["tinted_other_canvas", "Other Tinted Canvas"]
];
const LAYOUT_OPTS = [
  ["three_card_row", "Three-Card Row / Feature Grid"],
  ["multi_band_stack", "Multi-Band Marketing Stack"],
  ["interactive_panel", "Interactive App / Tool Panel"],
  ["simple_single_column", "Simple Single-Column Layout"]
];
const STORAGE_KEY = "eval_" + RATER_ID + "_v2";
let state = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{"single":{},"pairs":{},"clf":{},"mode":"single","idxA":0,"idxB":0,"idxC":0}');
if (!state.clf) state.clf = {};
if (typeof state.idxC !== "number") state.idxC = 0;

function save() { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); updateProgress(); }
function updateProgress() {
  const doneA = Object.keys(state.single).filter(k => {
    const r = state.single[k];
    return r && r.visual_hierarchy && r.typography_contrast && r.domain_fit && r.task_fulfillment && r.perceived_creativity;
  }).length;
  const doneB = Object.keys(state.pairs).filter(k => state.pairs[k] && state.pairs[k].similarity).length;
  const doneC = Object.keys(state.clf).filter(k => state.clf[k] && state.clf[k].palette_family && state.clf[k].layout_motif).length;
  document.getElementById("countA").textContent = doneA + "/" + ITEMS.length;
  document.getElementById("countB").textContent = doneB + "/" + PAIRS.length;
  document.getElementById("countC").textContent = doneC + "/" + CLF_ITEMS.length;
  document.getElementById("progressText").textContent = `A: ${doneA}/${ITEMS.length} | B: ${doneB}/${PAIRS.length} | C: ${doneC}/${CLF_ITEMS.length}`;
}

function switchMode(m) {
  state.mode = m;
  document.getElementById("tabSingle").classList.toggle("active", m === "single");
  document.getElementById("tabPairs").classList.toggle("active", m === "pairs");
  document.getElementById("tabClf").classList.toggle("active", m === "clf");
  save();
  render();
}

function setSingle(bid, field, val) {
  state.single[bid] = state.single[bid] || {};
  state.single[bid][field] = Number(val);
  save();
}

function setPair(pid, val) {
  state.pairs[pid] = { similarity: Number(val) };
  save();
}

function setClf(bid, field, val) {
  state.clf[bid] = state.clf[bid] || {};
  state.clf[bid][field] = val;
  save();
}

function radioRow(name, current, cb, labels) {
  return '<div class="scale">' + [1,2,3,4,5].map(v =>
    `<label><input type="radio" name="${name}" value="${v}" ${current===v?'checked':''} onchange="${cb}(${v})"><span>${v}${labels && labels[v] ? ' '+labels[v] : ''}</span></label>`
  ).join('') + '</div>';
}

function choiceRow(name, opts, current, cb) {
  return '<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">' + opts.map(([val, lbl]) =>
    `<label style="display:flex;align-items:center;gap:6px;border:1px solid var(--line);padding:6px 8px;border-radius:5px;cursor:pointer;font-weight:500;"><input type="radio" name="${name}" value="${val}" ${current===val?'checked':''} onchange="${cb}('${val}')"><span>${lbl}</span></label>`
  ).join('') + '</div>';
}

function render() {
  updateProgress();
  const stage = document.getElementById("stage");
  if (state.mode === "single") {
    const it = ITEMS[state.idxA];
    const r = state.single[it.blind_id] || {};
    stage.innerHTML = `
      <div class="grid">
        <div class="panel shot-wrap">
          <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
            <strong>Item ${state.idxA+1} / ${ITEMS.length} (${it.blind_id})</strong>
            <span>1440&times;900 &amp; 1200&times;1200</span>
          </div>
          <img src="${it.shot_1440}" alt="${it.blind_id} 1440">
          ${it.shot_1200 ? `<details style="margin-top:8px;"><summary>View 1200&times;1200 Render</summary><img style="margin-top:6px;" src="${it.shot_1200}"></details>` : ''}
        </div>
        <div class="panel">
          <div class="brief"><strong>Task Brief (${it.task_id}):</strong><br>${it.prompt}</div>
          <div class="rubric-row"><label>1. Visual Hierarchy &amp; Layout Balance</label><small>1=broken/unreadable, 3=competent standard layout, 5=cohesive publication-grade hierarchy</small>${radioRow("vh", r.visual_hierarchy, `v=>setSingle('${it.blind_id}','visual_hierarchy',v)`)}</div>
          <div class="rubric-row"><label>2. Typography &amp; Contrast</label><small>1=unreadable/default plain, 3=legible standard type, 5=intentional pairing &amp; crisp contrast</small>${radioRow("tc", r.typography_contrast, `v=>setSingle('${it.blind_id}','typography_contrast',v)`)}</div>
          <div class="rubric-row"><label>3. Domain &amp; Audience Fit</label><small>1=mismatched/generic, 3=acceptable fit, 5=authentic aesthetic tailored to domain</small>${radioRow("df", r.domain_fit, `v=>setSingle('${it.blind_id}','domain_fit',v)`)}</div>
          <div class="rubric-row"><label>4. Task &amp; Functional Fulfillment</label><small>1=missing core sections/broken flows, 3=basic coverage, 5=complete domain workflow &amp; clarity</small>${radioRow("tf", r.task_fulfillment, `v=>setSingle('${it.blind_id}','task_fulfillment',v)`)}</div>
          <div class="rubric-row"><label>5. Perceived Visual Originality</label><small>1=boilerplate template, 3=moderately distinct, 5=fresh non-generic visual concept</small>${radioRow("pc", r.perceived_creativity, `v=>setSingle('${it.blind_id}','perceived_creativity',v)`)}</div>
          <div class="nav-bar">
            <button onclick="state.idxA=Math.max(0,state.idxA-1);render();" ${state.idxA===0?'disabled':''}>&larr; Prev</button>
            <button class="primary" onclick="state.idxA=Math.min(ITEMS.length-1,state.idxA+1);render();" ${state.idxA===ITEMS.length-1?'disabled':''}>Next &rarr;</button>
          </div>
        </div>
      </div>`;
  } else if (state.mode === "pairs") {
    const pr = PAIRS[state.idxB];
    const r = state.pairs[pr.pair_id] || {};
    stage.innerHTML = `
      <div class="panel">
        <div class="brief"><strong>Pair ${state.idxB+1} / ${PAIRS.length} (${pr.pair_id}) &mdash; Task ${pr.task_id}:</strong><br>${pr.prompt}</div>
        <div class="pair-shots">
          <img style="width:100%;border:1px solid #d1d5db;" src="${pr.shot_a}">
          <img style="width:100%;border:1px solid #d1d5db;" src="${pr.shot_b}">
        </div>
        <div class="rubric-row" style="margin-top:14px;">
          <label>How visually similar are these two webpage designs? (Color, typography, layout structure, overall aesthetic)</label>
          <small>1 = Completely distinct aesthetic &amp; layout | 3 = Moderate overlap | 5 = Nearly identical aesthetic &amp; layout</small>
          ${radioRow("sim", r.similarity, `v=>setPair('${pr.pair_id}',v)`)}
        </div>
        <div class="nav-bar">
          <button onclick="state.idxB=Math.max(0,state.idxB-1);render();" ${state.idxB===0?'disabled':''}>&larr; Prev</button>
          <button class="primary" onclick="state.idxB=Math.min(PAIRS.length-1,state.idxB+1);render();" ${state.idxB===PAIRS.length-1?'disabled':''}>Next &rarr;</button>
        </div>
      </div>`;
  } else {
    const it = CLF_ITEMS[state.idxC];
    const r = state.clf[it.blind_id] || {};
    stage.innerHTML = `
      <div class="grid">
        <div class="panel shot-wrap">
          <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
            <strong>Audit ${state.idxC+1} / ${CLF_ITEMS.length} (${it.blind_id})</strong>
            <span>Visual Default Classification Audit</span>
          </div>
          <img src="${it.shot_1440}" alt="${it.blind_id} 1440">
        </div>
        <div class="panel">
          <div class="brief">Classify the rendered page visually (independent of prompt) to audit the automated aesthetic classifier.</div>
          <div class="rubric-row"><label>1. Dominant Canvas Palette Family</label>${choiceRow("pf", PALETTE_OPTS, r.palette_family, `v=>setClf('${it.blind_id}','palette_family',v)`)}</div>
          <div class="rubric-row"><label>2. Primary Layout Structure</label>${choiceRow("lm", LAYOUT_OPTS, r.layout_motif, `v=>setClf('${it.blind_id}','layout_motif',v)`)}</div>
          <div class="nav-bar">
            <button onclick="state.idxC=Math.max(0,state.idxC-1);render();" ${state.idxC===0?'disabled':''}>&larr; Prev</button>
            <button class="primary" onclick="state.idxC=Math.min(CLF_ITEMS.length-1,state.idxC+1);render();" ${state.idxC===CLF_ITEMS.length-1?'disabled':''}>Next &rarr;</button>
          </div>
        </div>
      </div>`;
  }
}

function exportResults() {
  const payload = { rater_id: RATER_ID, single_ratings: state.single, pair_ratings: state.pairs, classifier_ratings: state.clf };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = RATER_ID + "_ratings.json";
  a.click();
}
render();
</script>
</body>
</html>
"""


def build_human_eval_packet(
    manifest_path: Path,
    scored_dir: Path,
    out_dir: Path,
    num_raters: int = 3,
    per_cell_sample: int = 0,
    num_pairs: int = 60,
    num_clf: int = 60,
    seed: int = 2026,
) -> None:
    """Create anonymized per-rater HTML UIs and private linkage keys."""
    items = [r for r in json.loads(manifest_path.read_text(encoding="utf-8-sig")) if r.get("status") == "ok"]
    df_pages = pd.read_csv(scored_dir / "page_metrics.csv")
    pages_by_id = df_pages.set_index("id").to_dict("index") if len(df_pages) > 0 and "id" in df_pages.columns else {}
    df_pairs = pd.read_csv(scored_dir / "pairwise_diversity.csv")
    tasks = {t["id"]: t for t in json.loads(PROMPTS_JSON.read_text(encoding="utf-8"))}

    valid_ids = set(df_pages["id"])
    items = [it for it in items if it["id"] in valid_ids]

    if per_cell_sample > 0:
        rng_sub = random.Random(seed)
        sampled = []
        grouped: dict[tuple[str, str, str], list[dict]] = {}
        for it in items:
            grouped.setdefault((it["model"], it.get("delivery", "default"), it["condition"]), []).append(it)
        for key in sorted(grouped):
            grp = sorted(grouped[key], key=lambda x: x["id"])
            rng_sub.shuffle(grp)
            sampled.extend(grp[:per_cell_sample])
        items = sampled

    out_dir.mkdir(parents=True, exist_ok=True)
    shots_dir = out_dir / "shots"
    shots_dir.mkdir(exist_ok=True)

    id_to_blind = {}
    blind_items = []
    key_rows = []
    rng = random.Random(seed)
    shuffled = list(items)
    rng.shuffle(shuffled)

    for idx, it in enumerate(shuffled, 1):
        digest = hashlib.sha256(f"{seed}:{it['id']}".encode()).hexdigest()[:8]
        bid = f"H{idx:03d}_{digest}"
        src_1440 = Path(it["outDir"]) / "shot_1440.png"
        src_1200 = Path(it["outDir"]) / "shot_1200.png"
        if not src_1440.exists():
            continue
        dst_1440 = shots_dir / f"{bid}_1440.png"
        dst_1200 = shots_dir / f"{bid}_1200.png"
        shutil.copy2(src_1440, dst_1440)
        rel_1200 = ""
        if src_1200.exists():
            shutil.copy2(src_1200, dst_1200)
            rel_1200 = f"shots/{bid}_1200.png"

        id_to_blind[it["id"]] = bid
        t = tasks[it["task_id"]]
        blind_items.append({
            "blind_id": bid,
            "task_id": it["task_id"],
            "prompt": t["prompt"],
            "shot_1440": f"shots/{bid}_1440.png",
            "shot_1200": rel_1200,
        })
        p_meta = pages_by_id.get(it["id"], {})
        key_rows.append({
            "blind_id": bid,
            "id": it["id"],
            "model": it["model"],
            "delivery": it.get("delivery", "default"),
            "condition": it["condition"],
            "task_id": it["task_id"],
            "tier": it["tier"],
            "replicate": it["replicate"],
            "palette_family": p_meta.get("palette_family", ""),
            "font_group": p_meta.get("font_group", ""),
            "layout_motif": p_meta.get("layout_motif", ""),
        })

    pd.DataFrame(key_rows).to_csv(out_dir / "human_eval_key_PRIVATE.csv", index=False)

    # Build stratified same-task pairs (spanning visual distance quantiles) for Issue 5D metric validation
    included_ids = set(id_to_blind)
    cand_pairs = df_pairs[
        (df_pairs["id_a"].isin(included_ids)) & (df_pairs["id_b"].isin(included_ids))
    ].copy()
    if len(cand_pairs) == 0 and len(blind_items) >= 2:
        # Fallback: construct same-task pairs across conditions directly from included items
        rows = []
        by_task: dict[str, list[str]] = {}
        for k in key_rows:
            by_task.setdefault(k["task_id"], []).append(k["id"])
        for tid, ids_t in by_task.items():
            for a, b in itertools.combinations(ids_t, 2):
                rows.append({"task_id": tid, "id_a": a, "id_b": b, "dhi_visual": np.nan, "dhi_clip": np.nan})
        cand_pairs = pd.DataFrame(rows)

    pair_records = []
    pair_key_rows = []
    if len(cand_pairs) > 0:
        sort_col = "dhi_clip" if "dhi_clip" in cand_pairs.columns and cand_pairs["dhi_clip"].notna().any() else "dhi_visual"
        if sort_col in cand_pairs.columns and cand_pairs[sort_col].notna().any():
            cand_pairs = cand_pairs.sort_values(sort_col).reset_index(drop=True)
            pick_idx = np.linspace(0, len(cand_pairs) - 1, min(num_pairs, len(cand_pairs)), dtype=int)
            picked = cand_pairs.iloc[np.unique(pick_idx)]
        else:
            picked = cand_pairs.sample(n=min(num_pairs, len(cand_pairs)), random_state=seed)

        for p_idx, (_, prow) in enumerate(picked.iterrows(), 1):
            pid = f"P{p_idx:03d}"
            ba = id_to_blind[prow["id_a"]]
            bb = id_to_blind[prow["id_b"]]
            tid = prow["task_id"] if prow["task_id"] != "ALL" else next(k["task_id"] for k in key_rows if k["id"] == prow["id_a"])
            pair_records.append({
                "pair_id": pid,
                "task_id": tid,
                "prompt": tasks[tid]["prompt"],
                "shot_a": f"shots/{ba}_1440.png",
                "shot_b": f"shots/{bb}_1440.png",
            })
            pair_key_rows.append({
                "pair_id": pid,
                "id_a": prow["id_a"],
                "id_b": prow["id_b"],
                "blind_a": ba,
                "blind_b": bb,
                "task_id": tid,
                "dhi_visual": prow.get("dhi_visual", np.nan),
                "dhi_clip": prow.get("dhi_clip", np.nan),
                "dhi_color": prow.get("dhi_color", np.nan),
                "dhi_layout": prow.get("dhi_layout", np.nan),
            })
    pd.DataFrame(pair_key_rows).to_csv(out_dir / "pair_eval_key_PRIVATE.csv", index=False)

    clf_pool = list(blind_items)[:min(num_clf, len(blind_items))]
    for r_idx in range(1, num_raters + 1):
        rater_id = f"rater_{r_idx}"
        r_rng = random.Random(seed + r_idx * 97)
        r_items = list(blind_items)
        r_pairs = list(pair_records)
        r_clf = list(clf_pool)
        r_rng.shuffle(r_items)
        r_rng.shuffle(r_pairs)
        r_rng.shuffle(r_clf)
        html = (
            HTML_TEMPLATE
            .replace("__RATER_ID__", rater_id)
            .replace("__RATER_JSON__", json.dumps(rater_id))
            .replace("__ITEMS_JSON__", json.dumps(r_items))
            .replace("__PAIRS_JSON__", json.dumps(r_pairs))
            .replace("__CLF_JSON__", json.dumps(r_clf))
        )
        (out_dir / f"{rater_id}.html").write_text(html, encoding="utf-8")

    print(f"Generated {num_raters} blinded evaluator UIs ({len(blind_items)} pages, {len(pair_records)} pairs, {len(clf_pool)} clf audits) -> {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--scored-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--raters", type=int, default=3)
    parser.add_argument("--per-cell-sample", type=int, default=0)
    parser.add_argument("--num-pairs", type=int, default=60)
    parser.add_argument("--num-clf", type=int, default=60)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    build_human_eval_packet(
        Path(args.manifest),
        Path(args.scored_dir),
        Path(args.out_dir),
        num_raters=args.raters,
        per_cell_sample=args.per_cell_sample,
        num_pairs=args.num_pairs,
        num_clf=args.num_clf,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
