Design Strategy:

To create an intuitive and user-friendly online reservation system, I will focus on a clean and simple design that balances accessibility with key features. The homepage will serve as the main entry point for customers to make reservations.

**Booking Flow:**

1. **Simple Form**: Implement a straightforward form that allows customers to select their preferred date, time slot (5-10pm), party size (1-8 people), and special requests (e.g., window seat or private corner).
2. **Table Options**: Provide a dropdown list of available tables with varying capacities, including a note indicating the table's availability for parties.
3. **Confirmation**: Once the reservation is submitted, display a "Reservation Confirmed" message with a brief summary of the booking details.

To accommodate non-tech-savvy customers and your needs as an upscale restaurant, I will incorporate the following features:

* Clear typography and concise language throughout the form
* A limited number of options to avoid overwhelming users (e.g., only 2-3 table sizes)
* A prominent "Book Now" button with a clear call-to-action
* Integration with your management system for easy data import or export

**Design Elements:**

* Use Bella Vista's existing brand colors and logo to maintain consistency across the website.
* Incorporate high-quality images of the restaurant, including interior shots, outdoor seating areas, and dishes from your menu.
* Utilize a clean, modern font (e.g., Open Sans) for headings and body text.

**Code:**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista - Online Reservations</title>
    <style>
        /* Global Styles */
        body {
            font-family: 'Open Sans', sans-serif;
            background-color: #f2f2f2;
        }
        
        /* Header and Logo */
        header {
            background-image: linear-gradient(to bottom, #fff, #f7f7f7);
            padding: 1em;
            text-align: center;
        }
        
        .logo {
            font-weight: bold;
            font-size: 24px;
            margin-bottom: 0.5em;
        }
        
        /* Form and Table Options */
        form {
            width: 80%;
            max-width: 600px;
            margin: 2em auto;
            padding: 1em;
            border-radius: 10px;
            background-color: #fff;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        
        .table-options {
            margin-bottom: 1em;
        }
        
        .option {
            margin-bottom: 0.5em;
        }
        
        /* Confirmation Message */
        .confirmation-message {
            background-color: #f7f7f7;
            padding: 1em;
            border-radius: 10px;
            margin-top: 2em;
            text-align: center;
        }
        
        /* Button Styles */
        button[type="submit"] {
            background-color: #4CAF50;
            color: #fff;
            padding: 0.5em 1em;
            border: none;
            border-radius: 10px;
            cursor: pointer;
        }
    </style>
</head>
<body>
    <header>
        <img class="logo" src="https://via.placeholder.com/150x100" alt="Bella Vista Logo">
        <h1>Bella Vista - Online Reservations</h1>
    </header>
    
    <form action="#" method="post">
        <label for="date">Date:</label>
        <select id="date" name="date">
            <!-- Populate date options here -->
        </select><br>
        
        <label for="time">Time:</label>
        <select id="time" name="time">
            <option value="17:00">5:00 PM</option>
            <option value="18:00">6:00 PM</option>
            <option value="19:00">7:00 PM</option>
            <option value="20:00">8:00 PM</option>
        </select><br>
        
        <label for="party-size">Party Size:</label>
        <select id="party-size" name="party-size">
            <option value="1">1 Person</option>
            <option value="2">2 People</option>
            <option value="3">3-4 People</option>
            <option value="5-8">5-8 People</option>
        </select><br>
        
        <label for="special-request" class="table-options">Special Request:</label>
        <select id="special-request" name="special-request">
            <!-- Populate table options here -->
        </select><br>
        
        <button type="submit" class="button">Book Now</button>
    </form>
    
    <div class="confirmation-message"></div>

    <script>
        // Handle form submission
        const form = document.querySelector('form');
        const confirmationMessage = document.querySelector('.confirmation-message');

        form.addEventListener('submit', (e) => {
            e.preventDefault();
            
            // TO DO: Implement API call to submit reservation data to your management system
            
            // Display confirmation message for demonstration purposes only
            confirmationMessage.innerHTML = 'Reservation confirmed! We will contact you shortly.';
        });
    </script>
</body>
</html>
```

This code creates a basic online reservation form with dropdown options for date, time, party size, and special requests. When the user submits the form, it triggers an API call (currently commented out) to submit the reservation data to your management system. For demonstration purposes only, it displays a confirmation message when the form is submitted.

Please note that this code should be modified to integrate with your specific database and management system. Additionally, you may want to consider implementing additional features, such as user authentication or real-time availability updates.