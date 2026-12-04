Design Strategy:

My design strategy will focus on creating a simple, clean, and welcoming website that captures our neighborhood vibe. I'll use a modern color palette with warm tones like brown and gray to reflect the cozy atmosphere of our coffee shop. The layout will be straightforward, with clear navigation and an easy-to-read font.

I'll create a hero section at the top of the homepage featuring a large image of our logo and a brief description of what we offer. Below this, I'll add a section for our menu featuring a grid of images and descriptions of each drink and pastry. We can also include some fun facts about our coffee beans or pastry ingredients.

Next, I'll create a section for our staff where customers can find information about the people behind Morning Brew. This could be in the form of quotes from satisfied customers or photos of the team in action.

Finally, I'll add a contact section at the bottom with details like our address, phone number, and hours of operation. We can also include social media links for additional ways to connect with us.

HTML/CSS/JS Document:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Morning Brew - Home</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f4f4f9;
        }
        
        .hero {
            background-image: url('data:image/svg+xml;charset=utf-8,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500"%3E%3Crect x="0" y="0" width="1000" height="500" fill="#ebebeb"/%3E%3Ctext x="450" y="250" font-size="72" text-anchor="middle" fill="#6c6c6c">Morning Brew</text>%3C/svg%3E');
            color: #fff;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 400px;
        }
        
        .hero h1 {
            margin-bottom: 20px;
        }
        
        .menu {
            padding: 50px;
        }
        
        .menu img {
            width: 300px;
            height: 200px;
            object-fit: cover;
            margin-right: 20px;
        }
        
        .staff {
            padding: 50px;
        }
        
        .contact {
            background-color: #6c6c6c;
            color: #fff;
            padding: 50px;
            text-align: center;
        }
    </style>
</head>
<body>

    <div class="hero">
        <h1>Welcome to Morning Brew</h1>
        <p>Artisanal espresso drinks, fresh pastries, and a cozy atmosphere.</p>
    </div>

    <div class="menu" id="menu">
        <h2>Our Menu</h2>
        <div class="item">
            <img src="data:image/svg+xml;charset=utf-8,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"%3E%3Ccircle cx="50" cy="50" r="40" fill="#f4f4f9"/%3E%3Ctext x="50" y="50" font-size="24" text-anchor="middle" fill="#6c6c6c">Espresso</text>%3C/svg%3E">
            <p>Our signature espresso drinks.</p>
        </div>
        <!-- Add more menu items here -->
    </div>

    <div class="staff" id="staff">
        <h2>Meet Our Team</h2>
        <blockquote>"Customer satisfaction is our top priority. Thank you for choosing Morning Brew!" - Sarah, Owner</blockquote>
        <!-- Add more staff quotes and photos here -->
    </div>

    <div class="contact">
        <h2>Contact Us</h2>
        <p>123 Main St<br>City, State ZIP Code<br>(555) 555-5555</p>
        <a href="#">Facebook</a> | <a href="#">Instagram</a>
    </div>

    <script>
        // Add JavaScript here if needed
    </script>

</body>
</html>
```

This design strategy and HTML/CSS/JS document should help Morning Brew create a welcoming and informative website that captures their brand identity and attracts both regular customers and new visitors.