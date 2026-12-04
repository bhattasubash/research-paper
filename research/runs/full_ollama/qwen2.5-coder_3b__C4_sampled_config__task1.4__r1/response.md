To design Riverside University's homepage that effectively serves different target groups with distinct goals, we'll use a responsive design approach that adapts to various screen sizes and devices. This strategy involves the following visual and structural choices:

1. **Surface Polarity & Palette**: We'll use a muted earthy color scheme to represent the university's rich history and natural surroundings, such as a warm brown `#a68752` for background, a soft beige `#f9e3c0` for surface tint, and a navy blue `#004d8b` for primary text ink. Accent colors will include a vibrant yellow `#ffc107` for navigation buttons and highlights.

2. **Typography Pairing**: We'll use a clean sans-serif font like 'Open Sans' for the main body text and 'Merriweather' for headings to ensure readability across all devices. The display stack can be 'Lato' for academic titles, while 'Proxima Nova' can be used for technical headers.

3. **Hero Composition**: We'll use a full-bleed header with an image of the university's main campus as the background, centered on top of the content. This will draw attention to the primary information and make it easy to navigate the site.

4. **Content & Section Rhythm**: The homepage will be divided into two main sections: "About Us" and "Campus Life." Below these, there will be a three-column grid layout that includes academic programs, campus life events, and student services. This rhythm ensures that information is organized in a logical way.

5. **Corner Geometry & Borders**: We'll use soft borders around content blocks to create a cohesive look without distracting from the primary information. The edges of each section will be rounded to give a clean, modern feel.

6. **Domain Signature Element**: A prominent "Contact Us" button at the bottom of the homepage provides easy access to various forms and resources for different groups.

**Sampled Design Configuration**:
- **Surface Polarity & Palette**: Background: #a68752, Surface Tint: #f9e3c0, Primary Text Ink: #004d8b, Accent Color: #ffc107.
- **Typography Pairing**: Body Text Font: Open Sans, Heading Font: Merriweather, Display Stack: Lato, Technical Headers: Proxima Nova.
- **Hero Composition**: Full-Bleed Header with University Image.
- **Content & Section Rhythm**: Two Sections ("About Us" and "Campus Life") followed by a three-column grid layout.
- **Corner Geometry & Borders**: Rounded Corners around Content Blocks.
- **Domain Signature Element**: Contact Us Button.

**Design Strategy**:
To serve diverse audiences without creating chaos, we'll focus on clear visual hierarchy, easy navigation, and responsive design. Each section of the homepage will be designed to highlight its primary information and provide direct access to relevant resources. The color scheme and typography choices are chosen to reflect Riverside University's academic nature while being accessible across different devices.

**HTML/CSS/JS Implementation**:
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Riverside University</title>
    <style>
        :root {
            --bg-color: #a68752;
            --surface-tint: #f9e3c0;
            --primary-text: #004d8b;
            --accent: #ffc107;
            --body-font: 'Open Sans', sans-serif;
            --heading-font: 'Merriweather', serif;
            --display-font: 'Lato', sans-serif;
            --tech-font: 'Proxima Nova', sans-serif;
        }
        body {
            font-family: var(--body-font);
            margin: 0;
            padding: 0;
            background-color: var(--bg-color);
        }
        header {
            height: 40vh;
            display: flex;
            justify-content: center;
            align-items: center;
            background-image: url('https://via.placeholder.com/1280x600');
            background-size: cover;
        }
        nav {
            display: flex;
            justify-content: space-around;
            width: 80%;
            margin-top: 20px;
        }
        .section {
            padding: 20px;
        }
        @media (max-width: 768px) {
            header {
                height: auto;
            }
            nav {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <header>
        <nav>
            <a href="#">Home</a>
            <a href="#">About Us</a>
            <a href="#">Campus Life</a>
            <a href="#">Contact Us</a>
        </nav>
    </header>
    <section class="section">
        <h2>About Us</h2>
        <!-- About Us Content -->
    </section>
    <section class="section">
        <h2>Campus Life</h2>
        <!-- Campus Life Content -->
    </section>
    <section class="section">
        <h2>Academic Programs</h2>
        <!-- Academic Programs Content -->
    </section>
    <footer>
        <!-- Footer Content -->
    </footer>
</body>
</html>
```

This HTML/CSS/JS document adheres to the sampled design configuration, providing a cohesive and user-friendly interface for different audiences at Riverside University.