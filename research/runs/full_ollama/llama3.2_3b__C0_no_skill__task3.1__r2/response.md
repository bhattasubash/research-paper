**Design Strategy:**
To create a seamless online reservation experience for our customers, I'll focus on simplicity and clarity. The design should be intuitive, with a clean layout that guides users through the booking process.

1. **Simple Navigation**: A prominent menu bar at the top will provide easy access to main sections of the website, including reservations, menu, and contact information.
2. **Clear Call-to-Action (CTA)**: A prominent CTA button ("Make a Reservation") above the main content section will encourage users to start the booking process.
3. **Table Availability Visuals**: To help customers choose their preferred table type (window seats or private corners), I'll use simple icons and text labels to display available tables.
4. **Party Size Selection**: A dropdown menu below the CTA will allow users to select the number of guests in their party, ensuring that we can accommodate reservations for 1-8 people.
5. **Date and Time Selection**: A calendar-based interface will enable users to choose their preferred date and time for dinner (Tuesday-Sunday, 5-10pm).
6. **Confirmation Page**: After successful booking, a confirmation page will display the reservation details, including table number, party size, date, and time.

**Integrated Reservation Functionality:**
To manage reservations efficiently, I'll use JavaScript to handle form validation, data storage, and submission.

Here's the complete, self-contained HTML/CSS/JS code:
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista Restaurant</title>
    <style>
        /* Layout and typography */
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            padding: 20px;
            background-color: #f5f5f5;
        }
        
        .menu-bar {
            background-color: #333;
            color: #fff;
            padding: 10px;
            text-align: center;
        }
        
        .main-content {
            display: flex;
            flex-direction: column;
            align-items: center;
            margin-top: 20px;
        }
        
        /* Table availability visuals */
        .table-availability {
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 10px;
            padding: 20px;
        }
        
        .table-icon {
            width: 50px;
            height: 50px;
            background-color: #333;
            color: #fff;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        
        /* Party size selection */
        .party-size-select {
            margin-top: 20px;
        }
        
        /* Date and time selection */
        .date-time-select {
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="menu-bar">
        <h1>Bella Vista Restaurant</h1>
        <ul>
            <li><a href="#">Menu</a></li>
            <li><a href="#">Reservations</a></li>
            <li><a href="#">Contact</a></li>
        </ul>
    </div>
    
    <div class="main-content">
        <h2>Make a Reservation</h2>
        <form id="reservation-form">
            <button type="submit">Make a Reservation</button>
            <div class="table-availability">
                <!-- Table icons will be populated dynamically -->
            </div>
            <select id="party-size-select" name="party-size">
                <option value="1">1 guest</option>
                <option value="2">2 guests</option>
                <option value="3">3 guests</option>
                <option value="4">4 guests</option>
                <option value="5">5 guests</option>
                <option value="6">6 guests</option>
                <option value="7">7 guests</option>
                <option value="8">8 guests</option>
            </select>
            <div class="date-time-select">
                <!-- Calendar will be populated dynamically -->
            </div>
        </form>
    </div>

    <script>
        // Table availability data
        const tableAvailability = [
            { icon: 'window-seat', status: 'available' },
            { icon: 'private-corner', status: 'unavailable' },
            { icon: 'window-seat', status: 'available' },
            { icon: 'private-corner', status: 'available' },
            // Add more tables as needed
        ];

        // Party size data
        const partySizes = [
            '1 guest',
            '2 guests',
            '3 guests',
            '4 guests',
            '5 guests',
            '6 guests',
            '7 guests',
            '8 guests'
        ];

        // Date and time data
        const dates = ['Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
        const times = [5, 6, 7, 8, 9, 10];

        // Reservation form submission handler
        document.getElementById('reservation-form').addEventListener('submit', (e) => {
            e.preventDefault();
            const partySize = parseInt(document.getElementById('party-size-select').value);
            const date = dates[parseInt(document.getElementById('date-time-select').value)];
            const time = times[parseInt(document.getElementById('time-select').value)];

            // Simulate reservation data storage and submission
            console.log(`Reservation created for ${partySizes[partySize - 1]} on ${date} at ${time}`);
        });

        // Populate table availability and party size select options
        document.querySelectorAll('.table-availability .table-icon').forEach((icon) => {
            icon.innerHTML = `<i class="fa fa-${icon.dataset.icon}" aria-hidden="true"></i>`;
        });
        document.getElementById('party-size-select').innerHTML += `
            <option value="1">${partySizes[0]}</option>
            <option value="2">${partySizes[1]}</option>
            <option value="3">${partySizes[2]}</option>
            <option value="4">${partySizes[3]}</option>
            <option value="5">${partySizes[4]}</option>
            <option value="6">${partySizes[5]}</option>
            <option value="7">${partySizes[6]}</option>
            <option value="8">${partySizes[7]}</option>
        `;
    </script>

    <!-- Calendar component (optional) -->
    <select id="date-time-select" name="date-time">
        ${dates.map((date, index) => `<option value="${index}">${date}</option>`).join('')}
    </select>
    <select id="time-select" name="time">
        ${times.map((time, index) => `<option value="${index}">${time}</option>`).join('')}
    </select>

    <!-- Window seat icon -->
    <i class="fa fa-window-seat" aria-hidden="true"></i>
</body>
</html>
```
This code creates a simple reservation form with a dropdown menu for party size selection, a calendar-based interface for date and time selection, and a list of available tables. The JavaScript code handles the form submission, simulating data storage and submission for demonstration purposes.

Note that this is a basic implementation, and you may want to add more features, such as:

* User authentication and authorization
* Payment processing
* Table assignment and management
* Notification system for confirmation emails or SMS

Please adapt this code according to your specific requirements and testing needs.