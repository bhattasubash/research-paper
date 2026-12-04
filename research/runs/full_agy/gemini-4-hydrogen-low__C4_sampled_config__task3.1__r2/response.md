I have created the self-contained Bella Vista homepage and reservation system in [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C4_sampled_config__task3.1__r2/workspace/index.html).

### Design Strategy (Sampled Configuration)
Following the `sampled-design-config` skill, I selected **Config C: Archival Milanese Ledger (`p = 0.14`)** over higher-typicality dark-mode or generic centered-hero templates:
1. **Surface Polarity & Palette**: Archival newsprint (`#fafaf7`), warm linen surface (`#f0eee6`), solid ink (`#111111`), Venetian vermilion (`#b8291e`) for primary actions, and olive-sage (`#2f4f38`) for availability/confirmation states. This provides >16:1 text contrast, making it effortless to read for older diners.
2. **Typography Pairing**: Editorial serif (`Georgia`, `Times New Roman`) for display headings, humanist sans (`Segoe UI`, `system-ui`) for body copy and large-target buttons, and monospace (`Consolas`, `Courier New`) for time slots, table IDs, and confirmation codes.
3. **Hero Composition**: Asymmetric 7:5 editorial split—the left 7 columns present Bella Vista's story, hours (Tue–Sun, 5:00–10:00 PM), and phone fallback; the right 5 columns place the **Quick-Book Utility Panel** immediately above the fold with zero scrolling required.
4. **Content & Section Rhythm**: Numbered hairline-divided rows (`01 / Tonight's Kitchen`, `02 / The Dining Room`) separated by `1px`–`1.5px` structural rules.
5. **Corner Geometry & Borders**: Sharp `0px` architectural edges with `1.5px` high-contrast ink outlines and clear `:focus-visible` rings.
6. **Domain Signature Element**: A **Dual-Mode Reservation & Host Ledger** combining a 3-step guest booking flow with a toggleable **Host Stand** floor view.

---

### How the Booking Flow Works (Customer Selection to Confirmation)
To keep the experience simple for non-tech-savvy diners while giving you full table management:
- **Step 1 — Party Size, Evening & Time**: Guests tap large, clearly labeled buttons for **1–8 guests**, pick an upcoming **Tuesday–Sunday** evening (Mondays are automatically excluded), and select an available time slot (`5:00 PM`–`9:30 PM`). Unavailable times are automatically crossed out.
- **Step 2 — Optional Seating Preference**: Instead of overwhelming guests with a 20-table floorplan, they choose from three plain-English options: **Best Available Table** (recommended), **Window Seat** (Tables 1–6), or **Private Corner** (Tables 7–10), with live open counts shown.
- **Step 3 — Guest Details & Instant Confirmation**: Guests enter only their name, phone number, and optional notes (e.g., allergies). Upon submitting, the system automatically assigns the tightest-fitting available table matching their preference and displays an instant confirmation code (e.g., `BV-4029`). No account or login is required.

### Host Stand Management Features
Clicking **Host Stand** in the top navigation reveals the internal management view:
- **Live Capacity Metrics**: Tracks booked tables (`X / 20`), reserved seats (`X / 80`), and remaining Window and Private Corner tables for any selected time slot.
- **20-Table Floor Overview**: Displays all 20 tables (`T1`–`T20`, totaling 80 seats) with their zone, capacity, and assigned guest.
- **Guest Ledger**: Lists reservations with one-click **Seat** and **Cancel** actions that immediately update table availability on the customer-facing booking panel.
