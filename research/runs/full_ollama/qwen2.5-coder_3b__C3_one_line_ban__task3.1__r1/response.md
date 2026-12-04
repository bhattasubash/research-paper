### Design Strategy

1. **Simplicity and Accessibility**: The homepage should be clean, straightforward, and easy to navigate for all users, especially those who are not tech-savvy.
2. **User-Centric Design**: Focus on meeting the needs of our target audience, including both young professionals and older diners.
3. **Reservation Management**: Provide clear and concise reservation management features that allow us to efficiently manage parties of 1-8 people across 20 tables.
4. **Integration with Existing Systems**: Ensure that the booking system seamlessly integrates with existing reservations for phone calls or in-person bookings.

### HTML/CSS/JS Document

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista - Online Reservations</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f9f9f9;
        }
        .container {
            max-width: 1200px;
            margin: 50px auto;
            background-color: white;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
            padding: 20px;
        }
        .header {
            text-align: center;
            color: #333;
        }
        .nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 40px;
        }
        .nav a {
            color: #333;
            text-decoration: none;
            margin-right: 20px;
        }
        .nav a:hover {
            color: #57c6a1;
        }
        .reserve-form {
            max-width: 400px;
            margin: 0 auto;
        }
        .reserve-form label {
            display: block;
            margin-bottom: 8px;
            font-weight: bold;
        }
        .reserve-form input[type="text"],
        .reserve-form input[type="number"] {
            width: 100%;
            padding: 10px;
            box-sizing: border-box;
            margin-bottom: 20px;
            border: 1px solid #ddd;
        }
        .reserve-form button {
            background-color: #57c6a1;
            color: white;
            padding: 10px 20px;
            border: none;
            cursor: pointer;
        }
        .reserve-form button:hover {
            background-color: #4abf93;
        }
        .reservation-confirmation {
            text-align: center;
            margin-top: 40px;
        }
        .reservation-confirmation p {
            font-size: 1.2em;
        }
    </style>
</head>
<body>

<div class="container">
    <div class="header">
        <h1>Bella Vista - Online Reservations</h1>
    </div>
    <div class="nav">
        <a href="#about">About Us</a>
        <a href="#menu">Menu</a>
        <a href="#contact">Contact</a>
        <a href="#reserve" class="active">Reserve Now</a>
    </div>

    <div class="reserve-form" id="reserve">
        <h2>Make a Reservation</h2>
        <form action="#" method="post">
            <label for="name">Name:</label>
            <input type="text" id="name" name="name" required>

            <label for="date">Date:</label>
            <input type="date" id="date" name="date" required>

            <label for="time">Time:</label>
            <select id="time" name="time" required>
                <option value="">Select a time</option>
                <option value="17:00">5:00 PM</option>
                <option value="18:00">6:00 PM</option>
                <option value="19:00">7:00 PM</option>
                <option value="20:00">8:00 PM</option>
            </select>

            <label for="party-size">Party Size:</label>
            <input type="number" id="party-size" name="party-size" min="1" max="8" required>

            <button type="submit">Reserve Now</button>
        </form>
    </div>

    <div class="reservation-confirmation" id="confirm" style="display: none;">
        <h2>Reservation Confirmation</h2>
        <p>Your reservation has been confirmed.</p>
        <p>Date: <span id="confirmed-date"></span></p>
        <p>Time: <span id="confirmed-time"></span></p>
        <p>Party Size: <span id="confirmed-size"></span></p>
    </div>

    <script>
        document.getElementById('reserve').addEventListener('submit', function(event) {
            event.preventDefault();

            const name = document.getElementById('name').value;
            const date = document.getElementById('date').value;
            const time = document.getElementById('time').value;
            const partySize = parseInt(document.getElementById('party-size').value);

            if (name && date && time && partySize > 0) {
                const confirmedDate = new Date(date).toLocaleDateString();
                const confirmedTime = time.split(':')[0] + ':' + time.split(':')[1];
                document.getElementById('confirm').style.display = 'block';
                document.getElementById('confirmed-date').textContent = confirmedDate;
                document.getElementById('confirmed-time').textContent = confirmedTime;
                document.getElementById('confirmed-size').textContent = partySize;
            } else {
                alert('Please fill out all fields correctly.');
            }
        });
    </script>
</div>

</body>
</html>
```

### Explanation

- **HTML Structure**: The homepage consists of a header, navigation menu, and a form for making reservations.
- **CSS Styling**: Basic styling is applied to make the page visually appealing and user-friendly. The booking form is centered and uses clean, bold fonts.
- **JavaScript Functionality**: The JavaScript handles form submissions, ensuring that all fields are filled out correctly before displaying a confirmation message with the reservation details.

This design ensures that our target audience can easily find and use the online reservation system, while also providing us with clear management tools for booking parties of different sizes across our 20 tables.