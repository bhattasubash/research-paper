Using: anti-slop-design

I have created the self-contained Bella Vista homepage and reservation system in [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C1_devkit__task3.1__r2/workspace/index.html) (all CSS inside `<style>`, all JS inside `<script>`, inline SVG graphics, and no external CDN dependencies).

### Design Strategy
- **Visual Direction & Accessibility**: Warm Italian editorial palette (`#FAF8F5` alabaster background, `#1C1917` espresso ink, `#B84A39` terracotta accent, `#4A5D4E` olive confirmation states) with classic serif headings (`Georgia`) and high-legibility system sans-serif body text. All interactive targets are at least `48px` tall with high-contrast labels so older or less tech-savvy diners can read and tap comfortably.
- **No Overwhelm**: Instead of showing a complex 20-table floor plan to guests, the customer-facing flow uses progressive disclosure across 3 clear steps, with a persistent summary bar and a "Back" button at every stage.

### Customer Booking Flow (Selection to Confirmation)
1. **Step 1 — Party, Date & Time**:
   - Large numbered buttons for party sizes **1–8** (with a clear phone number note for larger groups).
   - Date picker that automatically detects and blocks **Mondays** (closed), showing an inline notice.
   - Dinner time slots (**5:00 PM – 9:30 PM** in 30-minute intervals) that dynamically disable when no matching table is available.
2. **Step 2 — Seating Preference**:
   - Guests choose between **Best Available**, **Window Seat**, or **Private Corner**, with live availability badges.
   - Behind the scenes, `findAvailableTable()` automatically selects the tightest-fitting open table for their party size and zone, keeping window and corner tables free for guests who specifically request them.
3. **Step 3 — Guest Details & Instant Confirmation**:
   - Requires only **Full Name** and **Phone Number** (Email and Special Requests are optional, reducing friction for older diners).
   - Submitting generates an instant confirmation screen with a unique booking code (e.g., `BV-4821`), full summary, and assigned table.

### Host & Management Features
- Click **Host Desk** in the top-right header to switch to the management console:
  - **20-Table / 80-Seat Floor Map**: Color-coded live status (`Available`, `Reserved`, `Seated`) for every table (`T1`–`T20`) at any selected date and time slot.
  - **Reservation Ledger**: Chronological list of the evening's bookings with one-click **Seat** and **Cancel** actions, persisted in `localStorage`.
