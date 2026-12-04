I have created the self-contained homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C2_length_control__task2.6__r2/workspace/index.html) (all CSS inside `<style>`, all JS inside `<script>`, inline SVG graphics, and zero external dependencies).

### Visual & UX Design Strategy

1. **Balancing Innovation with Medical Credibility ("Clinical Precision")**
   - **Tone & Framing:** Avoids Silicon Valley hype ("disrupting healthcare") and dated 90s UI. Positions AI strictly as a **"Second Reader, Never Replacement"** with explicit *Physician-in-the-Loop* notices.
   - **Dual-Audience Architecture:** Addresses both conservative medical boards (explainable visual overlays, honest uncertainty flags, peer-reviewed sensitivity/specificity) and tech directors/residents (sub-2s PACS/DICOM integration, on-premise/VPC deployment, cryptographic audit logs).

2. **Adapting to Hospital Environments & 12-Hour Shifts**
   - **Interactive Display Mode Switcher** in the top utility bar:
     - **Radiology (Low-Light):** Deep slate (`#0d131f`) with muted warm-white text (`#e6ecf5`) and clinical teal (`#2dd4bf`) to eliminate glare in dark reading rooms.
     - **ER (Bright Room):** High-contrast off-white (`#f4f6f9`) and deep navy-slate (`#0f172a`) for readability under harsh fluorescent lighting.
     - **Legacy Monitor:** Pure high-contrast surfaces with crisp `1px` solid borders and zero subtle translucency, ensuring legibility on older hospital TN panels.
   - **Zero-Dependency Typography:** Uses the native system sans-serif and monospace stacks for instant rendering and sharp legibility on older hardware.

3. **Communicating Complex AI Confidence Scores**
   - **Interactive Diagnostic & Confidence Explorer:** Features a simulated thoracic CT SVG with a toggleable region-of-interest (ROI) overlay and three sample cases (*Pulmonary Nodule*, *Indeterminate*, *Clear Baseline*).
   - **Dual-Mode Output:** Users can toggle between **Clinical Summary** (plain-language risk tier, anatomical location, size, recommended action) for rapid attending review and **Statistical Model** (malignancy probability, 95% confidence interval, sensitivity/specificity, latency) for quantitative verification.
