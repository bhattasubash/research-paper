I have created a self-contained single-file homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/pilot_b2_agy/gemini-4-hydrogen-low__C1_devkit__task1.1__r1/workspace/index.html) with all CSS in `<style>`, all JavaScript in `<script>`, and custom inline SVG illustrations (no external CDNs or image URLs).

### Design Strategy
1. **Warm, Editorial Coffee-House Aesthetic**: Built around `:root` design tokens (`--bg-canvas: #FAF7F2`, `--bg-espresso: #231B15`, `--accent-roast: #8C4A27`, `--accent-sage: #4B6352`) paired with an editorial serif display font stack and clean sans-serif body text. This avoids generic SaaS templates and gives the site a welcoming, neighborhood feel.
2. **Serving Both Regulars and First-Time Visitors**:
   - **First-time visitors** immediately see what Morning Brew is, whether it's open right now (via a live time-aware status pill), what's on the menu, and how to find the shop.
   - **Regulars** can jump straight to the tabbed menu (`Espresso & Coffee`, `Fresh Pastries`, `Tea & Seasonal`) or check weekend hours without scrolling through filler.
3. **Authentic Content**: No invented review counts, star ratings, or fake testimonials—every detail reflects your 3-year neighborhood presence, artisanal drinks, fresh pastries, and work/study-friendly space.

### Content Organization & Key Sections
1. **Sticky Header & Navigation**: Minimal top bar with the Morning Brew mark, anchor links (`Menu`, `The Space`, `Hours & Location`), and a mobile menu toggle.
2. **Hero Section**: Pairs a clear headline and live `Open Now` / opening-time indicator with quick-action buttons (`Explore the Menu`, `Find Us & Hours`) and a custom inline SVG illustration of an espresso cup and butter croissant.
3. **Interactive Daily Menu (`#menu`)**: Organized into three accessible tabs (`Espresso & Coffee`, `Fresh Pastries`, `Tea & Seasonal`) so visitors can scan prices and descriptions without an overwhelming wall of text.
4. **The Space (`#space`)**: Three focused pillars highlighting what makes Morning Brew great for work and study—reliable Wi-Fi & outlets, an unhurried atmosphere, and 3 years of local community.
5. **Hours & Location (`#visit`)**: A high-contrast dark espresso card for weekly hours alongside a custom inline SVG neighborhood corner map and parking/bike-rack notes.
