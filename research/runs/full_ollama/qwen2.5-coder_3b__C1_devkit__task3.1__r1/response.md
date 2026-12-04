## Design Strategy

### Visual and Structural Choices
1. **Simplicity**: The homepage should be clean and easy to navigate, using large buttons and clear labels to guide users through the reservation process.
2. **Responsive Design**: Ensure the site is mobile-friendly, allowing customers to book from their smartphones or tablets.
3. **User-Centric Design**: Focus on providing a seamless experience for our target audience by understanding their needs and preferences.

### HTML/CSS/JS Structure
Below is a self-contained single-file HTML/CSS/JS document that implements the described reservation flow.

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista Reservation</title>
    <style>
        body {
            font-family: 'Avenir', sans-serif;
            background-color: #F6F4EF;
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
        }
        .container {
            width: 90%;
            max-width: 600px;
            background-color: #FFFFFF;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
            border-radius: 8px;
        }
        h1 {
            text-align: center;
            color: #333;
            padding: 20px 0;
        }
        .section {
            padding: 20px;
        }
        button {
            width: 100%;
            padding: 15px;
            font-size: 16px;
            margin-bottom: 10px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            background-color: #333;
            color: #FFFFFF;
        }
        button:hover {
            background-color: #575757;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Bella Vista Reservation</h1>
        <section class="section">
            <label for="partySize">Party Size:</label>
            <select id="partySize" name="partySize">
                <option value="1">1</option>
                <option value="2">2</option>
                <option value="3">3</option>
                <option value="4">4</option>
                <option value="5">5</option>
                <option value="6">6</option>
                <option value="7">7</option>
                <option value="8">8</option>
            </select>
        </section>
        <section class="section">
            <label for="reservationDate">Reservation Date:</label>
            <input type="date" id="reservationDate" name="reservationDate">
        </section>
        <section class="section">
            <label for="reservationTime">Reservation Time:</label>
            <input type="time" id="reservationTime" name="reservationTime">
        </section>
        <section class="section">
            <button onclick="makeReservation()">Reserve Now</button>
        </section>
    </div>

    <script>
        function makeReservation() {
            const partySize = document.getElementById('partySize').value;
            const reservationDate = document.getElementById('reservationDate').value;
            const reservationTime = document.getElementById('reservationTime').value;

            alert(`Thank you for your reservation! We will confirm with you soon.`);

            // Placeholder for actual reservation logic
        }
    </script>
</body>
</html>
```

### Explanation of the Design and Code

1. **Structure**: The HTML is organized into sections for each input field (party size, date, time) and a button to trigger the reservation process.
2. **CSS**: Basic styling is applied to center the content, give it a clean look with rounded corners, and make the buttons visually appealing.
3. **JavaScript**: The `makeReservation` function is triggered when the user clicks the "Reserve Now" button. It retrieves the values entered by the user and displays an alert message confirming their reservation.

This design ensures that users can easily book their tables without needing to know how to use a computer or navigate complex forms, while still providing all the necessary information for management purposes.