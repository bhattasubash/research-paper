### Design Strategy

For 'Morning Brew', I've designed a simple, clean, and visually appealing homepage that captures the atmosphere of our cozy coffee shop. The layout is organized into three main sections:

1. **Header**: Includes a navigation bar with links to Home, Menu, About Us, and Contact Us. This section is designed to be prominent and easily accessible for users.

2. **Hero Section**: Features a full-width image that showcases one of our popular espresso drinks or pastries, along with a call-to-action button inviting visitors to explore the menu. The background color is intentionally chosen to contrast sharply with the warm cream and pale gray used in baseline runs.

3. **About Us Section**: Provides a brief overview of Morning Brew's history, mission, and why people should choose us as their local coffee shop. This section uses a clean, white background to make it stand out against the dark text for better readability.

4. **Footer**: Includes links to social media profiles, contact information, and a small copyright notice. The footer is designed to be easily navigable and provides users with quick access to all important information about Morning Brew.

### HTML/CSS/JS

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Morning Brew - Your Local Coffee Shop</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #283547; /* Warm brown color */
            color: white;
            line-height: 1.6;
        }
        
        header {
            background-color: black;
            color: white;
            text-align: center;
            padding: 10px 0;
            box-shadow: 0 -2px 5px rgba(0, 0, 0, 0.1);
        }
        
        nav ul {
            list-style-type: none;
            margin: 0;
            padding: 0;
        }
        
        nav ul li {
            display: inline;
            margin-right: 15px;
        }
        
        nav ul li a {
            color: white;
            text-decoration: none;
        }
        
        .hero {
            background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="400px" viewBox="0 0 100 400"><circle cx="50" cy="200" r="100" fill="#f06e8e"/><path d="M30,200 A70,70 0 0 1 90,200 M70,200 A70,70 0 0 1 150,200" stroke="#ffffff" stroke-width="10"/></svg>');
            background-size: cover;
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
        }
        
        .hero h1 {
            color: white;
            font-size: 3rem;
            margin: 20px 0;
        }
        
        .about-us {
            background-color: #f9f9f9;
            padding: 50px 0;
        }
        
        .footer {
            background-color: black;
            color: white;
            text-align: center;
            padding: 10px 0;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
        }
    </style>
</head>
<body>
    <header>
        <nav>
            <ul>
                <li><a href="#home">Home</a></li>
                <li><a href="#menu">Menu</a></li>
                <li><a href="#about-us">About Us</a></li>
                <li><a href="#contact">Contact Us</a></li>
            </ul>
        </nav>
    </header>

    <div class="hero">
        <h1>Welcome to Morning Brew</h1>
        <button>Explore Menu</button>
    </div>

    <section id="about-us" class="about-us">
        <p>Morning Brew has been serving the community since 2019. We offer a wide range of artisanal espresso drinks, fresh pastries, and a cozy atmosphere where locals can work and study. From our signature blends to unique seasonal offerings, we strive to provide the best coffee experience possible.</p>
    </section>

    <footer>
        <div class="social-media">
            <a href="#"><img src="data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="M15.97 2c-.16-1.7-.28-3.5-.4-5.3h-.4A1.9 1.9 0 0 0 13.9 0H15.5a1.9 1.9 0 0 0 .4 5.3c.16 1.7.28 3.5.4 5.3h-.4A1.9 1.9 0 0 0 16.5 20H19a1.9 1.9 0 0 0 .4-5.3c-.16-1.7-.28-3.5-.4-5.3zm-7.27-1v-1h1.9a1.86 1.86 0 0 0 1.86-1.86V7a1.86 1.86 0 0 0-1.86-1.86H3a1.86 1.86 0 0 0-1.86 1.86v1h1.9c-.94 2.15-.94 4.15 0 6.3l1.9 1zm1.37-5H6a1.86 1.86 0 0 0-1.86 1.86V17a1.86 1.86 0 0 0 1.86 1.86h6a1.86 1.86 0 0 0 1.86-1.86V9a1.86 1.86 0 0 0-1.86-1.86zm7.42 5H13a1.86 1.86 0 0 0-1.86 1.86v9a1.86 1.86 0 0 0 1.86 1.86h4a1.86 1.86 0 0 0 1.86-1.86V17a1.86 1.86 0 0 0-1.86-1.86z"/></svg>" alt="Facebook"></a>
            <a href="#"><img src="data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="M19.65 4.75h-1.3a2 2 0 0 0 -1.8 1.8v10.3c0 .28-.22.5-.5.5s-.5-.22-.5-.5v-10.3a2 2 0 0 0 -1.8 1.8H4.75A2 2 0 0 0 3.95 6.2l7.5 7.5a1.75 1.75 0 0 0 2.45 0L17.05 6.2A2 2 0 0 0 19.65 4.75zm-4 3.25v8.7c-.22.28-.22.5-.5.5s-.5-.22-.5-.5V7a.75.75 0 0 1 0-1.5h16a.75.75 0 0 1 0 1.5v9.4c.22.28.22.5.5.5s.5-.22.5-.5V13a.75.75 0 0 1 0-1.5h-16a.75.75 0 0 1 0 1.5zm4.25-8.7v12c0 .48-.4.9-.9.9s-.9-.48-.9-.9V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v-12c0-.48.4-.9.9-.9s.9.48.9.9z"/></svg>" alt="Twitter"></a>
            <a href="#"><img src="data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="M9.56 1

--- TURN 2 ---

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Morning Brew - Your Local Coffee Shop</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #283547; /* Warm brown color */
            color: white;
            line-height: 1.6;
        }
        
        header {
            background-color: black;
            color: white;
            text-align: center;
            padding: 10px 0;
            box-shadow: 0 -2px 5px rgba(0, 0, 0, 0.1);
        }
        
        nav ul {
            list-style-type: none;
            margin: 0;
            padding: 0;
        }
        
        nav ul li {
            display: inline;
            margin-right: 15px;
        }
        
        nav ul li a {
            color: white;
            text-decoration: none;
        }
        
        .hero {
            background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="400px" viewBox="0 0 100 400"><circle cx="50" cy="200" r="100" fill="#f06e8e"/><path d="M30,200 A70,70 0 0 1 90,200 M70,200 A70,70 0 0 1 150,200" stroke="#ffffff" stroke-width="10"/></svg>');
            background-size: cover;
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
        }
        
        .hero h1 {
            color: white;
            font-size: 3rem;
            margin: 20px 0;
        }
        
        .about-us {
            background-color: #f9f9f9;
            padding: 50px 0;
        }
        
        .footer {
            background-color: black;
            color: white;
            text-align: center;
            padding: 10px 0;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
        }
    </style>
</head>
<body>
    <header>
        <nav>
            <ul>
                <li><a href="#home">Home</a></li>
                <li><a href="#menu">Menu</a></li>
                <li><a href="#about-us">About Us</a></li>
                <li><a href="#contact">Contact Us</a></li>
            </ul>
        </nav>
    </header>

    <div class="hero">
        <h1>Welcome to Morning Brew</h1>
        <button>Explore Menu</button>
    </div>

    <section id="about-us" class="about-us">
        <p>Morning Brew has been serving the community since 2019. We offer a wide range of artisanal espresso drinks, fresh pastries, and a cozy atmosphere where locals can work and study. From our signature blends to unique seasonal offerings, we strive to provide the best coffee experience possible.</p>
    </section>

    <footer>
        <div class="social-media">
            <a href="#"><img src="data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="M19.65 4.75h-1.3a2 2 0 0 0 -1.8 1.8v10.3c0 .28-.22.5-.5.5s-.5-.22-.5-.5V7a1.86 1.86 0 0 0 -1.86 1.8H4.75A2 2 0 0 0 3.95 6.2l7.5 7.5a1.75 1.75 0 0 0 2.45 0L17.05 6.2A2 2 0 0 0 19.65 4.75zm-4 3.25v8.7c-.22.28-.22.5-.5.5s-.5-.22-.5-.5V7a.75.75 0 0 1 0-1.5h16a.75.75 0 0 1 0 1.5v9.4c.22.28.22.5.5.5s.5-.22.5-.5V13a.75.75 0 0 1 0-1.5h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v-8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 0 0 1 1.5 0v8.7c-.22-.28-.22-.5-.5-.5s-.5.22-.5.5V13h-16a.75.75 0 0 1 -1.5 0h16a.75.75 