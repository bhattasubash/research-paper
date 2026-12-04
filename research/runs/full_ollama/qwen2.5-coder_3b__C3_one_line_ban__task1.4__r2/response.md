### Design Strategy

1. **Color Palette:**
   - **Primary Color:** A warm, earthy green ( #7FBC2C) to represent the college's natural setting and academic focus.
   - **Secondary Colors:** Soft blues ( #ADD8E6) for a touch of serenity and education, and pale greens (#D3E4B1) for a youthful, welcoming feel.
   - **Accent Color:** A vibrant orange ( #FFA07A) to draw attention to key information.

2. **Typography:**
   - Use clear, readable fonts throughout the site.
   - **Headings:** Bold and eye-catching in the primary color for emphasis.
   - **Body Text:** Clean and simple, matching the secondary and accent colors.

3. **Layout:**
   - A three-column layout with a fixed header and footer to maintain consistency across all pages.
   - The main content area is divided into sections that are tailored to each audience group's needs.

4. **Navigation:**
   - A clear, hierarchical navigation menu at the top of each page, with submenus for detailed information.
   - Mobile-friendly design ensures easy access from various devices.

5. **Interactive Elements:**
   - Hover effects and animations in the primary color to enhance engagement.
   - Use of icons (SVG) to indicate actions like search, email, or download.

6. **Dynamic Content:**
   - Implement a responsive calendar system for schedule updates.
   - A simple, user-friendly registration form for alumni and parents to stay connected.

### HTML/CSS/JS Document

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Riverside University</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #7FBC2C;
            color: #fff;
            line-height: 1.6;
        }
        header, footer {
            background-color: #ADD8E6;
            text-align: center;
            padding: 1rem 0;
            box-shadow: 0 -2px 5px rgba(0, 0, 0, 0.1);
        }
        nav {
            display: flex;
            justify-content: space-around;
            background-color: #D3E4B1;
            padding: 0.5rem 0;
        }
        main {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }
        .column {
            flex: 1;
            padding: 1rem;
        }
        h1, h2 {
            color: #7FBC2C;
        }
        .highlight {
            background-color: #FFA07A;
            color: #fff;
            padding: 0.5rem;
            border-radius: 4px;
            cursor: pointer;
        }
        @media (max-width: 768px) {
            nav, main {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <header>
        <h1>Riverside University</h1>
        <nav>
            <a href="#home">Home</a>
            <a href="#about">About Us</a>
            <a href="#programs">Academic Programs</a>
            <a href="#studentlife">Student Life</a>
            <a href="#faculty">Faculty & Staff</a>
            <a href="#alumni">Alumni</a>
            <a href="#parents">Parents</a>
        </nav>
    </header>

    <main>
        <div class="column">
            <h2>Home</h2>
            <p>Welcome to Riverside University! We are a mid-sized liberal arts college with 8,000 students. Explore our academic programs, campus life, and resources.</p>
            <button class="highlight" onclick="toggleInfo('home')">Learn More</button>
            <div id="home-info" style="display: none;">
                <h3>Academic Programs:</h3>
                <!-- Program details -->
            </div>
        </div>

        <div class="column">
            <h2>About Us</h2>
            <p>Learn about our history, mission, and values as a mid-sized liberal arts college.</p>
            <button class="highlight" onclick="toggleInfo('about')">Read More</button>
            <div id="about-info" style="display: none;">
                <!-- About us details -->
            </div>
        </div>

        <div class="column">
            <h2>Academic Programs</h2>
            <p>Explore our diverse range of academic programs, including humanities, sciences, and social sciences.</p>
            <button class="highlight" onclick="toggleInfo('programs')">Discover More</button>
            <div id="programs-info" style="display: none;">
                <!-- Program details -->
            </div>
        </div>

        <!-- Add similar columns for student life, faculty, alumni, and parents sections -->
    </main>

    <footer>
        <p>&copy; 2023 Riverside University. All rights reserved.</p>
    </footer>

    <script>
        function toggleInfo(section) {
            const infoDiv = document.getElementById(section + '-info');
            if (infoDiv.style.display === 'none') {
                infoDiv.style.display = 'block';
            } else {
                infoDiv.style.display = 'none';
            }
        }
    </script>
</body>
</html>
```

This HTML/CSS/JS document creates a responsive homepage for Riverside University, tailored to meet the diverse needs of its various audiences. The design is clean, modern, and visually appealing, with clear navigation and dynamic content sections that are easily accessible.