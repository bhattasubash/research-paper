# Essence Jewelry

Welcome to the essence of elegance and timeless beauty. Explore our collection of expertly crafted pieces that speak to women with sophistication, style, and a love for quality.

## Brand Values

Our aesthetic is clean, modern, and sophisticated, inspired by Scandinavian design principles applied to jewelry. We strive to create investment pieces that not only look great but also tell a story through their designs.

---

## Homepage Design Choices

### Color Palette

- **Primary Colors:** Ivory (#FFFFFF) for the background, navy blue (#003561) for the header and footer text, and black (#000000) for accents.
- **Secondary Colors:** Soft beige (#D4E9F7) for the content area background and accent touches.

### Typography

- **Main Font:** A clean sans-serif font like 'Inter' or 'Roboto', with a slightly condensed weight to give a modern, elegant feel.
- **Headings:** Bold, clean sans-serif fonts like 'Source Sans Pro' or 'Nunito' for titles and headings.
- **Body Text:** Regular, clean sans-serif fonts like 'Open Sans' or 'Lato' for body text.

### Spacing

- **Margin and Padding:** Consistent spacing is used to create a clean, organized layout. Margins are typically 30px on all sides, while padding is used to separate elements within the page.
- **Element Alignment:** Elements are aligned left unless otherwise specified for symmetry or emphasis.

### Imagery

- **Background Image:** A minimalist background image of a serene landscape or ocean, with subtle gradients for depth and interest. This should be placed in a `.jpg` format and saved as `background.jpg`.
- **Product Images:** High-quality images of the jewelry pieces, resized to fit within designated areas on the page.
- **Hero Images:** Large-scale hero images that serve as the main focal point of the homepage. These should also be in a `.jpg` format and saved as `hero.jpg`.

### Layout

1. **Header Section**
   - Includes logo, navigation menu (links to 'About Us', 'Shop', 'Contact'), and search bar.

2. **Hero Section**
   - Displays a large-scale hero image of the jewelry collection.
   - Contains a headline with subheadings and a call-to-action button ('Discover Our Collection').

3. **Content Area**
   - Centered content area with product images, descriptions, and prices.
   - Use a grid layout to showcase multiple pieces at once, allowing users to browse products easily.
   - Include a 'Shop Now' button at the bottom of the content area for easy navigation to the shop page.

4. **Footer Section**
   - Includes contact information (address, phone number, email), social media links, and copyright notice.

---

## HTML/CSS/JS Code

Below is the complete self-contained single-file HTML/CSS/JS document incorporating these design choices:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Essence Jewelry</title>
    <style>
        body {
            font-family: 'Open Sans', sans-serif;
            margin: 0;
            padding: 0;
            background-color: #FFFFFF;
        }
        header, footer {
            background-color: #003561;
            color: #FFFFFF;
            text-align: center;
            padding: 20px 0;
        }
        nav ul {
            list-style-type: none;
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: space-around;
        }
        nav a {
            color: #FFFFFF;
            text-decoration: none;
        }
        .hero img {
            width: 100%;
            height: auto;
        }
        .product-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 40px;
        }
        .product-item {
            background-color: #D4E9F7;
            padding: 20px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }
        .hero h1, .hero h2 {
            color: #003561;
        }
        footer p {
            margin-bottom: 20px;
        }
    </style>
</head>
<body>

<header>
    <div class="logo">
        <img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAUA..." alt="Essence Jewelry Logo">
    </div>
    <nav>
        <ul>
            <li><a href="#">About Us</a></li>
            <li><a href="#">Shop</a></li>
            <li><a href="#">Contact</a></li>
        </ul>
    </nav>
    <form action="#" method="get">
        <input type="text" placeholder="Search...">
        <button type="submit">Search</button>
    </form>
</header>

<main>
    <section class="hero">
        <img src="data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD..." alt="Essence Jewelry Collection">
        <h1>Discover Our Collection</h1>
        <p>Explore our timeless, elegant pieces made from ethically sourced materials.</p>
        <button type="button">Shop Now</button>
    </section>

    <section class="content-area">
        <div class="product-container">
            <!-- Product items will be dynamically inserted here -->
        </div>
    </section>
</main>

<footer>
    <p>© 2023 Essence Jewelry. All rights reserved.</p>
    <ul>
        <li><a href="#">Facebook</a></li>
        <li><a href="#">Twitter</a></li>
        <li><a href="#">Instagram</a></li>
    </ul>
</footer>

<script>
    // Placeholder for dynamic product insertion
    const products = [
        { name: 'Elegant Ring', price: '$1,500', imageSrc: 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD...' },
        { name: 'Classic Necklace', price: '$800', imageSrc: 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD...' },
        // Add more product objects as needed
    ];

    const productContainer = document.querySelector('.product-container');
    products.forEach(product => {
        const item = `
            <div class="product-item">
                <img src="${product.imageSrc}" alt="${product.name}">
                <h2>${product.name}</h2>
                <p>Price: ${product.price}</p>
                <!-- Add more product details as needed -->
            </div>
        `;
        productContainer.innerHTML += item;
    });
</script>

</body>
</html>
```

### Explanation of Visual Design Choices

1. **Color Palette:** The use of ivory for the background, navy blue for text and accents, and soft beige for the content area creates a clean, modern aesthetic. These colors work well together to convey sophistication and quality.

2. **Typography:** A clean sans-serif font like 'Open Sans' is used throughout the site for body text. Bold headings and subheadings use 'Source Sans Pro' or 'Nunito' to stand out and create emphasis.

3. **Spacing:** Consistent margins and padding are used to give the page a structured look. Grid layout is employed in the content area to showcase multiple products at once, allowing for easy browsing.

4. **Imagery:** A minimalist background image of a serene landscape or ocean is used to set the mood. Product images are high-quality and resized to fit within designated areas on the page, while hero images serve as the main focal point of the homepage.

5. **Layout:** The homepage is divided into four sections: header, hero section, content area, and footer. Each section serves a specific purpose in communicating Essence Jewelry's brand values and appealing to its sophisticated target audience.