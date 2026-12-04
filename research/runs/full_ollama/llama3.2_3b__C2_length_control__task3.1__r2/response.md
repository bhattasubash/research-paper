I'd love to help you create a user-friendly online reservation system for your upscale Italian restaurant, Bella Vista.

**Design Strategy:**

To cater to both young professionals and older diners who aren't tech-savvy, I'll design a clean, intuitive, and responsive website that uses clear typography, ample whitespace, and a simple booking flow. The goal is to minimize cognitive load while providing essential management features for your team.

**Home Page:**

Here's the HTML, CSS, and JavaScript code for the homepage:
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Bella Vista | Online Reservations</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <header>
    <nav>
      <ul>
        <li><a href="#home">Home</a></li>
        <li><a href="#reservation-form">Make a Reservation</a></li>
        <li><a href="#about">About Us</a></li>
      </ul>
    </nav>
  </header>
  <main>
    <section id="hero">
      <h1>Bella Vista</h1>
      <p>Dine with us in downtown's premier Italian restaurant.</p>
      <button>Make a Reservation</button>
    </section>
    <section id="reservation-form">
      <h2>Reservation Form</h2>
      <form id="reservation-form">
        <label for="name">Name:</label>
        <input type="text" id="name" name="name"><br><br>
        <label for="email">Email:</label>
        <input type="email" id="email" name="email"><br><br>
        <label for="phone">Phone:</label>
        <input type="tel" id="phone" name="phone"><br><br>
        <select id="party-size">
          <option value="1">1</option>
          <option value="2">2</option>
          <option value="3">3</option>
          <option value="4">4</option>
          <option value="5">5</option>
          <option value="6">6</option>
          <option value="7">7</option>
          <option value="8">8</option>
        </select><br><br>
        <button>Book Now</button>
      </form>
    </section>
  </main>
  <footer>
    <p>&copy; 2023 Bella Vista. All rights reserved.</p>
  </footer>
  <script src="script.js"></script>
</body>
</html>
```

```css
/* styles.css */
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

header {
  background-color: #333;
  color: #fff;
  padding: 1em;
  text-align: center;
}

nav ul {
  list-style: none;
  margin: 0;
  padding: 0;
}

nav li {
  display: inline-block;
  margin-right: 20px;
}

nav a {
  color: #fff;
  text-decoration: none;
}

main {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 2em;
}

#hero {
  background-image: url('background.jpg');
  background-size: cover;
  height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}

#reservation-form {
  max-width: 600px;
  padding: 2em;
  border-radius: 10px;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
}

label {
  display: block;
  margin-bottom: 10px;
}

input[type="text"], input[type="email"], input[type="tel"] {
  width: 100%;
  padding: 10px;
  border: none;
  border-radius: 5px;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
}

select {
  width: 100%;
  padding: 10px;
  border: none;
  border-radius: 5px;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
}

button[type="submit"] {
  background-color: #333;
  color: #fff;
  padding: 10px 20px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

button[type="submit"]:hover {
  background-color: #444;
}
```

```javascript
// script.js
const reservationForm = document.getElementById('reservation-form');

reservationForm.addEventListener('submit', (e) => {
  e.preventDefault();
  const name = document.getElementById('name').value;
  const email = document.getElementById('email').value;
  const phone = document.getElementById('phone').value;
  const partySize = document.getElementById('party-size').value;

  // Send data to backend API
  fetch('/make_reservation', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      name,
      email,
      phone,
      partySize,
    }),
  })
    .then((response) => response.json())
    .then((data) => console.log(data))
    .catch((error) => console.error(error));
});
```
This design uses a simple, responsive layout and a clean booking form that is easy to fill out. The form sends data to a backend API using the `fetch` API, which will handle the logic for processing reservations.

**Booking Flow:**

1. When a user visits the website, they are presented with a hero section showcasing the restaurant's name and tagline.
2. They click on the "Make a Reservation" button, which takes them to a reservation form.
3. The user fills out the form, selecting their party size from a dropdown menu.
4. Once the form is complete, they click the "Book Now" button.
5. The form data is sent to the backend API, where it will be processed and stored in a database.
6. If the reservation is successful, the user will receive a confirmation message with details about their reservation.

**Management Features:**

1. The backend API will handle tasks such as:
	* Storing reservations in a database
	* Sending confirmation emails to customers
	* Providing real-time updates on available tables and wait times
2. The API can also be integrated with third-party services such as payment gateways, calendar systems, or social media platforms.

**Security Considerations:**

1. The website should use HTTPS encryption to secure data transmitted between the client and server.
2. The backend API should validate user input data to prevent SQL injection attacks.
3. The database should be configured with proper access controls and security measures.

This design provides a solid foundation for an online reservation system that is easy to use and manage. By following these guidelines, you can create a seamless experience for your customers while ensuring the security and integrity of your data.