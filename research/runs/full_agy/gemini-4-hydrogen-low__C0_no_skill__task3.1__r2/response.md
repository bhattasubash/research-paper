I have created the self-contained single-file homepage and reservation system at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C0_no_skill__task3.1__r2/workspace/index.html).

### Design Strategy

1. **Accessible, Low-Friction UX for All Ages**
   - **High contrast & large typography**: Uses an `18px` base font size, clear serif headings paired with clean sans-serif form controls, and high-contrast warm tones (`#1f1a17` ink on `#faf7f2` / `#ffffff`).
   - **No account required**: Guests never have to create a password or download an app.
   - **Clear 3-step progression**: A visible stepper (*1. Date & Party → 2. Time & Seating → 3. Your Details*) prevents overwhelming less tech-savvy diners with a long form.

2. **Reservation Flow (Selection to Confirmation)**
   - **Step 1 (Date & Party)**: Validates that the selected date is Tuesday–Sunday (automatically blocking Mondays with a clear message) and restricts online party sizes to 1–8 guests.
   - **Step 2 (Time & Seating)**: Displays 30-minute dinner slots from `5:00 PM` to `9:00 PM`. Slots with no remaining capacity for the party size are automatically disabled. Guests can optionally pick **Best Available**, **Window Seat**, or **Private Corner** without having to read a complex floor plan.
   - **Step 3 (Guest Details)**: Collects only essentials (Name and Phone Number, with Email and Special Requests optional).
   - **Step 4 (Confirmation)**: Generates a unique confirmation code (e.g., `BV-4102`), assigns the smallest fitting table in the preferred zone, and displays a clear summary with the restaurant's phone number for any changes.

3. **Host & Table Management (`Host View`)**
   - Clicking **Host View** in the top navigation opens the staff management panel.
   - Tracks live capacity across **20 tables (80 seats)**—6 Window, 4 Private Corner, and 10 Main Dining—persisted in `localStorage`, with date filtering and one-click cancellation.
