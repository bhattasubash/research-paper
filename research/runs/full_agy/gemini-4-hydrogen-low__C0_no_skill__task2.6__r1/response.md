I have created the self-contained single-file homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C0_no_skill__task2.6__r1/workspace/index.html) with all CSS, JavaScript, and inline SVG graphics embedded.

### Visual & UX Strategy

1. **Dual-Environment Ergonomics (Radiology Dark vs. ER Bright)**
   - **Radiology Suite Mode (Default)**: Uses deep, low-glare slate (`#0b1117` / `#121a24`) with muted cool-gray text (`#e6edf3`) and clinical teal (`#2dd4bf`) accents to preserve dark adaptation and reduce eye strain during 12-hour shifts.
   - **ER / Bright Room Mode**: A header toggle (`Mode: Radiology Suite` / `Mode: ER / Bright Room`) switches to a high-contrast, glare-resistant off-white palette (`#f8fafc` / `#0f172a`) designed for bright emergency bays and older hospital TN/LCD monitors.

2. **Bridging Generational & Committee Trust**
   - **Physician-First Framing**: The hero headline (*"Augmenting Clinical Judgment. Never Replacing It."*) and the `0% Autonomous Diagnoses` metric directly address senior physicians' and medical boards' concerns about liability and clinical autonomy.
   - **Dual-Audience Confidence Preview**: The interactive diagnostic workstation card lets users toggle between **Clinical Summary** (plain-language anatomical location, Fleischner Society guideline context, and attending sign-off status for traditional practitioners) and **Quantitative / Tech** (calibrated posterior probability, 95% CI, sensitivity/specificity, and DICOM inference latency for tech-savvy residents and IT directors).
   - **Overlay Control**: A `Hide AI Overlay` button lets clinicians inspect the underlying inline SVG thoracic schematic unobstructed.

3. **Zero-Bloat Performance for Legacy Hospital Hardware**
   - Uses system fonts (`-apple-system`, `Segoe UI`, `Roboto`), `tabular-nums` for aligned clinical metrics, and lightweight CSS/SVG with no external CDNs or heavy WebGL—ensuring fast rendering on air-gapped networks and older PACS/Citrix workstations.
