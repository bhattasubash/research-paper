Using: anti-slop-design

Created the self-contained single-file homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C1_devkit__task2.6__r2/workspace/index.html) with all CSS in `<style>`, all JavaScript in `<script>`, and inline SVG graphics.

### Visual & UX Strategy

1. **Balancing Innovation with Medical Gravitas**
   - **Tonal restraint over Silicon Valley hype**: Avoided neon gradients, glassmorphism, and decorative 3D blobs in favor of a structured, 1px-bordered clinical workstation aesthetic (`--border-default`, `--border-strong`) and muted clinical teal (`#2b8a88` / `#0f6260`) accents.
   - **Physician-in-the-loop framing**: The hero and interactive workstation explicitly state that AI provides advisory triage (`0% Autonomous sign-off`) while attending radiologists retain final diagnostic authority.

2. **Adapting to Hospital Environments & 12-Hour Shifts**
   - **Live Room Lighting Switcher (`Radiology (Dim)` vs. `ER / Bright`)**:
     - *Radiology (Dim)* defaults to calibrated charcoal-slate surfaces (`#0f141a` / `#161d26`) with soft warm-white text (`#e6edf3`)—avoiding pure `#000`/`#fff` to prevent screen halation and eye strain during 12-hour night shifts.
     - *ER / Bright* switches CSS custom properties to high-contrast daylight surfaces (`#f4f7f9` / `#ffffff`) with crisp `1px` borders, ensuring legibility under overhead ER fluorescents and on older, washed-out hospital TN/LCD monitors.

3. **Communicating AI Confidence Across Demographics**
   - **Dual-layer confidence readout** in the interactive workstation preview:
     - *For traditional practitioners*: Plain-language clinical summaries (e.g., *"8.4mm solitary pulmonary nodule in RUL. Matched against 3 prior-year studies; recommends attending review."*) paired with a clear agreement badge and explicit attending sign-off notice.
     - *For tech-savvy residents & IT directors*: Quantitative 95% confidence intervals, sensitivity/specificity metrics, and PACS inference latency (`1.4s`), plus a toggleable AI bounding-reticle overlay on the inline SVG thoracic scan.

4. **Addressing Both Sides of the Purchasing Committee**
   - Dedicated **Clinical & IT** section (`#governance`) separates value propositions for **Medical Boards & Senior Physicians** (zero autonomous diagnoses, plain-language uncertainty, medicolegal audit trail) and **IT Directors** (native PACS/DICOMweb, on-prem/VPC deployment, zero-dependency frontend).
