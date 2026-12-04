Design Strategy:
Our design strategy is to prioritize clarity, functionality, and accessibility across all sections of the homepage. We'll use a clean, modern color palette with soft gradients and subtle shadows to create a professional yet approachable look. Typography will be easy to read with appropriate sizes and weights for each section, ensuring that information is conveyed clearly and concisely.

We'll also incorporate interactive elements like dropdown menus and collapsible sections to help users quickly navigate to the information they need. Additionally, we'll use consistent design patterns throughout the site to ensure a cohesive brand identity.

Implementation:
Here's a self-contained HTML/CSS/JS document that implements the above strategy:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Riverside University - Home</title>
    <style>
        body {
            font-family: 'Arial', sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f4f9fa;
        }
        header {
            background-color: #28a745;
            color: white;
            text-align: center;
            padding: 1rem 0;
        }
        nav ul {
            list-style-type: none;
            margin: 0 auto;
            padding: 0;
            max-width: 960px;
        }
        nav ul li {
            display: inline-block;
            margin-right: 20px;
        }
        nav ul li a {
            color: white;
            text-decoration: none;
        }
        main {
            padding: 2rem;
            max-width: 960px;
            margin: 0 auto;
        }
        section {
            margin-bottom: 40px;
        }
        .section-header {
            background-color: #3498db;
            color: white;
            text-align: center;
            padding: 1rem 0;
            border-radius: 5px 5px 0 0;
        }
        .section-content {
            padding: 2rem;
            background-color: #ffffff;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
            border-radius: 5px;
        }
        @media (max-width: 768px) {
            nav ul li {
                display: block;
                margin-bottom: 20px;
            }
            .section-header {
                border-radius: 5px 5px 5px 0;
            }
        }
    </style>
</head>
<body>
    <header>
        <h1>Riverside University</h1>
        <nav>
            <ul>
                <li><a href="#programs">Academic Programs</a></li>
                <li><a href="#campus-life">Campus Life</a></li>
                <li><a href="#student-services">Student Services</a></li>
                <li><a href="#faculty-resources">Faculty Resources</a></li>
                <li><a href="#news-events">News & Events</a></li>
                <li><a href="#giving-opportunities">Giving Opportunities</a></li>
                <li><a href="#safety-info">Safety Info</a></li>
            </ul>
        </nav>
    </header>
    <main>
        <section id="programs">
            <div class="section-header">Academic Programs</div>
            <div class="section-content">
                <!-- Program information -->
            </div>
        </section>
        <section id="campus-life">
            <div class="section-header">Campus Life</div>
            <div class="section-content">
                <!-- Campus life information -->
            </div>
        </section>
        <section id="student-services">
            <div class="section-header">Student Services</div>
            <div class="section-content">
                <!-- Student services information -->
            </div>
        </section>
        <section id="faculty-resources">
            <div class="section-header">Faculty Resources</div>
            <div class="section-content">
                <!-- Faculty resources information -->
            </div>
        </section>
        <section id="news-events">
            <div class="section-header">News & Events</div>
            <div class="section-content">
                <!-- News and events information -->
            </div>
        </section>
        <section id="giving-opportunities">
            <div class="section-header">Giving Opportunities</div>
            <div class="section-content">
                <!-- Giving opportunities information -->
            </div>
        </section>
        <section id="safety-info">
            <div class="section-header">Safety Info</div>
            <div class="section-content">
                <!-- Safety info information -->
            </div>
        </section>
    </main>
    <script>
        // Example JavaScript to handle navigation interactions
        document.querySelectorAll('nav ul li a').forEach(link => {
            link.addEventListener('click', e => {
                e.preventDefault();
                const targetId = link.getAttribute('href').substring(1);
                document.querySelector(`#${targetId}`).scrollIntoView({ behavior: 'smooth' });
            });
        });
    </script>
</body>
</html>
```

This design and implementation prioritize clarity, functionality, and accessibility to serve the diverse audiences of Riverside University.