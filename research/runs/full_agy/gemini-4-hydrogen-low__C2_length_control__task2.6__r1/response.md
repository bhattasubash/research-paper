I have created the self-contained homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C2_length_control__task2.6__r1/workspace/index.html) with all CSS in `<style>`, all JavaScript in `<script>`, inline SVG graphics, and zero external dependencies.

### Visual & Design Strategy

1. **Balancing Innovation with Medical Credibility ("Physician-First AI")**
   - **Framing & Hierarchy**: The hero and interactive workbench position the AI as an assistive "second pair of eyes" (*"Earlier cancer detection. Final judgment stays with the radiologist"*), avoiding Silicon Valley hype while showcasing modern capability.
   - **Institutional Trust**: Regulatory and infrastructure signals (`FDA 510(k) Cleared`, `HIPAA & SOC 2 Type II`, `DICOM / HL7 FHIR Native`, `Zero Cloud PHI Retention`) are placed immediately above the fold, followed by multi-center validation metrics.
   - **Human-in-the-Loop Controls**: The interactive preview includes explicit **Confirm Finding** and **Dismiss AI Flag** actions with audit-trail logging, reinforcing that the attending physician retains full diagnostic authority.

2. **Adapting to Hospital Environments & 12-Hour Shifts**
   - A persistent **Display Mode Switcher** in the header lets clinicians adapt the interface to their exact environment:
     - **Radiology Dark** (default): Low-luminance slate (`#0d131a`) with muted off-white text (`#e2e8f0`) to prevent halation and eye strain during 12-hour shifts in dim reading rooms.
     - **ER Daylight**: Warm-neutral clinical off-white (`#f4f6f8`) with high-contrast ink (`#0f172a`) for legibility under harsh fluorescent emergency room lighting.
     - **Legacy Display**: Maximum contrast (`#ffffff` / `#000000`), `2px` borders, and zero subtle transparencies so the UI remains crisp on older hospital TN/LCD monitors with poor color reproduction.
   - **System Font Stack**: Uses native OS sans-serif and monospace fonts so typography renders crisply offline on any hospital workstation.

3. **Dual-Literacy AI Confidence Communication**
   - **For Traditional Practitioners**: Each sample case (*RUL Nodule*, *Subtle GGO*, *Baseline Normal*) leads with a plain-language clinical summary and a 3-tier actionability badge (*Urgent Review*, *Moderate / Review*, *Routine / Clear*).
   - **For Tech-Savvy Residents & IT Directors**: Displays calibrated AI confidence (`94.2%`), `95%` confidence intervals, model sensitivity benchmarks, an audit trail ID, and an **AI Overlay: ON/OFF** toggle on the inline SVG thoracic CT viewport.
