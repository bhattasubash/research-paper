**Design Strategy**

To cater to the diverse needs of Riverside University's audience, I'll employ a modular, responsive design approach that utilizes clear typography, intuitive navigation, and distinct visual cues. The homepage will be divided into four main sections, each tailored to serve the unique goals of its respective audience.

1. **Header**: A simple, one-column header contains the university logo, navigation menu with dropdowns for easy access to resources, and a prominent search bar.
2. **Hero Section**: A hero section will feature a high-contrast color scheme and bold typography to draw attention to specific calls-to-action (CTAs). The background image will be an abstract representation of campus life or academic pursuits, depending on the audience.
3. **Content Sections**: Three content sections will provide dedicated spaces for each audience:
	* **Prospective Students**: Academic programs and campus life information will be presented in a clear, easy-to-read format with relevant images and testimonials.
	* **Current Students**: Schedules, grades, and student services will be displayed in a concise, user-friendly manner with prominent CTAs for easy access to resources.
	* **Faculty and Alumni**: Teaching resources, administrative tools, news, and giving opportunities will be showcased in a clean, modern design with clear typography and relevant images.
4. **Footer**: A simple footer provides essential university information, contact details, and links to social media profiles.

To maintain cohesion across the website, I'll use a consistent color palette, typography, and iconography throughout all sections. The navigation menu will feature a dropdown menu for each section, allowing users to easily navigate between audiences.

**Self-Contained HTML/CSS/JS Document**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Riverside University</title>
    <style>
        /* Global Styles */
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            background-color: #333; /* Darker for hero section */
        }

        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px;
            background-color: #444; /* Darker for navigation menu */
        }

        .hero-section {
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            color: #fff;
        }

        .content-sections {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            padding: 20px;
        }

        .section-header {
            font-size: 36px;
            margin-bottom: 10px;
        }

        /* Prospective Students */
        .section-header--prospective-students {
            background-color: #ff9900; /* Vibrant orange for call-to-action */
        }
        .prospective-students-content {
            border-left: 2px solid #333;
            padding: 20px;
        }

        /* Current Students */
        .section-header--current-students {
            background-color: #66cc00; /* Fresh green for call-to-action */
        }
        .current-students-content {
            border-right: 2px solid #333;
            padding: 20px;
        }

        /* Faculty and Alumni */
        .section-header--faculty-and-alumni {
            background-color: #0099ff; /* Vibrant blue for call-to-action */
        }
        .faculty-and-alumni-content {
            border-left: 2px solid #333;
            padding: 20px;
        }

        /* Footer */
        .footer {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px;
            background-color: #555; /* Darker for footer */
        }
    </style>
</head>
<body>
    <header class="header">
        <nav>
            <ul>
                <li><a href="#">About Us</a></li>
                <li><a href="#">Admissions</a></li>
                <li><a href="#">Academics</a></li>
                <li><a href="#">Research</a></li>
            </ul>
        </nav>
        <input type="search" placeholder="Search Riverside University">
    </header>

    <section class="hero-section">
        <h1>Welcome to Riverside University!</h1>
        <p>Discover our academic programs, campus life, and more!</p>
    </section>

    <div class="content-sections">
        <div class="section-header--prospective-students">Academic Programs</div>
        <div class="prospective-students-content">
            <!-- Academic programs content will go here -->
        </div>
        <div class="section-header--current-students">Current Students</div>
        <div class="current-students-content">
            <!-- Current students content will go here -->
        </div>
        <div class="section-header--faculty-and-alumni">Faculty and Alumni</div>
        <div class="faculty-and-alumni-content">
            <!-- Faculty and alumni content will go here -->
        </div>
    </div>

    <footer class="footer">
        <p>&copy; 2023 Riverside University. All rights reserved.</p>
        <ul>
            <li><a href="#">Contact Us</a></li>
            <li><a href="#">Social Media</a></li>
        </ul>
    </footer>

    <script>
        // Add event listener for search input
        const searchInput = document.querySelector('input[type="search"]');
        searchInput.addEventListener('keyup', () => {
            const searchQuery = searchInput.value.toLowerCase();
            const contentSections = document.querySelectorAll('.content-sections > *');
            contentSections.forEach((section) => {
                if (section.textContent.toLowerCase().includes(searchQuery)) {
                    section.classList.add('active');
                } else {
                    section.classList.remove('active');
                }
            });
        });

        // Add event listener for section headers
        const sectionHeaders = document.querySelectorAll('.section-header');
        sectionHeaders.forEach((header) => {
            header.addEventListener('click', () => {
                const contentSection = header.querySelector('.content-sections > *');
                contentSection.classList.add('active');
                Array.from(sectionHeaders).forEach((otherHeader) => {
                    otherHeader.classList.remove('active');
                });
            });
        });
    </script>
</body>
</html>
```
This design strategy and HTML/CSS/JS document provide a clear structure for each audience, while maintaining a cohesive university brand. The modular approach allows for easy customization and extension to accommodate different use cases, ensuring that Riverside University's homepage serves its diverse audiences effectively.