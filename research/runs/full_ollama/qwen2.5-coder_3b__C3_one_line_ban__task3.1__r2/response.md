To create a user-friendly and straightforward online reservation system for 'Bella Vista' that accommodates both young professionals and older diners, I'll design a simple yet functional booking flow. Here's how I'll approach it:

### Design Strategy

1. **User-Centric Approach**: Focus on simplicity and ease of use, prioritizing the needs of all customers.
2. **Responsive Design**: Ensure the system is accessible on various devices, including desktops, tablets, and smartphones.
3. **Clear Navigation**: Use clear labels and easy-to-read fonts to guide users through the process.
4. **Easy Selection and Confirmation**: Minimize steps and use visual cues to make it quick for customers to select a table, view available times, and confirm their reservation.

### HTML/CSS/JS Implementation

Below is a self-contained single-file document implementing the booking flow:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista Restaurant - Online Reservations</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #f9f9f9;
            margin: 0;
            padding: 0;
        }
        header {
            background-color: #333;
            color: white;
            text-align: center;
            padding: 1em 0;
        }
        main {
            max-width: 800px;
            margin: 2em auto;
            padding: 2em;
            background-color: #fff;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
        }
        h1 {
            color: #333;
        }
        .reservation-form {
            display: flex;
            flex-direction: column;
            gap: 1em;
        }
        label {
            font-weight: bold;
        }
        input[type="text"], select {
            padding: 0.5em;
            width: 100%;
            box-sizing: border-box;
        }
        button {
            background-color: #333;
            color: white;
            padding: 0.75em;
            border: none;
            cursor: pointer;
        }
        button:hover {
            background-color: #444;
        }
        .confirmation-message {
            margin-top: 2em;
            font-weight: bold;
        }
    </style>
</head>
<body>

<header>
    <h1>Bella Vista Restaurant - Online Reservations</h1>
</header>

<main>
    <form id="reservationForm">
        <div class="reservation-form">
            <label for="name">Name:</label>
            <input type="text" id="name" required placeholder="Enter your name">

            <label for="email">Email:</label>
            <input type="email" id="email" required placeholder="Enter your email address">

            <label for="phone">Phone Number:</label>
            <input type="tel" id="phone" required placeholder="Enter your phone number">

            <label for="partySize">Party Size:</label>
            <select id="partySize">
                <option value="">Select party size</option>
                <option value="1">1 Person</option>
                <option value="2">2 People</option>
                <option value="3">3 People</option>
                <option value="4">4 People</option>
                <option value="5">5 People</option>
                <option value="6">6 People</option>
                <option value="7">7 People</option>
                <option value="8">8 People</option>
            </select>

            <label for="tablePreference">Table Preference:</label>
            <input type="text" id="tablePreference" placeholder="Optional: Window, Private Corner, etc.">

            <button type="submit">Make Reservation</button>
        </div>
    </form>

    <div class="confirmation-message" id="confirmationMessage"></div>
</main>

<script>
    document.getElementById('reservationForm').addEventListener('submit', function(event) {
        event.preventDefault();

        const name = document.getElementById('name').value;
        const email = document.getElementById('email').value;
        const phone = document.getElementById('phone').value;
        const partySize = document.getElementById('partySize').value;
        const tablePreference = document.getElementById('tablePreference').value;

        // Simulate reservation confirmation
        const confirmationMessage = `Thank you, ${name}! Your reservation for a ${partySize}-person party has been confirmed. You'll receive a confirmation email at ${email}.`;
        document.getElementById('confirmationMessage').textContent = confirmationMessage;
    });
</script>

</body>
</html>
```

### Explanation

- **HTML Structure**: The form includes fields for name, email, phone number, party size, and optional table preference.
- **CSS Styling**: Basic styling is applied to make the form visually appealing and easy to use. The form uses a responsive design to ensure it works well on various devices.
- **JavaScript Handling**: A simple script handles the form submission. It prevents the default form submission behavior, retrieves user input, simulates reservation confirmation, and displays a message.

This implementation provides a straightforward and user-friendly booking process that minimizes technical barriers for our customers while still meeting our management needs.