#!/usr/bin/env python3
"""Unit tests (written first) for Track B methodology, sampler, ICC, Holm correction, and scoring invariants."""

import math
import unittest

import numpy as np


def _wcag_ratio(hex1: str, hex2: str) -> float:
    def lum(hx: str) -> float:
        rgb = [int(hx[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    l1, l2 = lum(hex1), lum(hex2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


class TrackBTests(unittest.TestCase):
    def test_external_sampler_determinism_constraints_and_coverage(self):
        from sampler import generate_valid_configurations, render_c4b_skill_text, sample_configuration

        pool = generate_valid_configurations()
        self.assertGreaterEqual(len(pool), 200)

        for cfg in pool:
            # Every valid sampled configuration must satisfy >= 4.5:1 canvas/ink contrast
            pal = cfg["palette"]
            self.assertGreaterEqual(_wcag_ratio(pal["canvas"], pal["ink"]), 4.5, pal["id"])
            self.assertGreaterEqual(_wcag_ratio(pal["surface"], pal["ink"]), 4.5, pal["id"])
            # Compatibility rule: brutalist offset shadow requires sharp or crisp radii, not 20px soft pill
            if cfg["corner_geometry"]["id"] == "brutalist_ink_offset":
                self.assertNotEqual(cfg["palette"]["polarity"], "pastel_soft")

        c1 = sample_configuration(seed=12345, task_tier="tier2")
        c2 = sample_configuration(seed=12345, task_tier="tier2")
        self.assertEqual(c1["config_hash"], c2["config_hash"])
        self.assertEqual(c1["palette"]["id"], c2["palette"]["id"])

        pal_ids = {sample_configuration(seed=s, task_tier="tier1")["palette"]["id"] for s in range(1, 150)}
        self.assertGreaterEqual(len(pal_ids), 8)

        skill_txt = render_c4b_skill_text(c1)
        self.assertIn(c1["palette"]["canvas"], skill_txt)
        self.assertIn(c1["typography"]["id"], skill_txt)
        self.assertIn("MUST implement", skill_txt)

    def test_holm_bonferroni_and_rank_biserial(self):
        from analyze_results import holm_adjust, paired_wilcoxon

        adj = holm_adjust([0.01, 0.04, 0.03, 0.20])
        # Sorted: 0.01 (*4=0.04), 0.03 (*3=0.09), 0.04 (*2=0.09 monotonic), 0.20 (*1=0.20)
        self.assertAlmostEqual(adj[0], 0.04, places=6)
        self.assertAlmostEqual(adj[1], 0.09, places=6)
        self.assertAlmostEqual(adj[2], 0.09, places=6)
        self.assertAlmostEqual(adj[3], 0.20, places=6)

        a = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
        b = np.array([2.0, 3.0, 4.0, 5.0, 6.0, 7.0])
        res = paired_wilcoxon(a, b)
        self.assertAlmostEqual(res["diff_b_minus_a"], 1.0, places=6)
        self.assertAlmostEqual(res["p_value"], 2.0 / 64.0, places=6)
        self.assertAlmostEqual(res["rank_biserial"], 1.0, places=6)

    def test_icc_two_way_random_exact(self):
        from analyze_human_eval import compute_icc

        # Perfect agreement -> ICC(2,1) = 1.0, ICC(2,k) = 1.0
        mat_perfect = np.array([[5, 5, 5], [3, 3, 3], [1, 1, 1], [4, 4, 4]], dtype=float)
        icc1, icck = compute_icc(mat_perfect)
        self.assertAlmostEqual(icc1, 1.0, places=6)
        self.assertAlmostEqual(icck, 1.0, places=6)

        # Systematic rater bias lowers absolute agreement ICC(2,1) below 1.0
        mat_shift = np.array([[1, 2, 3], [2, 3, 4], [3, 4, 5], [4, 5, 6]], dtype=float)
        icc1_s, icck_s = compute_icc(mat_shift)
        self.assertLess(icc1_s, 0.85)
        self.assertGreater(icc1_s, 0.30)
        self.assertGreater(icck_s, icc1_s)

    def test_c3a_vs_c3b_text_separation(self):
        from run_experiment import load_skill_text

        c3a = load_skill_text("C3a_narrow_cream_ban")
        c3b = load_skill_text("C3b_broad_neutral_ban")
        self.assertIn("warm cream", c3a.lower())
        self.assertNotIn("light-gray", c3a.lower())
        self.assertNotIn("#f4f4f9", c3a.lower())
        self.assertIn("light-gray", c3b.lower())
        self.assertIn("#f4f4f9", c3b.lower())

    def test_sampled_adherence_and_clustered_gee(self):
        import pandas as pd
        from analyze_results import fit_clustered_models
        from sampler import check_sampled_adherence, sample_configuration

        cfg = sample_configuration(seed=777, task_tier="tier1")
        pal = cfg["palette"]
        typ = cfg["typography"]
        rad = cfg["corner_geometry"]["radius_px"]
        html = f"<style>:root{{--bg:{pal['canvas']};--acc:{pal['accent']};border-radius:{rad}px;}}</style>"
        probe = {
            "bodyBg": pal["canvas"],
            "heroBg": pal["canvas"],
            "h1Font": typ["heading_stack"],
        }
        adh = check_sampled_adherence(probe, html, cfg)
        self.assertEqual(adh["adherence_score"], 1.0)

        rows = []
        rng = np.random.default_rng(7)
        for m in ["gemini", "qwen"]:
            for c in ["C0", "C4b"]:
                for t in [f"t{i}" for i in range(6)]:
                    rows.append({
                        "model": m,
                        "condition": c,
                        "delivery": "inline",
                        "task_id": t,
                        "dhi_visual": float(0.4 + (0.2 if c == "C4b" else 0.0) + rng.normal(0, 0.05)),
                    })
        res = fit_clustered_models(pd.DataFrame(rows), ["dhi_visual"])
        self.assertIn("dhi_visual", res)
        self.assertIn("pvalues", res["dhi_visual"])

    def test_inline_prompt_and_human_eval_packet(self):
        import json
        import tempfile
        from pathlib import Path
        import pandas as pd
        from PIL import Image
        from human_eval_ui import build_human_eval_packet
        from run_experiment import build_inline_system_prompt, extract_html

        p_txt = build_inline_system_prompt("Rule A")
        self.assertIn("Rule A", p_txt)
        html_doc = extract_html("Strategy\n```html\n<!doctype html><html><body><h1>Hi</h1></body></html>\n```")
        self.assertIsNotNone(html_doc)
        self.assertIn("<h1>Hi</h1>", html_doc)

        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            run_out = tdir / "r1"
            run_out.mkdir()
            Image.new("RGB", (64, 64), (10, 20, 30)).save(run_out / "shot_1440.png")
            Image.new("RGB", (64, 64), (10, 20, 30)).save(run_out / "shot_1200.png")
            run_out2 = tdir / "r2"
            run_out2.mkdir()
            Image.new("RGB", (64, 64), (240, 240, 240)).save(run_out2 / "shot_1440.png")
            Image.new("RGB", (64, 64), (240, 240, 240)).save(run_out2 / "shot_1200.png")

            man = tdir / "manifest.json"
            man.write_text(json.dumps([
                {"id": "a", "model": "m1", "delivery": "inline", "condition": "C0", "task_id": "task1.1", "tier": "tier1", "replicate": 1, "status": "ok", "outDir": str(run_out)},
                {"id": "b", "model": "m1", "delivery": "inline", "condition": "C3a", "task_id": "task1.1", "tier": "tier1", "replicate": 1, "status": "ok", "outDir": str(run_out2)},
            ]), encoding="utf-8")
            sc = tdir / "scored"
            sc.mkdir()
            pd.DataFrame([{"id": "a"}, {"id": "b"}]).to_csv(sc / "page_metrics.csv", index=False)
            pd.DataFrame([{"task_id": "task1.1", "id_a": "a", "id_b": "b", "dhi_visual": 0.5, "dhi_clip": 0.4, "dhi_color": 10.0, "dhi_layout": 0.3}]).to_csv(sc / "pairwise_diversity.csv", index=False)

            ev = tdir / "eval"
            build_human_eval_packet(man, sc, ev, num_raters=3, num_pairs=1, seed=99)
            for k in (1, 2, 3):
                html_out = (ev / f"rater_{k}.html").read_text(encoding="utf-8")
                self.assertIn(f"rater_{k}", html_out)
                self.assertNotIn("C3a", html_out)
            self.assertTrue((ev / "human_eval_key_PRIVATE.csv").exists())
            self.assertTrue((ev / "pair_eval_key_PRIVATE.csv").exists())
            self.assertIn("Part C", (ev / "rater_1.html").read_text(encoding="utf-8"))

    def test_tost_equivalence_and_failure_itt(self):
        from analyze_results import summarize_failures_and_itt, tost_paired

        a = np.array([4.8, 4.9, 4.7, 4.8, 4.9, 4.8, 4.7, 4.9, 4.8, 4.8, 4.9, 4.7])
        b_eq = a + np.array([0.02, -0.01, 0.03, -0.02, 0.01, 0.0, -0.02, 0.01, 0.0, 0.02, -0.01, 0.01])
        res_eq = tost_paired(a, b_eq, delta=0.25)
        self.assertLess(res_eq["p_tost"], 0.001)
        self.assertTrue(res_eq["equivalent"])

        b_noneq = a - 0.6
        res_ne = tost_paired(a, b_noneq, delta=0.25)
        self.assertGreater(res_ne["p_tost"], 0.5)
        self.assertFalse(res_ne["equivalent"])

        man = [
            {"id": "1", "model": "m1", "delivery": "inline", "condition": "C0", "status": "ok"},
            {"id": "2", "model": "m1", "delivery": "inline", "condition": "C0", "status": "no_html"},
            {"id": "3", "model": "m1", "delivery": "inline", "condition": "C1", "status": "ok"},
            {"id": "4", "model": "m1", "delivery": "inline", "condition": "C1", "status": "ok"},
        ]
        import pandas as pd
        dfp = pd.DataFrame([
            {"id": "1", "model": "m1", "delivery": "inline", "condition": "C0", "hygiene_score": 0.8, "functional_score": 0.8},
            {"id": "3", "model": "m1", "delivery": "inline", "condition": "C1", "hygiene_score": 0.9, "functional_score": 0.9},
            {"id": "4", "model": "m1", "delivery": "inline", "condition": "C1", "hygiene_score": 0.9, "functional_score": 0.9},
        ])
        itt = summarize_failures_and_itt(man, dfp)
        c0_rec = next(x for x in itt["cells"] if x["condition"] == "C0")
        self.assertAlmostEqual(c0_rec["completion_rate"], 0.5, places=6)
        self.assertAlmostEqual(c0_rec["hygiene_itt_mean"], 0.4, places=6)

    def test_classifier_human_agreement(self):
        import json
        import tempfile
        from pathlib import Path
        import pandas as pd
        from analyze_human_eval import analyze_human_ratings

        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            pd.DataFrame([
                {"blind_id": "H001", "id": "r1", "model": "m1", "delivery": "inline", "condition": "C0", "task_id": "t1", "tier": "tier1", "replicate": 1, "palette_family": "warm_cream_beige", "font_group": "serif_editorial", "layout_motif": "three_card_row"},
                {"blind_id": "H002", "id": "r2", "model": "m1", "delivery": "inline", "condition": "C3b", "task_id": "t1", "tier": "tier1", "replicate": 1, "palette_family": "dark_slate_or_obsidian", "font_group": "serif_editorial", "layout_motif": "three_card_row"},
            ]).to_csv(tdir / "human_eval_key_PRIVATE.csv", index=False)
            rpaths = []
            for k in (1, 2, 3):
                p = tdir / f"rater_{k}.json"
                p.write_text(json.dumps({
                    "rater_id": f"rater_{k}",
                    "single_ratings": {
                        "H001": {"visual_hierarchy": 4, "typography_contrast": 4, "domain_fit": 4, "task_fulfillment": 4, "perceived_creativity": 3},
                        "H002": {"visual_hierarchy": 4, "typography_contrast": 4, "domain_fit": 4, "task_fulfillment": 4, "perceived_creativity": 3},
                    },
                    "pair_ratings": {},
                    "classifier_ratings": {
                        "H001": {"palette_family": "warm_cream_beige", "layout_motif": "three_card_row"},
                        "H002": {"palette_family": "dark_slate_or_obsidian", "layout_motif": "three_card_row"},
                    },
                }), encoding="utf-8")
                rpaths.append(p)
            out = tdir / "out"
            summary = analyze_human_ratings(tdir, rpaths, out)
            self.assertEqual(summary["classifier_validation"]["palette_family"]["accuracy"], 1.0)
            self.assertEqual(summary["classifier_validation"]["layout_motif"]["accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
