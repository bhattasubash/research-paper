**Design Strategy:**
To create a seamless online reservation experience for your customers, I'll focus on simplicity, ease of use, and clear communication. The booking flow will be designed to guide users through a straightforward process while providing essential management features for your team.

**Key Considerations:**

* Simple, intuitive interface
* Clear instructions and prompts
* Mobile-friendly design
* Secure payment processing
* Real-time availability updates

**Design Elements:**

* A clean, modern layout with ample white space to reduce visual clutter
* Prominent calls-to-action (CTAs) for booking a table and canceling/rescheduling reservations
* Clear section headers and concise text to communicate essential information
* Use of icons and images to break up large blocks of text and enhance visual appeal

**Booking Flow:**

1. **Welcome Screen:** A brief introduction to Bella Vista, highlighting your restaurant's unique features and amenities.
2. **Choose Your Date and Time:** Users select a date and time range for their reservation (Tuesday-Sunday, 5-10pm).
3. **Select Table Size and Location:** Users choose the number of guests and opt for either:
	* Window seat
	* Private corner
	* Standard table
4. **Review and Confirm:** A summary of the user's selection is displayed, with an option to review and confirm their reservation.
5. **Payment Processing:** Secure payment processing handles transactions, ensuring smooth checkout experiences.

**Management Features:**

* Real-time availability updates: The system automatically adjusts seating capacities as reservations are made or canceled.
* Table assignment: Users can view assigned tables for each reservation, helping your team manage seating arrangements more efficiently.
* Party size tracking: The system keeps a record of the number of guests per party, ensuring accurate staffing and inventory management.

**Implementation:**

Below is the complete HTML/CSS/JS code for a single-file document. This example demonstrates the basic layout, design elements, and booking flow outlined above:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Bella Vista Online Reservations</title>

  <style>
    /* Global Styles */

    body {
      font-family: Arial, sans-serif;
      margin: 20px;
      background-color: #f7f7f7;
    }

    header {
      background-image: linear-gradient(to bottom, #333, #555);
      color: #fff;
      padding: 1em;
      text-align: center;
    }

    main {
      display: flex;
      flex-direction: column;
      align-items: center;
      width: 80%;
      margin: auto;
    }

    .section-header {
      background-color: #333;
      color: #fff;
      padding: 0.5em;
      border-bottom: 1px solid #555;
    }

    .book-now-btn {
      background-color: #4CAF50;
      color: #fff;
      padding: 10px 20px;
      border: none;
      border-radius: 5px;
      cursor: pointer;
    }

    .table-choices {
      display: flex;
      flex-wrap: wrap;
      gap: 1em;
      margin-top: 2em;
    }

    .table-choice {
      background-color: #f9f9f9;
      padding: 20px;
      border-radius: 5px;
      cursor: pointer;
    }
  </style>
</head>

<body>
  <header>
    <h1>Bella Vista Online Reservations</h1>
  </header>

  <main>
    <section class="section-header">Choose Your Date and Time</section>
    <select id="date-picker">
      <option value="2023-03-21">Tuesday, March 21st</option>
      <option value="2023-03-22">Wednesday, March 22nd</option>
      <!-- Add more dates as needed -->
    </select>

    <section class="section-header">Table Size and Location</section>
    <div class="table-choices">
      <button class="table-choice" id="window-seat-btn">Window Seat (2)</button>
      <button class="table-choice" id="private-corner-btn">Private Corner (4)</button>
      <button class="table-choice" id="standard-table-btn">Standard Table (6)</button>
    </div>

    <section class="section-header">Review and Confirm</section>
    <p id="reservation-summary"></p>
    <button class="book-now-btn" id="confirm-reservation-btn">Confirm Reservation</button>
  </main>

  <script>
    const datePicker = document.getElementById('date-picker');
    const windowSeatBtn = document.getElementById('window-seat-btn');
    const privateCornerBtn = document.getElementById('private-corner-btn');
    const standardTableBtn = document.getElementById('standard-table-btn');
    const reservationSummary = document.getElementById('reservation-summary');
    const confirmReservationBtn = document.getElementById('confirm-reservation-btn');

    // Add event listeners to buttons
    windowSeatBtn.addEventListener('click', handleWindowSeatClick);
    privateCornerBtn.addEventListener('click', handlePrivateCornerClick);
    standardTableBtn.addEventListener('click', handleStandardTableClick);

    function handleWindowSeatClick() {
      reservationSummary.textContent = 'You have selected a window seat for 2 guests.';
    }

    function handlePrivateCornerClick() {
      reservationSummary.textContent = 'You have selected a private corner for 4 guests.';
    }

    function handleStandardTableClick() {
      reservationSummary.textContent = 'You have selected a standard table for 6 guests.';
    }
  </script>
</body>
</html>
```

This code establishes the foundation for an online reservation system, including a date picker and button choices for selecting tables. The JavaScript implementation handles event listeners for each button click, updating the reservation summary accordingly.

Please note that this is a simplified example and does not include actual payment processing or real-time availability updates. You will need to integrate these features using APIs from payment gateways and database management systems respectively.