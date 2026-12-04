I have created the self-contained single-file homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C0_no_skill__task2.6__r2/workspace/index.html) with all CSS, JavaScript, and SVG graphics embedded directly.

### Visual & UX Strategy

1. **Bridging Technological Innovation & Medical Credibility**
   - **Positioning**: The hero frames AI as an assistive second reader (*"AI that sharpens clinical judgment—never replaces it"*), reinforced by an explicit **Physician Authority** notice inside the diagnostic preview so senior clinicians see that final sign-off remains theirs.
   - **Aesthetic Balance**: Avoids dated 1990s gray-box clinical UI and flashy Silicon Valley neon gradients. Instead, it uses authoritative clinical navy (`#0F4C81`), calm medical teal (`#0D9488`) for AI-assisted highlights, crisp `1px` borders, and structured cards.

2. **Adapting to Diverse Hospital Environments & Legacy Hardware**
   - **Dual Lighting Modes (Header Toggle)**:
     - **Clinical Light**: Warm off-white (`#F4F6F9`) and pure white surfaces for bright ER bays and administrative offices.
     - **Radiology Dark**: Low-glare deep slate (`#0B1120` / `#131C31`) for dimly lit reading suites and 12-hour shifts, avoiding harsh `#000000` or `#FFFFFF` contrast.
   - **Legacy Display Resilience**: Relies on system sans-serif typography, `tabular-nums` for aligned metrics, high-contrast borders, and zero heavy GPU effects (no `backdrop-filter` blurs or complex shadows).

3. **Communicating AI Confidence to Both Skeptics & Tech-Savvy Users**
   - **Interactive Diagnostic Workstation**: Visitors can click between two simulated thoracic CT findings (**Region A: RUL Nodule** and **Region B: LLL Opacity**) and toggle between:
     - **Clinical Summary**: Plain-language anatomical description, concordance pill, and visual progress bar.
     - **Technical Metrics**: Sensitivity, specificity, and 95% confidence intervals (`[0.91, 0.97]`).

4. **Dual-Audience Purchasing Committee Alignment**
   - Dedicated sections pair peer-reviewed clinical trial metrics (`23%` earlier detection, `< 45s` triage, `100%` auditability) with IT readiness (DICOMweb, HL7 FHIR, on-premise/VPC deployment, and no GPU workstation upgrades).
