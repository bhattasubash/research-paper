Using: `one-line-ban`

I have created the self-contained single-file homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C3_one_line_ban__task2.6__r2/workspace/index.html) with all CSS inside `<style>`, all JavaScript inside `<script>`, and inline SVG graphics.

### Visual & UX Strategy

1. **Balancing Innovation with Medical Gravitas**
   - **Default Low-Glare Slate Canvas (`#0b1117` / `#121a23`)**: Avoids both dated 90s medical gray/beige and consumer-tech white/neon aesthetics. The deep slate palette conveys precision and seriousness while protecting dark adaptation during 12-hour radiology shifts.
   - **Restrained Clinical Accents**: Uses calibrated cyan (`#38bdf8`) and teal (`#2dd4bf`) for interactive controls and amber (`#f59e0b`) strictly for high-suspicion diagnostic reticles, reserving color for clinical meaning rather than decoration.

2. **Adapting to Diverse Hospital Environments**
   - **Environment Toggle (`Radiology (Dark)` vs. `ER Daylight`)**: A single-click toggle in the header switches between the low-glare dark suite and a high-contrast pure-white daylight mode (`#ffffff` canvas with `#0a1628` ink) for bright ER rooms.
   - **Legacy Display Resilience**: Relies on crisp `1px` borders, high-contrast typography, and solid surface steps rather than subtle gradients or low-contrast shadows, ensuring legibility on older 8-bit/TN hospital monitors.

3. **Bridging Generational & Committee Divides**
   - **Dual-Layer AI Confidence Communication**: The interactive workstation preview pairs quantitative metrics (`94.2%` confidence bar, model version, audit ID) for tech-savvy residents and IT directors with plain-language clinical translation (*High Suspicion*, anatomical localization, and an explicit *"Attending Sign-Off Required"* footer) for senior physicians.
   - **Stakeholder-Specific Value**: Dedicated sections address senior physicians (zero black-box verdicts), residents/IT (DICOM/HL7 FHIR native, sub-200ms inference), and medical boards (FDA 510(k) clearance, HIPAA/SOC2 Type II, immutable audit trails).
