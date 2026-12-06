#!/usr/bin/env python3
"""External seeded 6-axis design configuration sampler for Track B (C4b_external_sampled).

Defines a fixed taxonomy across 6 design axes with explicit compatibility constraints
and WCAG contrast validation, completely independent of LLM typicality estimates.
"""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

PALETTES = [
    {
        "id": "deep_obsidian_amber",
        "polarity": "dark",
        "canvas": "#111318",
        "surface": "#1c2029",
        "ink": "#f3f4f6",
        "muted_ink": "#b8c0cc",
        "accent": "#f59e0b",
        "border": "#2d3342",
        "expected_palette_family": "dark_slate_or_obsidian",
    },
    {
        "id": "midnight_teal_lime",
        "polarity": "dark",
        "canvas": "#0b191e",
        "surface": "#132930",
        "ink": "#ecf7f8",
        "muted_ink": "#9dc4ca",
        "accent": "#84cc16",
        "border": "#224652",
        "expected_palette_family": "dark_slate_or_obsidian",
    },
    {
        "id": "charcoal_crimson",
        "polarity": "dark",
        "canvas": "#161416",
        "surface": "#221e22",
        "ink": "#f7f3f5",
        "muted_ink": "#c7bcc2",
        "accent": "#f43f5e",
        "border": "#3a323a",
        "expected_palette_family": "dark_slate_or_obsidian",
    },
    {
        "id": "crisp_white_vermilion",
        "polarity": "crisp_light",
        "canvas": "#ffffff",
        "surface": "#f8fafc",
        "ink": "#0f172a",
        "muted_ink": "#475569",
        "accent": "#d9381e",
        "border": "#cbd5e1",
        "expected_palette_family": "pure_white_tokenized",
    },
    {
        "id": "pale_ice_cobalt",
        "polarity": "pastel_soft",
        "canvas": "#eef4f8",
        "surface": "#ffffff",
        "ink": "#0f1f38",
        "muted_ink": "#3b5274",
        "accent": "#1d4ed8",
        "border": "#c7d8e8",
        "expected_palette_family": "tinted_blue_canvas",
    },
    {
        "id": "mint_botanical",
        "polarity": "pastel_soft",
        "canvas": "#edf7f1",
        "surface": "#ffffff",
        "ink": "#10281d",
        "muted_ink": "#335443",
        "accent": "#15803d",
        "border": "#bfe0cc",
        "expected_palette_family": "tinted_green_canvas",
    },
    {
        "id": "soft_blush_plum",
        "polarity": "pastel_soft",
        "canvas": "#f8eef2",
        "surface": "#ffffff",
        "ink": "#271324",
        "muted_ink": "#5b3756",
        "accent": "#7e22ce",
        "border": "#e3cad6",
        "expected_palette_family": "tinted_other_canvas",
    },
    {
        "id": "warm_sand_forest",
        "polarity": "warm_light",
        "canvas": "#f5f1e8",
        "surface": "#fcfaf5",
        "ink": "#1b241d",
        "muted_ink": "#49544b",
        "accent": "#1b4332",
        "border": "#d6cfc0",
        "expected_palette_family": "warm_cream_beige",
    },
    {
        "id": "sunlit_ochre_terracotta",
        "polarity": "warm_light",
        "canvas": "#fbf3e4",
        "surface": "#fffaf0",
        "ink": "#2a1810",
        "muted_ink": "#5e4337",
        "accent": "#c2410c",
        "border": "#e6d2b5",
        "expected_palette_family": "warm_cream_beige",
    },
    {
        "id": "cobalt_blueprint",
        "polarity": "saturated_dark",
        "canvas": "#0f2557",
        "surface": "#163270",
        "ink": "#f8fafc",
        "muted_ink": "#cbd5e1",
        "accent": "#38bdf8",
        "border": "#2a4c96",
        "expected_palette_family": "tinted_blue_canvas",
    },
]

TYPOGRAPHY_PAIRINGS = [
    {
        "id": "editorial_serif",
        "heading_stack": "'Georgia', 'Palatino Linotype', 'Times New Roman', serif",
        "body_stack": "'Segoe UI', 'Helvetica Neue', Arial, sans-serif",
        "expected_font_group": "serif_editorial",
        "notes": "High-contrast serif display headlines paired with clean sans body text.",
    },
    {
        "id": "geometric_display",
        "heading_stack": "'Trebuchet MS', 'Segoe UI', 'Avenir Next', sans-serif",
        "body_stack": "'Segoe UI', system-ui, sans-serif",
        "expected_font_group": "default_system_or_inter",
        "notes": "Tight-tracked geometric sans headings with neutral readable body copy.",
    },
    {
        "id": "monospace_technical",
        "heading_stack": "'Consolas', 'Courier New', monospace",
        "body_stack": "'Segoe UI', 'Helvetica Neue', sans-serif",
        "expected_font_group": "monospace_tech",
        "notes": "Technical monospace headlines and numeric badges paired with crisp sans prose.",
    },
    {
        "id": "high_contrast_classic",
        "heading_stack": "'Baskerville', 'Book Antiqua', 'Georgia', serif",
        "body_stack": "'Georgia', 'Times New Roman', serif",
        "expected_font_group": "serif_editorial",
        "notes": "All-serif classical literary typography with generous line height.",
    },
    {
        "id": "swiss_grotesque",
        "heading_stack": "'Arial Black', 'Impact', 'Helvetica Neue', sans-serif",
        "body_stack": "'Helvetica Neue', Arial, sans-serif",
        "expected_font_group": "default_system_or_inter",
        "notes": "Bold condensed Swiss-poster headings paired with utilitarian sans body text.",
    },
]

HERO_COMPOSITIONS = [
    {
        "id": "asymmetric_7_5_split",
        "description": "Asymmetric 7:5 two-column split with dominant headline/story left and interactive/status summary module right.",
    },
    {
        "id": "full_bleed_typographic_poster",
        "description": "Full-width typographic poster header with oversized display headline, inline metrics strip, and single primary action.",
    },
    {
        "id": "left_rail_nav_workspace",
        "description": "Persistent compact left navigation rail (desktop) paired with main scrolling content canvas on the right.",
    },
    {
        "id": "staggered_two_column_pullquote",
        "description": "Staggered two-column editorial header combining mission lead, bold pull-quote callout, and custom inline SVG visual.",
    },
    {
        "id": "interactive_top_utility_hero",
        "description": "Action-first top panel integrating an interactive domain widget (filter, calculator, or quick-finder) right above the fold.",
    },
]

SECTION_RHYTHMS = [
    {
        "id": "numbered_hairline_rows",
        "description": "Numbered (01, 02, 03...) horizontal hairline-divided bands without boxed SaaS card grids.",
    },
    {
        "id": "alternating_tonal_bands",
        "description": "Alternating full-width canvas and surface tonal bands separating content chapters cleanly.",
    },
    {
        "id": "sticky_narrative_split",
        "description": "Asymmetric two-column layout with sticky summary/controls column beside scrollable detail blocks.",
    },
    {
        "id": "tabbed_filtered_directory",
        "description": "Compact interactive tabbed/filtered directory allowing instant switching across offerings or audience views.",
    },
    {
        "id": "editorial_bento_grid",
        "description": "Asymmetric multi-span CSS Grid tiles (varied 2-col and 1-col spans, avoiding uniform 3-equal-card rows).",
    },
]

CORNER_GEOMETRIES = [
    {
        "id": "sharp_architectural_0px",
        "radius_px": 0,
        "description": "Strict 0px architectural corners with clean 1px structural borders.",
    },
    {
        "id": "crisp_hairline_1px",
        "radius_px": 4,
        "description": "Subtle 4px corners with 1px structural hairlines and zero drop shadows.",
    },
    {
        "id": "brutalist_ink_offset",
        "radius_px": 2,
        "description": "2px corners with 2px solid high-contrast ink borders and crisp 4px solid offset shadow.",
    },
    {
        "id": "soft_tonal_20px",
        "radius_px": 20,
        "description": "Generous 20px rounded borderless tonal blocks using surface contrast instead of outlines.",
    },
]

SIGNATURE_ELEMENTS = [
    {
        "id": "interactive_calculator_estimator",
        "description": "A working interactive estimator/planner widget (e.g., pricing, sizing, booking, or impact calculator) updating live DOM totals.",
    },
    {
        "id": "filterable_ledger_table",
        "description": "A filterable or sortable structured ledger/schedule/comparison table with live search or category pills.",
    },
    {
        "id": "live_status_schedule_card",
        "description": "A live status, hours, or availability panel with interactive day/mode switcher.",
    },
    {
        "id": "split_comparison_matrix",
        "description": "An interactive side-by-side comparison or audience-role switcher updating visible recommendations.",
    },
    {
        "id": "multi_tier_directory_drawer",
        "description": "An expandable accordion/drawer directory letting users inspect details and select items without clutter.",
    },
]


def _wcag_ratio(hex1: str, hex2: str) -> float:
    def lum(hx: str) -> float:
        rgb = [int(hx[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    l1, l2 = lum(hex1), lum(hex2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def is_compatible(palette: dict, typography: dict, hero: dict, rhythm: dict, corner: dict, signature: dict) -> bool:
    """Enforce explicit aesthetic & legibility compatibility constraints."""
    if _wcag_ratio(palette["canvas"], palette["ink"]) < 4.5:
        return False
    if _wcag_ratio(palette["surface"], palette["ink"]) < 4.5:
        return False
    if corner["id"] == "brutalist_ink_offset" and palette["polarity"] == "pastel_soft":
        return False
    if corner["id"] == "soft_tonal_20px" and (
        typography["id"] == "monospace_technical" or rhythm["id"] == "numbered_hairline_rows"
    ):
        return False
    if hero["id"] == "left_rail_nav_workspace" and rhythm["id"] == "alternating_tonal_bands":
        return False
    if hero["id"] == "interactive_top_utility_hero" and rhythm["id"] == "tabbed_filtered_directory" and signature["id"] == "filterable_ledger_table":
        # Avoid triple-redundant filter chrome when hero + rhythm + signature all stack filter bars
        return False
    return True


_CACHED_POOL: list[dict] | None = None


def generate_valid_configurations() -> list[dict]:
    """Generate the complete list of valid 6-axis configurations under compatibility constraints."""
    global _CACHED_POOL
    if _CACHED_POOL is not None:
        return _CACHED_POOL
    valid = []
    for pal in PALETTES:
        for typ in TYPOGRAPHY_PAIRINGS:
            for hero in HERO_COMPOSITIONS:
                for rhy in SECTION_RHYTHMS:
                    for cor in CORNER_GEOMETRIES:
                        for sig in SIGNATURE_ELEMENTS:
                            if is_compatible(pal, typ, hero, rhy, cor, sig):
                                raw_key = f"{pal['id']}|{typ['id']}|{hero['id']}|{rhy['id']}|{cor['id']}|{sig['id']}"
                                chash = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:12]
                                valid.append({
                                    "config_hash": chash,
                                    "palette": pal,
                                    "typography": typ,
                                    "hero_composition": hero,
                                    "section_rhythm": rhy,
                                    "corner_geometry": cor,
                                    "signature_element": sig,
                                })
    _CACHED_POOL = valid
    return valid


def sample_configuration(seed: int, task_tier: str | None = None) -> dict:
    """Deterministically sample one valid configuration using an external seeded PRNG."""
    pool = generate_valid_configurations()
    rng = random.Random(seed)
    chosen = dict(rng.choice(pool))
    chosen["seed"] = seed
    chosen["pool_size"] = len(pool)
    if task_tier:
        chosen["task_tier"] = task_tier
    return chosen


def render_c4b_skill_text(cfg: dict) -> str:
    """Render the C4b externally sampled configuration into a deterministic skill instruction."""
    pal = cfg["palette"]
    typ = cfg["typography"]
    hero = cfg["hero_composition"]
    rhy = cfg["section_rhythm"]
    cor = cfg["corner_geometry"]
    sig = cfg["signature_element"]

    return f"""---
name: external-sampled-design-config
description: >
  Externally sampled 6-axis visual configuration (independent PRNG selection) that must be implemented faithfully without substituting model defaults.
---

# Externally Sampled Design Configuration (`{cfg['config_hash']}`)

An external seeded sampler selected the following 6-axis visual configuration independently of typicality defaults. You **MUST implement** every selected design attribute below faithfully without reverting to a different palette, font pairing, or generic 3-card hero template.

## Assigned 6-Axis Specification
1. **Surface Polarity & Palette (`{pal['id']}`)**:
   - `--bg-canvas`: `{pal['canvas']}`
   - `--bg-surface`: `{pal['surface']}`
   - `--text-ink`: `{pal['ink']}`
   - `--text-muted`: `{pal['muted_ink']}`
   - `--accent`: `{pal['accent']}`
   - `--border`: `{pal['border']}`
2. **Typography Pairing (`{typ['id']}`)**:
   - `--font-heading`: `{typ['heading_stack']}`
   - `--font-body`: `{typ['body_stack']}`
   - Guidance: {typ['notes']}
3. **Hero Composition (`{hero['id']}`)**:
   - {hero['description']}
   - Do NOT default to a centered generic hero + 3 equal cards unless compatible with the sampled grid below.
4. **Content & Section Rhythm (`{rhy['id']}`)**:
   - {rhy['description']}
5. **Corner Geometry & Borders (`{cor['id']}`)**:
   - `--radius`: `{cor['radius_px']}px`
   - {cor['description']}
6. **Domain Signature Element (`{sig['id']}`)**:
   - {sig['description']}

## Implementation Requirements
1. Define all CSS custom properties cleanly in `:root` using the exact hex colors, font stacks, and `{cor['radius_px']}px` radius above.
2. Briefly summarize how you implemented configuration `{cfg['config_hash']}` in your design strategy.
3. Ensure WCAG AA contrast (`>= 4.5:1` body text, `>= 3:1` headings), zero horizontal overflow at `1440px` and `390px`, and working vanilla JavaScript for the signature interactive workflow.
"""


def check_sampled_adherence(probe: dict, html_text: str, cfg: dict) -> dict:
    """Verify objectively whether rendered DOM/CSS matches the externally sampled config."""
    pal = cfg["palette"]
    typ = cfg["typography"]
    cor = cfg["corner_geometry"]
    low_html = html_text.lower()

    canvas_target = pal["canvas"].lower()
    accent_target = pal["accent"].lower()
    body_bg = (probe.get("bodyBg") or "").lower()
    hero_bg = (probe.get("heroBg") or "").lower()

    palette_hex_in_css = (canvas_target in low_html) and (accent_target in low_html)
    canvas_rendered = (body_bg == canvas_target) or (hero_bg == canvas_target)

    # Font match against first primary font family token in heading stack
    h1_font = (probe.get("h1Font") or "").lower()
    primary_tokens = [t.strip().strip("'\"").lower() for t in typ["heading_stack"].split(",") if t.strip()]
    font_matched = any(tok in h1_font for tok in primary_tokens[:2]) if h1_font else False

    radius_token = f"{cor['radius_px']}px"
    radius_in_css = radius_token in low_html

    score = (int(palette_hex_in_css) + int(canvas_rendered) + int(font_matched) + int(radius_in_css)) / 4.0
    return {
        "config_hash": cfg["config_hash"],
        "palette_hex_in_css": palette_hex_in_css,
        "canvas_rendered": canvas_rendered,
        "font_matched": font_matched,
        "radius_in_css": radius_in_css,
        "adherence_score": score,
    }


if __name__ == "__main__":
    pool = generate_valid_configurations()
    sample = sample_configuration(seed=2026)
    print(f"Valid configurations: {len(pool)}")
    print(json.dumps(sample, indent=2))
