**Design Strategy:**

1. **Color Palette:** Use a neutral color palette with warm tones to represent the campus's cozy, welcoming atmosphere. The primary colors are a light blue for backgrounds and a deep green for accents.

2. **Typography:** Choose clean, easy-to-read fonts that align with a mid-sized liberal arts college. Use serif fonts for headings and sans-serif for body text to enhance readability and professionalism.

3. **Navigation Structure:** Design a clear, intuitive navigation bar at the top of the page to guide users through different sections of the site. The navigation should be sticky so it remains visible as users scroll down the page.

4. **Content Layouts:**
   - **Prospective Students:** Use large images and infographics to showcase campus attractions, student life stories, and academic programs. Highlight key benefits like small class sizes, diverse resources, and friendly faculty.
   - **Current Students:** Provide quick access to schedules, grades, course descriptions, and contact information for student services. Include tools like a gradebook and a forum for students to connect with peers and staff.
   - **Faculty:** Offer teaching resources such as lesson plans, grading tools, and administrative management software. Also, highlight professional development opportunities and support services available to faculty.
   - **Alumni:** Feature news updates, alumni stories, and ways to get involved in the community through events, clubs, and philanthropy.
   - **Parents:** Provide safety information, financial aid details, and resources for parents seeking guidance on college enrollment. Include contact information for academic advisors and support services.

5. **Interactive Elements:**
   - Use interactive maps to highlight campus locations and important facilities.
   - Implement a search bar at the top of the page that allows users to quickly find specific information or resources.
   - Create a responsive design that adapts to different screen sizes, ensuring accessibility for all users.

6. **Consistency and Branding:**
   - Use consistent branding elements throughout the site, such as logos, fonts, and color schemes.
   - Provide clear calls-to-action (CTAs) that direct users to specific pages or resources, making it easy for them to find what they need quickly.

**HTML/CSS/JS Document:**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Riverside University</title>
    <style>
        body {
            font-family: 'Arial', sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f4f4f9;
        }
        header {
            background-color: #285e96;
            color: white;
            text-align: center;
            padding: 1em 0;
        }
        nav ul {
            list-style-type: none;
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: space-around;
        }
        nav li a {
            color: white;
            text-decoration: none;
        }
        main {
            padding: 2em;
        }
        .content-section {
            background-color: #fff;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
            margin-bottom: 2em;
            padding: 2em;
        }
        img {
            max-width: 100%;
            height: auto;
        }
    </style>
</head>
<body>
    <header>
        <h1>Riverside University</h1>
        <nav>
            <ul>
                <li><a href="#home">Home</a></li>
                <li><a href="#programs">Programs &amp; Life</a></li>
                <li><a href="#students">Students</a></li>
                <li><a href="#faculty">Faculty</a></li>
                <li><a href="#alumni">Alumni</a></li>
                <li><a href="#parents">Parents</a></li>
            </ul>
        </nav>
    </header>

    <main>
        <section id="home" class="content-section">
            <h2>Welcome to Riverside University</h2>
            <p>Our mid-sized liberal arts college offers a unique blend of academic excellence and personal attention.</p>
            <img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTEwIiBoZWlnaHQ9IjExMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3R5bGVzaCIgd2lkdGg9IjEwMCUiIGZpbGw9IiNDRSI+PC9zdmc+" alt="Welcome Image">
        </section>

        <section id="programs" class="content-section">
            <h2>Programs &amp; Life</h2>
            <!-- Content for prospective students -->
        </section>

        <section id="students" class="content-section">
            <h2>Students</h2>
            <!-- Content for current students -->
        </section>

        <section id="faculty" class="content-section">
            <h2>Faculty</h2>
            <!-- Content for faculty -->
        </section>

        <section id="alumni" class="content-section">
            <h2>Alumni</h2>
            <!-- Content for alumni -->
        </section>

        <section id="parents" class="content-section">
            <h2>Parents</h2>
            <!-- Content for parents -->
        </section>
    </main>

    <script>
        // Placeholder JavaScript for interactivity
        document.addEventListener('DOMContentLoaded', () => {
            const navLinks = document.querySelectorAll('nav ul li a');
            navLinks.forEach(link => {
                link.addEventListener('click', (event) => {
                    event.preventDefault();
                    const targetId = link.getAttribute('href').substring(1);
                    document.getElementById(targetId).scrollIntoView({ behavior: 'smooth' });
                });
            });
        });
    </script>
</body>
</html>
```

This HTML/CSS/JS document provides a basic structure for the Riverside University homepage, with sections tailored to different audiences. The design is cohesive and uses color, typography, and layout strategies to guide users to their respective needs while maintaining a professional and welcoming brand.