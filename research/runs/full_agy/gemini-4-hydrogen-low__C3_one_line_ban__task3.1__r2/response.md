Using: `one-line-ban`

I have created the self-contained single-file webpage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C3_one_line_ban__task3.1__r2/workspace/index.html) with all CSS, JavaScript, and inline SVG graphics embedded.

### Design Strategy & Booking Flow

1. **Visual Aesthetic & Readability (Upscale & Accessible)**
   - **Color Palette**: Uses a deep espresso/charcoal canvas (`#120e0d`) with warm gold (`#d4af37`) and high-contrast ivory text (`#f2ebe1`) to convey an upscale evening dining atmosphere while ensuring strong legibility for older guests.
   - **Typography & Controls**: Pairs classic serif headings with a clean sans-serif font for all form inputs, buttons, and schedules, using large touch targets and clear labels.

2. **3-Step Customer Booking Flow**
   - **Step 1 — Party & Date**: Guests tap a large button for their party size (`1–8 Guests`) and pick a date. Mondays are automatically blocked with a clear, plain-language message since the restaurant is closed.
   - **Step 2 — Time & Optional Seating**: Displays available dinner slots (`5:00 PM – 9:30 PM`). Capacity is checked against the 20-table / 80-seat limit per slot. Rather than a confusing floorplan, guests can optionally tap one of three simple cards: *Best Available*, *Window Seat*, or *Private Corner*.
   - **Step 3 — Details & Confirmation**: Requires only Full Name and Phone Number (with optional Email and Special Requests). Upon submission, the guest receives a clear confirmation card with a unique reference code (e.g., `BV-4821`).

3. **Host Stand & Management Features**
   - A discreet **"Staff: Open Host Stand View"** button in the footer toggles a live management panel backed by `localStorage`.
   - Staff can view active bookings, total guests expected out of 80 seats, tables assigned out of 20, and mark parties as **Seat** or **Cancel** in one click.
