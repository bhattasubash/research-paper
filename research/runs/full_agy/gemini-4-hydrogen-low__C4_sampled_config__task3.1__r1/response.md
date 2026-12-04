I have created the self-contained single-file homepage and reservation system for **Bella Vista** at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C4_sampled_config__task3.1__r1/workspace/index.html).

### Sampled Design Configuration (`p = 0.14`)
Following `.agents/skills/sampled-design-config/SKILL.md`, I discarded high-typicality dark/gold templates and selected **Archival Travertine & Espresso (`p = 0.14`)**:
1. **Surface Polarity & Palette**: Warm travertine `#faf7f2` canvas, `#f1ece3` surface tint, `#1c1917` primary ink, `#7c2d12` Tuscan espresso accent, and `#3f5242` sage.
2. **Typography Pairing**: High-contrast editorial serif (`Georgia`, `Palatino Linotype`, `Book Antiqua`) for headings paired with clean humanist sans (`system-ui`, `Segoe UI`) for legible 16px+ form controls.
3. **Hero Composition**: Asymmetric 7:5 editorial split with dining hours/capacity on the left and a custom inline SVG dining room illustration on the right.
4. **Content & Section Rhythm**: Asymmetric 2-column reservation builder + sticky evening summary, followed by a 3-column dinner menu and a toggleable **Host Desk (Staff)** view.
5. **Corner Geometry & Borders**: Crisp `1px` structural hairlines (`#d6cfc3`) with `2px` architectural corners.
6. **Domain Signature Element**: A 4-step concierge-style inline reservation builder paired with a live 20-table / 80-seat **Host Desk** floor ledger.

### Booking Flow & Management Strategy
- **Simple for Non-Tech-Savvy Diners**:
  - **No account or password required**: Guests book in one linear flow.
  - **Step 1 (Party Size 1–8)**: Large, tactile buttons for 1–8 guests (with a clear note to call for larger groups).
  - **Step 2 (Date & Time)**: Standard date picker that automatically warns if a **Monday** (closed) is selected, plus clear `5:00 PM – 9:30 PM` time-slot buttons that automatically disable when full.
  - **Step 3 (Optional Seating Preference)**: Instead of forcing guests to read a 20-table floor map, they choose from 3 plain-language options: **Best Available**, **Window Seat** (Tables 1–6), or **Private Corner** (Tables 15–20).
  - **Step 4 (Details & Instant Confirmation)**: Name, phone number, and optional dietary/occasion notes generate an immediate confirmation ticket with a code (e.g., `BV-4821`), assigned table, and one-click cancellation.
- **Host Desk Management (`Host Desk (Staff)` button in header)**:
  - Displays live evening metrics (**80 Seats**, **Booked Guests**, **Tables Assigned / 20**, **Remaining Seats**).
  - Shows all **20 tables** across Window, Main Dining, and Private Corner zones, and lets staff mark parties as **Seated** or **Cancelled** (which immediately frees the table for online booking).
