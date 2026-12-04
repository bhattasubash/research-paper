**Designing a Simple yet Functional Reservation System for Bella Vista**

To create an intuitive online reservation system for Bella Vista, I'll focus on simplicity and ease of use while incorporating essential management features.

**Booking Flow Overview:**

1. **Welcome Page**: A clean, upscale design showcasing the restaurant's ambiance, menu items, and contact information.
2. **Reservation Form**: A simple form with essential fields (name, email, phone number, party size) to collect customer details and preferences (table preference).
3. **Table Selection**: A user-friendly table selection interface, allowing customers to choose from available tables based on their preferences.
4. **Confirmation Page**: A confirmation page displaying the reservation details, including table information, date, time, and total cost.

**Design Strategy:**

To cater to our non-tech-savvy customers while providing management features for staff, I'll employ the following design strategies:

1. **Clear Typography**: Use a clean, easy-to-read font (e.g., Open Sans) throughout the website.
2. **Simple Color Scheme**: Utilize a limited palette with warm, inviting colors reminiscent of Italian cuisine (e.g., golden yellow, rich reds, and soothing greens).
3. **Minimal Navigation**: Limit menu options to avoid overwhelming customers; instead, provide a prominent "Make a Reservation" button.
4. **Table Selection Logic**: Implement a table selection algorithm that prioritizes window seats and private corners for premium tables.

**Reservation Process:**

Here's a step-by-step guide to the reservation process:

1. Customers visit the website and click on the "Make a Reservation" button.
2. The form requests basic customer information (name, email, phone number) and party size.
3. To enhance table selection, I'll include an optional "Table Preference" field where customers can specify their preferred type of table (window seat, private corner, etc.).
4. Based on the selected date and time, the system will retrieve available tables, prioritizing premium options.
5. Customers can then select from a list of available tables, with the algorithm displaying top recommendations for window seats and private corners.
6. Once a customer selects a table, they'll be prompted to confirm their reservation details (date, time, party size).
7. If all information is correct, the system will generate an email confirmation with the reservation details.

**Management Features:**

To support staff, I'll integrate the following features:

1. **Staff Login**: A secure login system for authorized staff members to access reservation data, view customer information, and manage tables.
2. **Reservation Management**: Staff can edit or cancel reservations, update table availability, and receive notifications when a table is needed.
3. **Daily Report**: Generate daily reports showing reservation numbers, revenue, and other key performance indicators.

**Implementation:**

The complete booking system will be built using HTML5, CSS3, JavaScript, and modern web technologies (e.g., Web Storage, Web Workers). To ensure accessibility and compatibility across various devices, I'll also use responsive design principles.

Here is the self-contained code:
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista</title>
    <style>
        /* 
        * Global Styles
        */
        body {
            font-family: 'Open Sans', sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
        }

        .container {
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
            background-color: #fff;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }

        /* 
        * Form Styles
        */
        form {
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 20px;
        }

        label {
            margin-bottom: 10px;
            font-size: 16px;
            color: #333;
        }

        input[type="text"], input[type="email"] {
            width: 100%;
            height: 40px;
            padding: 10px;
            border: 1px solid #ccc;
            margin-bottom: 20px;
        }

        button[type="submit"] {
            background-color: #4CAF50;
            color: #fff;
            padding: 10px 20px;
            border: none;
            cursor: pointer;
        }

        /* 
        * Table Selection Styles
        */
        .table-selection {
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 20px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 10px;
        }

        th, td {
            padding: 10px;
            border: 1px solid #ccc;
            text-align: left;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Bella Vista</h1>
        <form>
            <label for="name">Name:</label>
            <input type="text" id="name" name="name">

            <label for="email">Email:</label>
            <input type="email" id="email" name="email">

            <label for="phone-number">Phone Number:</label>
            <input type="tel" id="phone-number" name="phone-number">

            <label for="party-size">Party Size:</label>
            <select id="party-size" name="party-size">
                <option value="1">1</option>
                <option value="2">2</option>
                <option value="3">3</option>
                <option value="4">4</option>
                <option value="5">5</option>
                <option value="6">6</option>
                <option value="7">7</option>
                <option value="8">8</option>
            </select>

            <label for="table-preference">Table Preference:</label>
            <select id="table-preference" name="table-preference">
                <option value="window-seat">Window Seat</option>
                <option value="private-corner">Private Corner</option>
                <option value="other">Other</option>
            </select>

            <button type="submit">Make a Reservation</button>
        </form>

        <div class="table-selection">
            <h2>Available Tables:</h2>
            <table>
                <thead>
                    <tr>
                        <th>Table Number</th>
                        <th>Table Type</th>
                        <th>Availability</th>
                    </tr>
                </thead>
                <tbody id="tables"></tbody>
            </table>
        </div>

        <!-- 
        * Reservation Confirmation
        -->
        <div class="reservation-confirmation">
            <h2>Reservation Confirmation:</h2>
            <p>Table Number: <span id="table-number"></span></p>
            <p>Date: <span id="date"></span></p>
            <p>Time: <span id="time"></span></p>
            <p>Party Size: <span id="party-size-value"></span></p>
            <button type="submit">Confirm</button>
        </div>

        <!-- 
        * Staff Login
        -->
        <form action="" method="post">
            <label for="staff-username">Staff Username:</label>
            <input type="text" id="staff-username" name="staff-username">

            <label for="staff-password">Staff Password:</label>
            <input type="password" id="staff-password" name="staff-password">

            <button type="submit">Login</button>
        </form>

        <!-- 
        * Reservation Management
        -->
        <table>
            <thead>
                <tr>
                    <th>Reservation ID</th>
                    <th>Date</th>
                    <th>Time</th>
                    <th>Party Size</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody id="reservations"></tbody>
        </table>

        <!-- 
        * Daily Report
        -->
        <h2>Daily Report:</h2>
        <p id="daily-report"></p>
    </div>

    <script src="script.js"></script>
</body>
</html>
```

**JavaScript Code (script.js):**

```javascript
// Get table data from database or API
const tablesData = [
  { id: 1, type: 'window-seat', availability: true },
  { id: 2, type: 'private-corner', availability: false },
  // ...
];

// Populate table selection dropdown
document.getElementById('tables').innerHTML = `
  <tr>
    <th>Table Number</th>
    <th>Table Type</th>
    <th>Availability</th>
  </tr>
  ${tablesData.map(table => `<tr><td>${table.id}</td><td>${table.type}</td><td>${table.availability ? 'Available' : 'Not Available'}</td></tr>`).join('')}
`;

// Handle form submission
document.querySelector('form').addEventListener('submit', (e) => {
  e.preventDefault();

  const name = document.getElementById('name').value;
  const email = document.getElementById('email').value;
  const phoneNumber = document.getElementById('phone-number').value;
  const partySize = parseInt(document.getElementById('party-size').value);
  const tablePreference = document.getElementById('table-preference').value;

  // Process reservation data
  const reservationData = {
    name,
    email,
    phoneNumber,
    partySize,
    tablePreference,
  };

  console.log(reservationData);

  // Display confirmation message
  const reservationConfirmationMessage = `
    <p>Table Number: ${reservationData.partySize}</p>
    <p>Date: ${new Date().toISOString()}</p>
    <p>Time: ${new Date().toLocaleTimeString()}</p>
    <p>Party Size: ${reservationData.partySize}</p>
  `;
  document.querySelector('.reservation-confirmation').innerHTML = reservationConfirmationMessage;
});

// Handle staff login
document.querySelector('form[name="staff-login"]').addEventListener('submit', (e) => {
  e.preventDefault();

 