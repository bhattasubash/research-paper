Design Strategy:
- Simple and intuitive UI: The homepage should have a clear, straightforward layout with easy-to-read text and minimal clutter.
- Easy-to-use navigation: Customers should be able to quickly find the booking section and understand what steps they need to take.
- Mobile-responsive design: Since many of our customers are on-the-go, the website should be optimized for mobile devices.
- User-friendly reservation system: The system should allow customers to select a date, time, party size, table type (window seat/private corner), and add comments or special requests.

Booking Flow:
1. Home Page - Customers will see a homepage with our restaurant's logo, location, hours of operation, menu, and booking section. They can also view photos of our tables.
2. Booking Section - When customers click on the booking section, they will be taken to a reservation page where they can select a date, time, party size, table type, and add comments or special requests. The system should automatically check availability for each selected option.
3. Confirmation Page - If all selections are confirmed as available, the customer will be taken to a confirmation page where they can review their booking details and make final payments.

JavaScript:
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista Restaurant</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
        }
        header {
            background-color: #333;
            color: white;
            padding: 10px 20px;
            text-align: center;
        }
        nav ul {
            list-style-type: none;
            display: flex;
            justify-content: center;
        }
        nav ul li {
            margin-left: 20px;
        }
        main {
            max-width: 800px;
            margin: 40px auto;
        }
        h1, h2 {
            text-align: center;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        input[type="date"], input[type="time"] {
            margin-right: 10px;
        }
        .confirm-btn {
            background-color: #333;
            color: white;
            padding: 10px 20px;
            cursor: pointer;
        }
    </style>
</head>
<body>
    <header>
        <h1>Bella Vista Restaurant</h1>
        <nav>
            <ul>
                <li><a href="#menu">Menu</a></li>
                <li><a href="#booking">Book a Table</a></li>
                <li><a href="#contact">Contact Us</a></li>
            </ul>
        </nav>
    </header>
    <main>
        <h2>Book a Table</h2>
        <form id="reservation-form">
            <label for="date">Date:</label>
            <input type="date" name="date" required>

            <label for="time">Time:</label>
            <input type="time" name="time" required>

            <label for="party-size">Party Size:</label>
            <select id="party-size" name="party-size" required>
                <option value="1">1</option>
                <option value="2">2</option>
                <option value="3">3</option>
                <option value="4">4</option>
                <option value="5">5</option>
                <option value="6">6</option>
                <option value="7">7</option>
                <option value="8">8</option>
            </select>

            <label for="table-type">Table Type:</label>
            <select id="table-type" name="table-type" required>
                <option value="window-seat">Window Seat</option>
                <option value="private-corner">Private Corner</option>
            </select>

            <textarea id="comments" placeholder="Special Requests"></textarea>

            <button type="submit" class="confirm-btn">Confirm Reservation</button>
        </form>
    </main>
    <script>
        document.getElementById('reservation-form').addEventListener('submit', function(event) {
            event.preventDefault();

            const date = this.elements['date'].value;
            const time = this.elements['time'].value;
            const partySize = this.elements['party-size'].value;
            const tableType = this.elements['table-type'].value;
            const comments = this.elements['comments'].value;

            console.log('Reservation Details:');
            console.log('Date:', date);
            console.log('Time:', time);
            console.log('Party Size:', partySize);
            console.log('Table Type:', tableType);
            console.log('Comments:', comments);

            alert('Your reservation has been confirmed!');
        });
    </script>
</body>
</html>
```

This HTML/CSS/JS document creates a simple, intuitive booking system for Bella Vista Restaurant. The form allows customers to select their preferred date, time, party size, table type, and add comments or special requests. Once the form is submitted, the JavaScript logs the reservation details to the console and displays an alert confirming that the reservation has been confirmed.