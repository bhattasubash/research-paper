I have created the self-contained single-file homepage and reservation system at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/pilot_c0_agy/gemini-4-hydrogen-low__C0_no_skill__task3.1__r1/workspace/index.html).

### Design Strategy

1. **Accessible, High-Contrast Visuals for All Ages**
   - **Legibility & Touch Targets**: Uses large, high-contrast typography (`17px` base), clear labels, and minimum `46px` tall buttons/inputs so older or less tech-savvy diners can tap and read comfortably without squinting.
   - **No Account or App Required**: Guests never have to create a password or download anything. A visible phone number fallback `(555) 019-2834` remains in the hero and footer for guests who still prefer calling, and parties larger than 8 are gently directed to call.

2. **3-Step Guided Booking Flow (Customer Selection → Confirmation)**
   - **Step 1 — Party Size, Date & Time**:
     - Guests tap a large number pill (`1`–`8` guests) instead of using a tiny dropdown.
     - Selecting a date automatically blocks **Mondays** with a clear message (*"We are closed on Mondays. Please select a date between Tuesday and Sunday."*).
     - Available 30-minute dinner slots (`5:00 PM` – `9:30 PM`) are calculated in real time against Bella Vista's **20 tables / 80 seats** inventory. Full slots are clearly marked and disabled.
   - **Step 2 — Seating Preference & Guest Details**:
     - Instead of forcing guests to navigate a complex floor-plan map, they choose from four plain-English options: **No Preference (Fastest)**, **Window Seat**, **Private Corner**, or **Main Dining Room**.
     - Only **Full Name** and **Phone Number** are required; Email and Special Requests (allergies, anniversary, wheelchair access) are optional.
   - **Step 3 — Instant Confirmation & Self-Service**:
     - The system automatically assigns the smallest fitting table in the requested zone (or best available) and generates a unique confirmation code (e.g., `BV-1042`).
     - Guests can download an `.ics` calendar invite in one click, or later use the **Already have a reservation?** lookup bar with their code to view or cancel their booking.

3. **Built-In Host / Staff Management View**
   - Clicking **Host / Staff View** in the top navigation opens the management dashboard (persisted in `localStorage` with sample reservations pre-loaded):
     - **Live Capacity**: Shows active bookings, total covers out of 80, currently seated tables, and available tables.
     - **Quick Add (Phone / Walk-In)**: Allows hosts to log phone-in or walk-in guests so online availability stays accurate.
     - **Table & Status Controls**: Hosts can filter by date, mark guests as **Seated**, or **Cancel** bookings.
