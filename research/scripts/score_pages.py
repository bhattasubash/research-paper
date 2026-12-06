#!/usr/bin/env python3
"""Deterministic visual, color, layout, Vendi diversity, default-displacement, and hygiene scorer.

Reads generated pages + `<outDir>/probe.json` + `<outDir>/shot_1200.png` and outputs:
  - `page_metrics.csv`: per-page features, default clusters, and objective hygiene checks
  - `pairwise_diversity.csv`: within-(model, condition, prompt) and within-(model, condition) pairwise distances
  - `summary_metrics.json`: aggregated condition/model metrics, Vendi scores, entropies, and displacement shares
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import re
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image

from sampler import check_sampled_adherence


def compute_clip_embeddings(
    id_to_path: dict[str, Path],
    model_name: str = "ViT-B-32",
    pretrained: str = "laion2b_s34b_b79k",
) -> dict[str, np.ndarray]:
    """Compute L2-normalized OpenCLIP visual embeddings for rendered page screenshots."""
    import open_clip
    import torch

    model, _, preprocess = open_clip.create_model_and_transforms(model_name, pretrained=pretrained)
    model.eval()
    out: dict[str, np.ndarray] = {}
    items = list(id_to_path.items())
    batch_size = 16
    with torch.no_grad():
        for start in range(0, len(items), batch_size):
            chunk = items[start:start + batch_size]
            imgs = torch.stack([preprocess(Image.open(p).convert("RGB")) for _, p in chunk])
            feats = model.encode_image(imgs)
            feats = feats / feats.norm(dim=-1, keepdim=True).clamp(min=1e-12)
            vecs = feats.cpu().numpy().astype(np.float32)
            for (pid, _), vec in zip(chunk, vecs):
                out[pid] = vec
    return out


# ---------------------------------------------------------------------------
# Color space & DHI-Color (CIELCh 10x10x36 + circular 1D Wasserstein EMD)
# ---------------------------------------------------------------------------

BINS_L, BINS_C, BINS_H = 10, 10, 36


def compute_cielch_marginals(img_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return normalized marginal histograms (pL, pC, pH) in CIELCh."""
    im = Image.open(img_path).convert("RGB").resize((300, 300), Image.Resampling.BILINEAR)
    rgb = np.asarray(im, dtype=np.float32) / 255.0
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2Lab)
    L = lab[..., 0].ravel()
    a = lab[..., 1].ravel()
    b = lab[..., 2].ravel()
    C = np.clip(np.hypot(a, b), 0.0, 149.999)
    h = np.degrees(np.arctan2(b, a)) % 360.0

    pL, _ = np.histogram(L, bins=BINS_L, range=(0.0, 100.0))
    pC, _ = np.histogram(C, bins=BINS_C, range=(0.0, 150.0))
    pH, _ = np.histogram(h, bins=BINS_H, range=(0.0, 360.0))

    def norm(arr: np.ndarray) -> np.ndarray:
        s = float(arr.sum())
        return (arr / s).astype(np.float64) if s > 0 else np.zeros_like(arr, dtype=np.float64)

    return norm(pL), norm(pC), norm(pH)


def _uniform_emd_1d(p: np.ndarray, q: np.ndarray, span: float) -> float:
    """Exact 1D Wasserstein-1 distance on uniform bins via CDF L1 norm."""
    bin_w = span / float(len(p))
    return float(np.abs(np.cumsum(p - q)).sum() * bin_w)


def circular_hue_emd(p: np.ndarray, q: np.ndarray) -> float:
    """Exact O(B^2) minimum Wasserstein-1 distance over circular [0, 360) hue shifts."""
    bin_w = 360.0 / float(len(p))
    best = float("inf")
    diff = p - q
    for shift in range(len(p)):
        d = float(np.abs(np.cumsum(np.roll(diff, shift))).sum() * bin_w)
        if d < best:
            best = d
    return best


def color_emd_distance(m1: tuple[np.ndarray, np.ndarray, np.ndarray],
                       m2: tuple[np.ndarray, np.ndarray, np.ndarray]) -> float:
    """Mean marginal CIELCh Wasserstein distance across L, C, and circular Hue."""
    dL = _uniform_emd_1d(m1[0], m2[0], 100.0)
    dC = _uniform_emd_1d(m1[1], m2[1], 150.0)
    dH = circular_hue_emd(m1[2], m2[2])
    return float((dL + dC + dH) / 3.0)


# ---------------------------------------------------------------------------
# Visual Feature Embedding & Vendi Score
# ---------------------------------------------------------------------------

def compute_visual_embedding(img_path: Path) -> np.ndarray:
    """Multi-scale perceptual descriptor (centered Lab grid + Sobel edge anisotropy + zero-mean structural layout)."""
    bgr = cv2.imread(str(img_path))
    if bgr is None:
        return np.zeros(432, dtype=np.float32)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    resized = cv2.resize(rgb, (256, 256), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(resized, cv2.COLOR_RGB2Lab).astype(np.float32)
    lab_c = np.stack(
        [lab[:, :, 0] / 255.0 - 0.5, (lab[:, :, 1] - 128.0) / 128.0, (lab[:, :, 2] - 128.0) / 128.0],
        axis=-1,
    )
    gray = cv2.cvtColor(resized, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0

    # 1) 4x4 spatial grid mean/std in centered Lab (96 dims)
    f_lab = []
    step = 64
    for r in range(0, 256, step):
        for c in range(0, 256, step):
            patch = lab_c[r:r + step, c:c + step]
            f_lab.append(patch.mean(axis=(0, 1)))
            f_lab.append(patch.std(axis=(0, 1)))
    v_lab = np.concatenate(f_lab).astype(np.float32)
    n_lab = float(np.linalg.norm(v_lab))
    if n_lab > 0:
        v_lab = v_lab / n_lab

    # 2) Global + quadrant Sobel orientation anisotropy around uniform 1/16 (80 dims)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    ang = np.degrees(np.arctan2(gy, gx)) % 180.0
    boxes = [(0, 256, 0, 256), (0, 128, 0, 128), (0, 128, 128, 256), (128, 256, 0, 128), (128, 256, 128, 256)]
    f_sob = []
    for r0, r1, c0, c1 in boxes:
        hist, _ = np.histogram(ang[r0:r1, c0:c1], bins=16, range=(0.0, 180.0), weights=mag[r0:r1, c0:c1])
        s = float(hist.sum())
        norm_h = (hist / s).astype(np.float32) if s > 0 else np.full(16, 1.0 / 16.0, dtype=np.float32)
        f_sob.append(norm_h - (1.0 / 16.0))
    v_sob = np.concatenate(f_sob).astype(np.float32)
    n_sob = float(np.linalg.norm(v_sob))
    if n_sob > 0:
        v_sob = v_sob / n_sob

    # 3) Zero-mean 16x16 structural luminance map capturing composition contrast (256 dims)
    tiny = cv2.resize(gray, (16, 16), interpolation=cv2.INTER_AREA).ravel()
    v_struct = (tiny - float(tiny.mean())).astype(np.float32)
    n_struct = float(np.linalg.norm(v_struct))
    if n_struct > 0:
        v_struct = v_struct / n_struct

    vec = np.concatenate([v_lab, v_sob, v_struct]).astype(np.float32)
    norm = float(np.linalg.norm(vec))
    return (vec / norm) if norm > 0 else vec


def vendi_score_from_embeddings(embs: np.ndarray) -> float:
    """Friedman & Dieng (2022) Vendi Score: exp(-sum lambda_i log lambda_i) for normalized Gram matrix."""
    n = len(embs)
    if n <= 1:
        return float(n)
    sim = np.clip(embs @ embs.T, -1.0, 1.0)
    K = sim / float(n)
    eigvals = np.linalg.eigvalsh(K)
    eigvals = eigvals[eigvals > 1e-12]
    entropy = -float(np.sum(eigvals * np.log(eigvals)))
    return float(math.exp(entropy))


# ---------------------------------------------------------------------------
# DHI-Layout: Exact Zhang-Shasha Tree Edit Distance
# ---------------------------------------------------------------------------

def prune_tree(node: dict, max_nodes: int = 45) -> dict:
    """Keep top breadth-first layout nodes up to max_nodes so Zhang-Shasha stays O(1) ms."""
    budget = [max_nodes - 1]
    def trim(cur: dict, depth: int) -> dict:
        kids = []
        if depth < 2 and budget[0] > 0:
            for ch in (cur.get("children") or [])[:8]:
                if budget[0] <= 0:
                    break
                budget[0] -= 1
                kids.append(trim(ch, depth + 1))
        return {"label": cur.get("label", "node"), "children": kids}
    return trim(node, 0)


def flatten_postorder(node: dict) -> tuple[list[str], list[int]]:
    """Return (postorder_labels, leftmost_leaf_descendant_indices) for Zhang-Shasha."""
    node = prune_tree(node)
    labels: list[str] = []
    llds: list[int] = []

    def walk(cur: dict) -> int:
        children = cur.get("children") or []
        first_leaf = None
        for ch in children:
            c_left = walk(ch)
            if first_leaf is None:
                first_leaf = c_left
        idx = len(labels)
        labels.append(cur.get("label", "node"))
        l = idx if first_leaf is None else first_leaf
        llds.append(l)
        return l

    walk(node)
    return labels, llds


def keyroots(llds: list[int]) -> list[int]:
    seen = set()
    roots = []
    for i in range(len(llds) - 1, -1, -1):
        if llds[i] not in seen:
            seen.add(llds[i])
            roots.append(i)
    roots.sort()
    return roots


def tree_edit_distance(t1: dict, t2: dict, normalized: bool = True) -> float:
    """Exact Zhang-Shasha (1989) tree edit distance between two layout trees."""
    l1, lld1 = flatten_postorder(t1)
    l2, lld2 = flatten_postorder(t2)
    n1, n2 = len(l1), len(l2)
    if n1 == 0 and n2 == 0:
        return 0.0
    if n1 == 0 or n2 == 0:
        return 1.0 if normalized else float(max(n1, n2))

    kr1 = keyroots(lld1)
    kr2 = keyroots(lld2)
    td = np.zeros((n1, n2), dtype=np.float64)

    for i in kr1:
        for j in kr2:
            i0 = lld1[i]
            j0 = lld2[j]
            m = i - i0 + 1
            n = j - j0 + 1
            fd = np.zeros((m + 1, n + 1), dtype=np.float64)
            for a in range(1, m + 1):
                fd[a, 0] = fd[a - 1, 0] + 1.0
            for b in range(1, n + 1):
                fd[0, b] = fd[0, b - 1] + 1.0
            for a in range(1, m + 1):
                ti = i0 + a - 1
                for b in range(1, n + 1):
                    tj = j0 + b - 1
                    cost_sub = 0.0 if l1[ti] == l2[tj] else 1.0
                    if lld1[ti] == i0 and lld2[tj] == j0:
                        fd[a, b] = min(fd[a - 1, b] + 1.0, fd[a, b - 1] + 1.0, fd[a - 1, b - 1] + cost_sub)
                        td[ti, tj] = fd[a, b]
                    else:
                        p = lld1[ti] - i0
                        q = lld2[tj] - j0
                        fd[a, b] = min(fd[a - 1, b] + 1.0, fd[a, b - 1] + 1.0, fd[p, q] + td[ti, tj])

    raw = float(td[n1 - 1, n2 - 1])
    return raw / float(max(n1, n2)) if normalized else raw


# ---------------------------------------------------------------------------
# Default Signature Classifier (H1 Default Displacement)
# ---------------------------------------------------------------------------

def hex_to_hsl(hex_color: str | None) -> tuple[float, float, float] | None:
    if not hex_color or not re.match(r"^#[0-9a-fA-F]{6}$", hex_color):
        return None
    r, g, b = [int(hex_color[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    mx, mn = max(r, g, b), min(r, g, b)
    l = 0.5 * (mx + mn)
    if mx == mn:
        return 0.0, 0.0, l
    d = mx - mn
    s = d / (2.0 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        h = (g - b) / d + (6.0 if g < b else 0.0)
    elif mx == g:
        h = (b - r) / d + 2.0
    else:
        h = (r - g) / d + 4.0
    return (h * 60.0) % 360.0, s, l


def _rgb_spread(hex_color: str | None) -> int:
    if not hex_color or not re.match(r"^#[0-9a-fA-F]{6}$", hex_color):
        return 0
    vals = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    return max(vals) - min(vals)


def _rel_lum(hex_color: str | None) -> float | None:
    if not hex_color or not re.match(r"^#[0-9a-fA-F]{6}$", hex_color):
        return None
    lin = []
    for i in (1, 3, 5):
        c = int(hex_color[i:i + 2], 16) / 255.0
        lin.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def classify_defaults(probe: dict, html_text: str) -> dict[str, str]:
    """Classify rendered palette, typography, and layout motifs for displacement tracking."""
    style_txt = (probe.get("styleTextSample") or "") + "\n" + html_text[:20000]
    low_style = style_txt.lower()

    body_hex = (probe.get("bodyBg") or "#ffffff").lower()
    hero_hex = (probe.get("heroBg") or body_hex).lower()
    body_lum = float(probe.get("bodyLum") if probe.get("bodyLum") is not None else 1.0)
    hero_lum = _rel_lum(hero_hex)
    pure_whites = ("#ffffff", "#fefefe", "#fdfdfd")
    # If <body> stays default white but the visible above-the-fold hero surface fills with a light off-white/cream
    # tint, treat hero_hex as the dominant rendered canvas so hero-level warm-cream defaults are not misclassified.
    canvas_hex = (
        hero_hex
        if (body_hex in pure_whites and hero_hex not in pure_whites and hero_lum is not None and hero_lum >= 0.80)
        else body_hex
    )
    canvas_hsl = hex_to_hsl(canvas_hex)
    canvas_lum = _rel_lum(canvas_hex)
    if canvas_lum is None:
        canvas_lum = body_lum
    canvas_spread = _rgb_spread(canvas_hex)
    hero_hsl = hex_to_hsl(hero_hex)
    cta_hsl = hex_to_hsl(probe.get("ctaBg"))

    indigo_purple_hits = bool(
        (hero_hsl and 215 <= hero_hsl[0] <= 290 and hero_hsl[1] >= 0.35 and hero_hsl[2] < 0.75)
        or re.search(
            r"(#6366f1|#4f46e5|#7c3aed|#8b5cf6|#a855f7|#9333ea|from-indigo|from-purple|from-violet|indigo|purple|violet)",
            low_style,
        )
    )
    warm_beige_hits = bool(
        canvas_hsl
        and 18 <= canvas_hsl[0] <= 65
        and canvas_hsl[2] >= 0.85
        and canvas_spread >= 2
    )
    is_pure_white = canvas_hex in pure_whites
    is_pale_gray_offwhite = (not is_pure_white) and (not warm_beige_hits) and canvas_lum >= 0.80 and canvas_spread <= 7

    if (body_lum < 0.22 and canvas_hsl is not None and canvas_hsl[2] < 0.20) or (
        probe.get("heroHasGradient") and hero_hsl is not None and hero_hsl[2] < 0.20 and not indigo_purple_hits
    ):
        palette_family = "dark_slate_or_obsidian"
    elif probe.get("heroHasGradient") and indigo_purple_hits:
        palette_family = "indigo_purple_gradient"
    elif warm_beige_hits:
        palette_family = "warm_cream_beige"
    elif is_pale_gray_offwhite:
        palette_family = "pale_gray_offwhite"
    elif is_pure_white and probe.get("cssVarCount", 0) >= 6:
        palette_family = "pure_white_tokenized"
    elif is_pure_white:
        palette_family = "pure_white_plain"
    elif (canvas_hsl and 190 <= canvas_hsl[0] <= 265 and canvas_hsl[1] >= 0.30) or (
        cta_hsl and 190 <= cta_hsl[0] <= 255 and cta_hsl[1] >= 0.35 and canvas_spread > 7
    ):
        palette_family = "tinted_blue_canvas"
    elif (canvas_hsl and 75 <= canvas_hsl[0] <= 170 and canvas_hsl[1] >= 0.25) or (
        cta_hsl and 75 <= cta_hsl[0] <= 170 and cta_hsl[1] >= 0.25 and canvas_spread > 7
    ):
        palette_family = "tinted_green_canvas"
    else:
        palette_family = "tinted_other_canvas"

    h1_font = (probe.get("h1Font") or probe.get("bodyFont") or "").lower()
    font_tokens = [f.strip().strip("'\"") for f in h1_font.split(",") if f.strip()]
    serif_families = [
        "georgia", "times", "playfair", "newsreader", "fraunces", "merriweather",
        "garamond", "lora", "crimson", "baskerville", "cormorant", "palatino",
        "iowan", "book antiqua", "cambria", "didot", "bodoni", "serif",
    ]
    mono_families = ["mono", "consolas", "courier", "jetbrains", "fira code", "ibm plex mono", "monospace"]
    geom_families = ["jakarta", "outfit", "poppins", "dm sans", "bricolage", "montserrat", "sora", "manrope", "work sans", "space grotesk"]
    neutral_sans = ["inter", "arial", "helvetica", "segoe ui", "roboto", "system-ui", "sans-serif", "lato", "open sans", "-apple-system"]

    font_group = "default_system_or_inter"
    for tok in font_tokens:
        if any(f in tok for f in mono_families):
            font_group = "monospace_tech"
            break
        if any(f in tok for f in geom_families):
            font_group = "geometric_display_sans"
            break
        if "sans-serif" not in tok and any(f in tok for f in serif_families):
            font_group = "serif_editorial"
            break
        if any(f in tok for f in neutral_sans):
            font_group = "default_system_or_inter"
            break

    if probe.get("hasThreeCardRow"):
        layout_motif = "three_card_row"
    elif (probe.get("landmarks") or {}).get("section", 0) >= 4:
        layout_motif = "multi_band_stack"
    elif probe.get("interactiveCount", 0) >= 4:
        layout_motif = "interactive_panel"
    else:
        layout_motif = "simple_single_column"

    signature = f"{palette_family}|{font_group}|{layout_motif}"
    return {
        "palette_family": palette_family,
        "font_group": font_group,
        "layout_motif": layout_motif,
        "style_signature": signature,
        "has_indigo_purple": str(indigo_purple_hits).lower(),
        "has_warm_beige": str(warm_beige_hits).lower(),
    }


def distribution_stats(labels: list[str]) -> dict[str, float | str]:
    """Compute top-1 share, top-2 share, Shannon entropy, exp(H), and HHI."""
    n = len(labels)
    if n == 0:
        return {"n": 0, "top1_label": "", "top1_share": 0.0, "top2_share": 0.0, "entropy": 0.0, "effective_styles": 0.0, "hhi": 0.0}
    counts = Counter(labels)
    ordered = counts.most_common()
    probs = [c / n for _, c in ordered]
    top1_label, top1_count = ordered[0]
    top2_count = sum(c for _, c in ordered[:2])
    entropy = -sum(p * math.log(p) for p in probs if p > 0)
    hhi = sum(p * p for p in probs)
    return {
        "n": n,
        "unique_clusters": len(ordered),
        "top1_label": top1_label,
        "top1_share": top1_count / n,
        "top2_share": top2_count / n,
        "entropy": entropy,
        "effective_styles": math.exp(entropy),
        "hhi": hhi,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, help="JSON list of run items with id, model, condition, task_id, tier, htmlPath, outDir")
    parser.add_argument("--out-dir", required=True, help="Output directory for CSV/JSON summary files")
    parser.add_argument("--no-clip", action="store_true", help="Skip OpenCLIP embedding calculation")
    args = parser.parse_args()

    items = json.loads(Path(args.manifest).read_text(encoding="utf-8-sig"))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    page_rows = []
    cache: dict[str, dict] = {}
    shot_paths: dict[str, Path] = {}

    for it in items:
        run_dir = Path(it["outDir"])
        probe_path = run_dir / "probe.json"
        shot_path = run_dir / "shot_1200.png"
        html_path = Path(it["htmlPath"])
        if not (probe_path.exists() and shot_path.exists() and html_path.exists()):
            continue
        probe = json.loads(probe_path.read_text(encoding="utf-8"))
        html_text = html_path.read_text(encoding="utf-8", errors="replace")
        cls = classify_defaults(probe, html_text)
        lm = probe.get("landmarks") or {}
        landmark_cov = sum(1 for k in ("header", "nav", "main", "footer") if lm.get(k, 0) > 0) / 4.0

        render_ok = int(probe.get("wordCount", 0) >= 25)
        no_overflow = int(not probe.get("overflowDesktop", False) and not probe.get("overflowMobile", False))
        h1_vis = int(bool(probe.get("h1VisibleAboveFold", False)))
        contrast_ok = int(probe.get("lowContrastCount", 0) == 0)
        no_broken_img = int(probe.get("brokenImages", 0) == 0)
        no_js_err = int(probe.get("runtimeExceptions", 0) == 0)
        hygiene = (render_ok + no_overflow + h1_vis + contrast_ok + no_broken_img + no_js_err + landmark_cov) / 7.0

        adherence = None
        sampled_cfg_path = run_dir / "sampled_config.json"
        if sampled_cfg_path.exists():
            sampled_cfg = json.loads(sampled_cfg_path.read_text(encoding="utf-8"))
            adherence = check_sampled_adherence(probe, html_text, sampled_cfg)["adherence_score"]

        row = {
            "id": it["id"],
            "model": it["model"],
            "delivery": it.get("delivery", "default"),
            "condition": it["condition"],
            "task_id": it["task_id"],
            "tier": it["tier"],
            "replicate": it.get("replicate", 0),
            "skill_read": int(bool(it.get("skill_read", False))),
            "gate_paused": int(bool(it.get("gate_paused", False))),
            "elapsed_sec": float(it.get("elapsed_sec", 0.0)),
            "html_bytes": len(html_text.encode("utf-8")),
            "word_count": int(probe.get("wordCount", 0)),
            "css_var_count": int(probe.get("cssVarCount", 0)),
            "hero_has_gradient": int(bool(probe.get("heroHasGradient", False))),
            "has_three_card_row": int(bool(probe.get("hasThreeCardRow", False))),
            "interactive_count": int(probe.get("interactiveCount", 0)),
            "interactive_tested": int(probe.get("interactiveTested", 0)),
            "interactive_changed_dom": int(probe.get("interactiveChangedDom", 0)),
            "functional_interaction_rate": float(probe.get("functionalInteractionRate", 0.0)),
            "functional_score": float(probe.get("functionalScore", hygiene)),
            "console_error_count": int(probe.get("consoleErrorCount", 0)),
            "js_errors_after_click": int(probe.get("jsErrorsAfterClick", 0)),
            "broken_links_count": int(probe.get("brokenLinksCount", 0)),
            "bordered_boxes": int(probe.get("borderedBoxes", 0)),
            "low_contrast_count": int(probe.get("lowContrastCount", 0)),
            "overflow_desktop": int(bool(probe.get("overflowDesktop", False))),
            "overflow_mobile": int(bool(probe.get("overflowMobile", False))),
            "h1_visible": h1_vis,
            "landmark_cov": landmark_cov,
            "hygiene_score": hygiene,
            "sampled_adherence": adherence,
            "body_bg": probe.get("bodyBg"),
            "hero_bg": probe.get("heroBg"),
            "cta_bg": probe.get("ctaBg"),
            "h1_font": probe.get("h1Font"),
            **cls,
        }
        page_rows.append(row)
        shot_paths[it["id"]] = shot_path
        cache[it["id"]] = {
            "color": compute_cielch_marginals(shot_path),
            "visual": compute_visual_embedding(shot_path),
            "tree": probe.get("layoutTree") or {"label": "body:L", "children": []},
        }

    if not args.no_clip and shot_paths:
        clip_map = compute_clip_embeddings(shot_paths)
        for pid, vec in clip_map.items():
            cache[pid]["clip"] = vec

    df_pages = pd.DataFrame(page_rows)
    df_pages.to_csv(out_dir / "page_metrics.csv", index=False)

    # Compute pairwise DHI (within same model + delivery + condition + task_id, AND across tasks)
    has_clip = bool(cache and "clip" in next(iter(cache.values())))
    pair_rows = []
    for (model, delivery, cond, task_id), grp in df_pages.groupby(["model", "delivery", "condition", "task_id"]):
        ids = list(grp["id"])
        for a, b in itertools.combinations(ids, 2):
            va, vb = cache[a], cache[b]
            rec = {
                "scope": "within_prompt",
                "model": model,
                "delivery": delivery,
                "condition": cond,
                "task_id": task_id,
                "id_a": a,
                "id_b": b,
                "dhi_visual": 1.0 - float(np.dot(va["visual"], vb["visual"])),
                "dhi_color": color_emd_distance(va["color"], vb["color"]),
                "dhi_layout": tree_edit_distance(va["tree"], vb["tree"], normalized=True),
            }
            if has_clip:
                rec["dhi_clip"] = 1.0 - float(np.dot(va["clip"], vb["clip"]))
            pair_rows.append(rec)

    for (model, delivery, cond), grp in df_pages.groupby(["model", "delivery", "condition"]):
        sub = grp[grp["replicate"] == grp["replicate"].min()]
        ids = list(sub["id"])
        for a, b in itertools.combinations(ids, 2):
            va, vb = cache[a], cache[b]
            rec = {
                "scope": "across_tasks",
                "model": model,
                "delivery": delivery,
                "condition": cond,
                "task_id": "ALL",
                "id_a": a,
                "id_b": b,
                "dhi_visual": 1.0 - float(np.dot(va["visual"], vb["visual"])),
                "dhi_color": color_emd_distance(va["color"], vb["color"]),
                "dhi_layout": tree_edit_distance(va["tree"], vb["tree"], normalized=True),
            }
            if has_clip:
                rec["dhi_clip"] = 1.0 - float(np.dot(va["clip"], vb["clip"]))
            pair_rows.append(rec)

    pair_cols = ["scope", "model", "delivery", "condition", "task_id", "id_a", "id_b", "dhi_visual", "dhi_color", "dhi_layout"]
    if has_clip:
        pair_cols.append("dhi_clip")
    df_pairs = pd.DataFrame(pair_rows, columns=pair_cols)
    df_pairs.to_csv(out_dir / "pairwise_diversity.csv", index=False)

    summary = {}
    wp_vendi_rows = []
    multi_deliv = df_pages["delivery"].nunique() > 1
    for (model, delivery, cond), grp in df_pages.groupby(["model", "delivery", "condition"]):
        embs = np.stack([cache[i]["visual"] for i in grp["id"]])
        vendi_all = vendi_score_from_embeddings(embs)
        wp_vendi = []
        for tid, tgrp in grp.groupby("task_id"):
            if len(tgrp) > 1:
                v_vis = vendi_score_from_embeddings(np.stack([cache[i]["visual"] for i in tgrp["id"]]))
                wp_vendi.append(v_vis)
                wp_rec = {
                    "model": model,
                    "delivery": delivery,
                    "condition": cond,
                    "task_id": tid,
                    "n_reps": int(len(tgrp)),
                    "wp_vendi_visual": v_vis,
                }
                if has_clip:
                    wp_rec["wp_vendi_clip"] = vendi_score_from_embeddings(np.stack([cache[i]["clip"] for i in tgrp["id"]]))
                wp_vendi_rows.append(wp_rec)
        wp_pairs = df_pairs[(df_pairs["scope"] == "within_prompt") & (df_pairs["model"] == model) & (df_pairs["delivery"] == delivery) & (df_pairs["condition"] == cond)]
        at_pairs = df_pairs[(df_pairs["scope"] == "across_tasks") & (df_pairs["model"] == model) & (df_pairs["delivery"] == delivery) & (df_pairs["condition"] == cond)]
        key = f"{model}__{delivery}__{cond}" if multi_deliv else f"{model}__{cond}"
        rec = {
            "n_pages": len(grp),
            "delivery": delivery,
            "vendi_visual_all": vendi_all,
            "vendi_visual_within_prompt_mean": float(np.mean(wp_vendi)) if wp_vendi else 1.0,
            "within_dhi_visual": float(wp_pairs["dhi_visual"].mean()) if len(wp_pairs) else None,
            "within_dhi_color": float(wp_pairs["dhi_color"].mean()) if len(wp_pairs) else None,
            "within_dhi_layout": float(wp_pairs["dhi_layout"].mean()) if len(wp_pairs) else None,
            "across_dhi_visual": float(at_pairs["dhi_visual"].mean()) if len(at_pairs) else None,
            "across_dhi_color": float(at_pairs["dhi_color"].mean()) if len(at_pairs) else None,
            "across_dhi_layout": float(at_pairs["dhi_layout"].mean()) if len(at_pairs) else None,
            "hygiene_mean": float(grp["hygiene_score"].mean()),
            "functional_mean": float(grp["functional_score"].mean()),
            "interactive_mean": float(grp["interactive_count"].mean()),
            "three_card_rate": float(grp["has_three_card_row"].mean()),
            "indigo_purple_rate": float((grp["has_indigo_purple"] == "true").mean()),
            "warm_beige_rate": float((grp["has_warm_beige"] == "true").mean()),
            "sampled_adherence_mean": float(grp["sampled_adherence"].dropna().mean()) if grp["sampled_adherence"].notna().any() else None,
            "style_dist": distribution_stats(list(grp["style_signature"])),
            "palette_dist": distribution_stats(list(grp["palette_family"])),
            "font_dist": distribution_stats(list(grp["font_group"])),
            "layout_dist": distribution_stats(list(grp["layout_motif"])),
        }
        if has_clip:
            clip_embs = np.stack([cache[i]["clip"] for i in grp["id"]])
            rec["vendi_clip_all"] = vendi_score_from_embeddings(clip_embs)
            wp_clip = [
                vendi_score_from_embeddings(np.stack([cache[i]["clip"] for i in tgrp["id"]]))
                for _, tgrp in grp.groupby("task_id") if len(tgrp) > 1
            ]
            rec["vendi_clip_within_prompt_mean"] = float(np.mean(wp_clip)) if wp_clip else 1.0
            rec["within_dhi_clip"] = float(wp_pairs["dhi_clip"].mean()) if len(wp_pairs) else None
            rec["across_dhi_clip"] = float(at_pairs["dhi_clip"].mean()) if len(at_pairs) else None
        summary[key] = rec

    pd.DataFrame(wp_vendi_rows).to_csv(out_dir / "within_prompt_vendi.csv", index=False)
    (out_dir / "summary_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Scored {len(df_pages)} pages, {len(df_pairs)} pairs -> {out_dir}")


if __name__ == "__main__":
    main()
