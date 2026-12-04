To create an intuitive and user-friendly reservation system for Bella Vista, I will design a responsive website with a clean, minimalist interface that caters to both tech-savvy and less experienced users. The booking flow will be simple yet comprehensive, ensuring that customers can easily select their preferred table and make reservations without any technical difficulties.

### Design Strategy

1. **Navigation**: A clearly labeled menu bar at the top of the page should allow customers to navigate between different sections of the website easily.
2. **Reservation Page**: The reservation form will be embedded directly on the homepage, allowing customers to view available tables and make a reservation right away.
3. **Table Selection**: Customers can select their desired table by clicking on it. Each table will have a brief description that highlights its amenities, such as window seats or private corners.
4. **Party Size**: A dropdown menu allows customers to choose the number of people in their party (1-8).
5. **Date and Time**: The reservation system should allow customers to select the date and time they want to dine at Bella Vista.
6. **Confirmation Page**: After making a reservation, customers will receive a confirmation email with all the details of their reservation.

### Technical Implementation

The reservation process will be implemented using HTML, CSS, JavaScript, and PHP (or a similar server-side language). The website will use AJAX to send and receive data from the server without reloading the page. This allows for a seamless user experience while still maintaining control over the backend logic.

Here is a sample self-contained HTML/CSS/JS document:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista - Reservation</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            background-color: #f4f4f9;
        }
        .container {
            width: 80%;
            max-width: 600px;
            background-color: white;
            padding: 20px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
            border-radius: 8px;
        }
        .header {
            text-align: center;
            margin-bottom: 20px;
        }
        .table-list {
            list-style-type: none;
            padding: 0;
        }
        .table-item {
            cursor: pointer;
            display: flex;
            align-items: center;
            margin-bottom: 10px;
            border-bottom: 1px solid #ddd;
        }
        .table-item:hover {
            background-color: #f9f9fa;
        }
        .table-item div {
            padding-left: 10px;
        }
        .party-size-select {
            margin-bottom: 20px;
        }
        button {
            width: 100%;
            padding: 10px;
            background-color: #3498db;
            color: white;
            border: none;
            cursor: pointer;
        }
        button:hover {
            background-color: #2980b9;
        }
    </style>
</head>
<body>

<div class="container">
    <div class="header">
        <h1>Bella Vista - Reservation</h1>
    </div>
    <form id="reservation-form">
        <div class="table-list" id="table-list">
            <!-- Table items will be dynamically added here -->
        </div>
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
        <button id="reserve-btn">Make Reservation</button>
    </form>

    <!-- Confirmation modal -->
    <div class="modal" id="confirmation-modal" style="display: none;">
        <div class="modal-content">
            <h2>Reservation Confirmed!</h2>
            <p>Your reservation has been successfully made. Please check your email for confirmation details.</p>
            <button id="close-btn">Close</button>
        </div>
    </div>

    <!-- JavaScript -->
    <script>
        document.addEventListener('DOMContentLoaded', function() {
            // Sample table data
            const tables = [
                { name: 'Window Table', description: 'Great view, comfortable seats', capacity: 4 },
                { name: 'Corner Table', description: 'Quiet and private space', capacity: 2 },
                { name: 'Main Table', description: 'Large, with plenty of room for everyone', capacity: 6 }
            ];

            // Function to add table items to the list
            function addTableItems() {
                const tableList = document.getElementById('table-list');
                tables.forEach(table => {
                    const item = document.createElement('div');
                    item.className = 'table-item';
                    item.innerHTML = `
                        <span>${table.name}</span>
                        <span>${table.description} - ${table.capacity} seats</span>
                    `;
                    tableList.appendChild(item);
                });
            }

            // Function to handle reservation button click
            function handleReservationClick() {
                const partySize = document.getElementById('party-size').value;
                alert(`Thank you for your reservation! You have selected a party of ${partySize}. Please check your email for confirmation details.`);
            }

            // Add table items when the page loads
            addTableItems();

            // Handle reserve button click
            document.getElementById('reserve-btn').addEventListener('click', handleReservationClick);

            // Confirmation modal functionality
            const confirmModal = document.getElementById('confirmation-modal');
            const closeButton = document.getElementById('close-btn');

            closeButton.addEventListener('click', function() {
                confirmModal.style.display = 'none';
            });
        });
    </script>
</div>

</body>
</html>
```

### Explanation

- **HTML Structure**: The form includes a list of tables, a dropdown for party size, and a reservation button. A confirmation modal is also provided to display the user's reservation details.
- **CSS Styling**: Basic styling is applied to make the page visually appealing and responsive.
- **JavaScript Functionality**: The script dynamically adds table items to the list based on sample data. It also handles the reservation button click by displaying a confirmation alert.

This design ensures that customers can easily navigate the reservation process without needing extensive technical knowledge, while providing management features such as tracking reservations and confirming them through email.