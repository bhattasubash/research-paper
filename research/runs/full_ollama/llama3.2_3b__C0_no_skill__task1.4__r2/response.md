**Design Strategy**

To cater to the diverse needs of Riverside University's website visitors, I've employed a modular design approach that utilizes clear navigation, prominent calls-to-action (CTAs), and intuitive categorization of content. This strategy ensures each group finds their relevant information while maintaining a cohesive university brand.

1. **Hero Section**: A visually appealing hero section with a high-quality image or video showcases the university's campus life, highlighting its unique character.
2. **Primary Navigation**: A horizontal navigation menu features five main categories:
	* **Explore** (Prospective Students): Academic Programs, Campus Life
	* **Student Hub** (Current Students): Schedules, Grades, Student Services
	* **Faculty & Staff** (Faculty and Staff): Teaching Resources, Administrative Tools
	* **Alumni & Parents**: News, Giving Opportunities, Safety Info, Financial Aid
3. **Secondary Navigation**: A drop-down menu under each main category provides additional sub-links to cater to specific needs.
4. **Content Organization**: Each section is designed with clear headings, concise descriptions, and relevant images or icons. This layout helps users quickly find the information they're looking for.
5. **Responsive Design**: The design adapts seamlessly across various devices, ensuring an optimal user experience regardless of screen size.

**Self-Contained HTML/CSS/JS Document**
```html
<!DOCTYPE html>
<html lang="en">
<head>
<style>
  /* Global Styles */
  body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
  }
  
  header {
    background-color: #333;
    color: #fff;
    padding: 20px;
    text-align: center;
  }
  
  .hero {
    width: 100%;
    height: 600px;
    background-image: url('campus-life.jpg');
    background-size: cover;
    display: flex;
    justify-content: center;
    align-items: center;
    color: #fff;
  }
  
  .nav {
    position: relative;
    top: 20px;
    width: 80%;
    margin: 40px auto;
  }
  
  .nav ul {
    list-style: none;
    display: flex;
    justify-content: space-between;
  }
  
  .nav li {
    margin-right: 20px;
  }
  
  .nav a {
    color: #333;
    text-decoration: none;
    transition: color 0.3s ease-in-out;
  }
  
  .nav a:hover {
    color: #555;
  }
  
  /* Secondary Navigation */
  .sub-nav {
    display: none;
    position: absolute;
    top: 100%;
    left: 50%;
    transform: translateX(-50%);
    background-color: #333;
    padding: 10px;
    border-radius: 5px;
  }
  
  .sub-nav li {
    margin-right: 20px;
  }
  
  /* Responsive Design */
  @media (max-width: 768px) {
    .hero {
      height: 300px;
    }
    .nav {
      width: 60%;
      top: 10px;
    }
    .sub-nav {
      display: block;
      left: 50%;
      transform: translateX(-50%);
      position: absolute;
      top: calc(100% + 20px);
    }
  }
  
  @media (max-width: 480px) {
    .nav {
      width: 80%;
      top: 10px;
    }
    .sub-nav {
      display: none;
    }
  }
</style>
</head>
<body>
<header>
  <div class="hero">
    <h1>Welcome to Riverside University</h1>
    <p>Campus Life</p>
  </div>
</header>
<nav class="nav">
  <ul>
    <li><a href="#">Explore</a></li>
    <li><a class="sub-nav" href="#">Academic Programs</a></li>
    <li><a href="#">Campus Life</a></li>
    <li><a href="#">Student Hub</a></li>
    <li><a href="#">Faculty & Staff</a></li>
    <li><a class="sub-nav" href="#">Teaching Resources</a></li>
  </ul>
</nav>
<script>
  // JavaScript code to handle secondary navigation and sub-links
  const navLinks = document.querySelectorAll('.sub-nav a');
  navLinks.forEach((link) => {
    link.addEventListener('click', () => {
      const subNav = link.parentNode;
      subNav.classList.toggle('open');
    });
  });
</script>
</body>
</html>
```
This design strategy and self-contained HTML/CSS/JS document provide a solid foundation for creating a cohesive university brand that caters to the diverse needs of Riverside University's website visitors.