---
name: sampled-design-config
description: >
  Generates distinct web UIs by proposing weighted design configurations across visual axes and sampling a non-default configuration before writing HTML/CSS/JS.
---

# Sampled Design Configuration

Before writing any HTML, CSS, or JavaScript, break away from typicality collapse by exploring and selecting an explicit, coordinated visual configuration tailored to the user's domain.

## Step 1: Enumerate 5 Distinct Design Configurations (Verbalized Sampling)

Propose **5 genuinely distinct visual configurations** for the requested webpage, assigning each an estimated **typicality probability (`p`)** reflecting how conventional or common that look is among default AI-generated websites (`p` across the 5 options sums to `1.00`):

Each configuration must commit to concrete values across all 6 coordinated axes:
1. **Surface Polarity & Palette**: Canvas background, surface tint, primary text ink, and 1–2 accent hex values (for example: deep obsidian `#111318` + warm amber; crisp white `#ffffff` + vermilion `#d9381e`; warm sand `#f5f1e8` + forest `#1b4332`; pale ice `#eef4f8` + cobalt `#1d4ed8`; blush stone `#f8f0f2` + plum `#5b21b6`; archival newsprint `#fafaf7` + solid black `#111111`).
2. **Typography Pairing**: Distinct display/heading stack and body stack (such as editorial serif `'Georgia', 'Times New Roman', serif` paired with clean sans; geometric display sans; monospace `'Consolas', 'Courier New', monospace` for technical/data labels paired with humanist sans; or classic high-contrast serif headlines).
3. **Hero Composition**: Structural arrangement above the fold (such as an asymmetric 7:5 editorial split, a full-bleed typographic poster header, a compact left-sidebar navigation + content canvas, a staggered two-column showcase with pull-quote, or an interactive top-panel utility view). Avoid defaulting blindly to the standard centered hero + dual buttons + 3-card row.
4. **Content & Section Rhythm**: Layout geometry below the hero (for instance: numbered hairline-divided rows, alternating full-bleed tonal bands, asymmetric 2-column narrative + sticky summary, interactive tabbed/filtered views, compact timetable/ledger grid, or editorial bento tiles).
5. **Corner Geometry & Borders**: Either sharp `0px` architectural edges, `1px` crisp structural hairlines, `1.5px` high-contrast ink outlines with solid offset shadow, or generous `20px` soft borderless tonal blocks.
6. **Domain Signature Element**: One functional or visual focal element native to the prompt's domain (such as an interactive booking/calculator panel, live schedule table, editorial pull-quote + stats strip, split comparison ledger, or curated multi-tier directory).

## Step 2: Sample a Low-Typicality Configuration

From your 5 proposed configurations, **discard the most conventional high-typicality option(s)** and select **one non-default configuration whose typicality weight satisfies `p <= 0.15`** that still fits the domain's audience, readability, and functional needs.

## Step 3: Implement Faithfully in Code

1. Briefly state the selected configuration (all 6 axes and its `p` value) in your design explanation.
2. Build the complete webpage strictly following that sampled configuration, defining all palette colors and font stacks cleanly in CSS `:root` variables.
3. Verify readable text contrast (`>= 4.5:1` body text, `>= 3:1` large headings), zero horizontal overflow on desktop (`1440px`) and mobile (`390px`), and complete interactive behavior for any workflows requested by the prompt.
