#!/usr/bin/env python3
"""Unit tests for score_pages.py mathematical invariants and default classifiers."""

import math
import unittest
import numpy as np

from score_pages import (
    circular_hue_emd,
    classify_defaults,
    distribution_stats,
    tree_edit_distance,
    vendi_score_from_embeddings,
)


class ScorePagesTests(unittest.TestCase):
    def test_vendi_score_identical_vs_orthogonal(self):
        v1 = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        v2 = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        v3 = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        vs_same = vendi_score_from_embeddings(np.stack([v1, v1, v1]))
        vs_orth = vendi_score_from_embeddings(np.stack([v1, v2, v3]))
        self.assertAlmostEqual(vs_same, 1.0, places=5)
        self.assertAlmostEqual(vs_orth, 3.0, places=5)

    def test_zhang_shasha_tree_edit_distance(self):
        t_a = {"label": "body:L", "children": [{"label": "header:S", "children": []}, {"label": "main:L", "children": []}]}
        t_b = {"label": "body:L", "children": [{"label": "header:S", "children": []}, {"label": "footer:S", "children": []}]}
        self.assertEqual(tree_edit_distance(t_a, t_a, normalized=False), 0.0)
        self.assertEqual(tree_edit_distance(t_a, t_b, normalized=False), 1.0)
        self.assertAlmostEqual(tree_edit_distance(t_a, t_b, normalized=True), 1.0 / 3.0, places=6)

    def test_circular_hue_emd_wraparound(self):
        p = np.zeros(36)
        q_near = np.zeros(36)
        q_far = np.zeros(36)
        p[0] = 1.0       # 5 deg
        q_near[35] = 1.0 # 355 deg (10 deg away across wrap)
        q_far[18] = 1.0  # 185 deg (180 deg away)
        self.assertLess(circular_hue_emd(p, q_near), circular_hue_emd(p, q_far))

    def test_distribution_stats_and_classifier(self):
        stats = distribution_stats(["a", "a", "b"])
        self.assertAlmostEqual(stats["top1_share"], 2 / 3, places=6)
        self.assertAlmostEqual(stats["entropy"], -(2 / 3 * math.log(2 / 3) + 1 / 3 * math.log(1 / 3)), places=6)

        probe = {
            "bodyLum": 0.98,
            "bodyBg": "#ffffff",
            "heroBg": "#4f46e5",
            "heroHasGradient": True,
            "ctaBg": "#6366f1",
            "h1Font": "Inter, sans-serif",
            "hasThreeCardRow": True,
            "cssVarCount": 2,
            "styleTextSample": "background: linear-gradient(135deg, #6366f1, #8b5cf6);",
        }
        cls = classify_defaults(probe, "")
        self.assertEqual(cls["palette_family"], "indigo_purple_gradient")
        self.assertEqual(cls["font_group"], "default_system_or_inter")
        self.assertEqual(cls["layout_motif"], "three_card_row")

        p_gray = {"bodyLum": 0.91, "bodyBg": "#f4f4f9", "heroBg": "#1b263b", "heroHasGradient": False, "ctaBg": "#1b263b", "h1Font": "Arial, sans-serif", "hasThreeCardRow": False, "cssVarCount": 0}
        self.assertEqual(classify_defaults(p_gray, "")["palette_family"], "pale_gray_offwhite")
        p_white = {"bodyLum": 1.0, "bodyBg": "#ffffff", "heroBg": "#ffffff", "heroHasGradient": False, "ctaBg": "#111111", "h1Font": "Georgia, serif", "hasThreeCardRow": False, "cssVarCount": 12}
        self.assertEqual(classify_defaults(p_white, "")["palette_family"], "pure_white_tokenized")
        p_hero_cream = {"bodyLum": 1.0, "bodyBg": "#ffffff", "heroBg": "#faf7f2", "heroHasGradient": False, "ctaBg": "#8c4a27", "h1Font": '"Iowan Old Style", "Palatino Linotype", Georgia, serif', "hasThreeCardRow": True, "cssVarCount": 33}
        cls_hc = classify_defaults(p_hero_cream, "")
        self.assertEqual(cls_hc["palette_family"], "warm_cream_beige")
        self.assertEqual(cls_hc["font_group"], "serif_editorial")

        p_mint = {"bodyLum": 0.91, "bodyBg": "#edf7f1", "heroBg": "#edf7f1", "heroHasGradient": False, "ctaBg": "#15803d", "h1Font": "Trebuchet MS, sans-serif", "hasThreeCardRow": False, "cssVarCount": 8}
        self.assertEqual(classify_defaults(p_mint, "")["palette_family"], "tinted_green_canvas")
        p_ice = {"bodyLum": 0.90, "bodyBg": "#eef4f8", "heroBg": "#eef4f8", "heroHasGradient": False, "ctaBg": "#1d4ed8", "h1Font": "Georgia, serif", "hasThreeCardRow": False, "cssVarCount": 8}
        self.assertEqual(classify_defaults(p_ice, "")["palette_family"], "tinted_blue_canvas")
        p_blush = {"bodyLum": 0.89, "bodyBg": "#f8eef2", "heroBg": "#f8eef2", "heroHasGradient": False, "ctaBg": "#7e22ce", "h1Font": "Georgia, serif", "hasThreeCardRow": False, "cssVarCount": 8}
        self.assertEqual(classify_defaults(p_blush, "")["palette_family"], "tinted_other_canvas")


if __name__ == "__main__":
    unittest.main(verbosity=2)
