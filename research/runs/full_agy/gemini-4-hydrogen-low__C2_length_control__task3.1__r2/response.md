I have created the self-contained single-file homepage and reservation system at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C2_length_control__task3.1__r2/workspace/index.html) (with all CSS in `<style>`, all JavaScript in `<script>`, inline SVG branding, and no external dependencies).

### Design Strategy
1. **Accessible for Non-Tech-Savvy Diners**:
   - **High-contrast, legible typography**: Warm cream background (`#faf7f2`), dark ink (`#231f1d`), 17px base font size, and large, clearly labeled tap targets.
   - **No account or app required**: Guests can book in under a minute using only their name and phone number.
   - **Clear guardrails**: Mondays are automatically flagged as closed with a plain-language notice, and unavailable time slots are crossed out rather than throwing confusing errors.

2. **3-Step Booking Flow (Customer Selection → Confirmation)**:
   - **Step 1 — Party & Date**: Guests tap a button for 1–8 guests and pick a Tuesday–Sunday dinner date.
   - **Step 2 — Time & Seating**: Available dinner slots (5:00 PM – 9:00 PM) are checked live against Bella Vista's 20 tables (80 seats). Instead of forcing guests to read a complex floor plan, an optional **Seating Preference** selector (*Best Available*, *Window Seat*, *Private Corner*, *Main Dining*) lets them express a preference without slowing down the flow.
   - **Step 3 — Your Details & Confirmation**: Guests enter their full name, phone number, and any optional notes (e.g., allergies or anniversary). On submission, the system automatically assigns the smallest fitting available table in their preferred zone, saves the booking to `localStorage`, and displays a confirmation screen with a unique code (e.g., `BV-104`) and assigned table.

3. **Hostess & Table Management View**:
   - Clicking **Hostess View** in the top navigation opens a dedicated management panel showing live counts for **Reservations**, **Guests Booked (out of 80)**, **Tables Assigned (out of 20)**, and **Seated Now** for any selected date, with one-click **Seat** and **Cancel** actions.
