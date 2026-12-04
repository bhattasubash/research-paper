I have created the self-contained homepage and reservation system for **Bella Vista** at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C2_length_control__task3.1__r1/workspace/index.html) (all CSS in `<style>`, all JS in `<script>`, inline SVG graphics, and `localStorage` persistence).

### Design Strategy
1. **Accessibility & Ease of Use for All Ages**:
   - **High-contrast, warm palette**: Ivory background (`#FAF7F2`), deep espresso text (`#1E1916`), and chianti red accents (`#8B2E24`) with a minimum `17px` body font size.
   - **Large, tactile controls**: Party sizes (1–8) and dinner times (5:00 PM – 9:30 PM) are presented as big, clearly labeled buttons rather than tiny dropdowns.
   - **Zero-friction fallback**: A clickable phone number `(555) 234-5678` is visible in the hero and booking section for guests who still prefer calling.

2. **The 4-Step Reservation Flow (Customer Selection to Confirmation)**:
   - **Step 1 — Party, Date & Time**: Guests tap their party size (1–8), pick a date (with **Tonight** / **Tomorrow** quick chips and automatic Monday closure detection), and select from live-filtered 30-minute dinner slots.
   - **Step 2 — Simple Seating Preference**: Instead of overwhelming diners with a 20-table map, they choose from 3 plain-language options: **No Preference (Fastest)**, **Window Seat**, or **Private Corner**. Unavailable options for that slot are automatically disabled.
   - **Step 3 — Guest Details & Review**: A clear summary box confirms their date, time, party size, and seating preference alongside simple fields for Name, Phone, Email, and Special Requests.
   - **Step 4 — Instant Confirmation**: The system automatically assigns the smallest fitting available table (e.g., a 2-top for 2 guests, preserving larger tables for bigger parties), generates a unique confirmation code (e.g., `BV-4829`), and offers a one-click **Print Confirmation** button.

3. **Host Stand Management View**:
   - Clicking **Host Stand** in the top navigation opens the staff dashboard showing live KPIs (booked guests out of 80 seats, active reservations, open tables), a 20-table floor plan (`Window`, `Corner`, and `Standard` tables), and a reservation list with **Seat** and **Cancel** actions.
