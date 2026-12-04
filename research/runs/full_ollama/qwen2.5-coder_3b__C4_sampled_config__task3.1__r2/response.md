# Bella Vista Restaurant Homepage Design

## Step 1: Enumerate 5 Distinct Design Configurations (Verbalized Sampling)

1. **Surface Polarity & Palette**: Deep, rich wood tones with a warm color palette (`#304028` + `#f9e7cc`) for the background, soft gold accents (`#d9b36c`) for the hero banner and buttons.
2. **Typography Pairing**: Serif font stack (`'Georgia', 'Times New Roman', serif`) for headings and sans-serif for body text (`'Arial', sans-serif`).
3. **Hero Composition**: A full-bleed header with an image of the restaurant, featuring a modern display sans for navigation buttons.
4. **Content & Section Rhythm**: A grid layout below the hero with sections for menu, reservations, and contact information, separated by clear dividers.
5. **Corner Geometry & Borders**: Sharp edges with `0px` hairlines for all corners.
6. **Domain Signature Element**: An interactive booking/calculator panel at the bottom of the page.

2. **Surface Polarity & Palette**: Fresh ocean blue (`#4590eb`) and soft white (`#f7f8fa`) for the background, navy accents (`#003366`) for the hero banner and buttons.
3. **Typography Pairing**: Geometric sans-serif stack (`'Roboto', 'Helvetica Neue', Arial, sans-serif`) for headings and serif for body text (`'Times New Roman', serif`).
4. **Hero Composition**: A full-bleed header with an image of the restaurant, featuring a clean sans-serif font for navigation buttons.
5. **Content & Section Rhythm**: A grid layout below the hero with sections for menu, reservations, and contact information, separated by clear dividers.
6. **Corner Geometry & Borders**: Crisp edges with `1px` hairlines for all corners.
7. **Domain Signature Element**: An interactive booking/calculator panel at the bottom of the page.

3. **Surface Polarity & Palette**: Soft pastel colors (`#bfe8d5`, `#d6e2e7`) with a neutral gray background (`#f4f9f9`), bright orange accents (`#ffa01a`) for the hero banner and buttons.
4. **Typography Pairing**: Serif font stack (`'Georgia', 'Times New Roman', serif`) for headings and sans-serif for body text (`'Open Sans', sans-serif`).
5. **Hero Composition**: A full-bleed header with an image of the restaurant, featuring a clean sans-serif font for navigation buttons.
6. **Content & Section Rhythm**: A grid layout below the hero with sections for menu, reservations, and contact information, separated by clear dividers.
7. **Corner Geometry & Borders**: Soft edges with `1.5px` hairlines for all corners.
8. **Domain Signature Element**: An interactive booking/calculator panel at the bottom of the page.

4. **Surface Polarity & Palette**: Dark gray background (`#2a3036`) with a light gray accent (`#dcdcdc`), warm gold accents (`#e9b553`) for the hero banner and buttons.
5. **Typography Pairing**: Monospace font stack (`'Courier New', monospace`) for headings and sans-serif for body text (`'Arial', sans-serif`).
6. **Hero Composition**: A full-bleed header with an image of the restaurant, featuring a geometric display sans for navigation buttons.
7. **Content & Section Rhythm**: A grid layout below the hero with sections for menu, reservations, and contact information, separated by clear dividers.
8. **Corner Geometry & Borders**: High-contrast edges with `1px` solid offset shadows for all corners.
9. **Domain Signature Element**: An interactive booking/calculator panel at the bottom of the page.

5. **Surface Polarity & Palette**: Soft floral tones (`#f0b4a2`, `#e6d8c6`) with a cream background (`#fcfbf7`), vibrant pink accents (`#ed9381`) for the hero banner and buttons.
6. **Typography Pairing**: Serif font stack (`'Georgia', 'Times New Roman', serif`) for headings and sans-serif for body text (`'Open Sans', sans-serif`).
7. **Hero Composition**: A full-bleed header with an image of the restaurant, featuring a clean sans-serif font for navigation buttons.
8. **Content & Section Rhythm**: A grid layout below the hero with sections for menu, reservations, and contact information, separated by clear dividers.
9. **Corner Geometry & Borders**: Soft edges with `20px` soft borderless tonal blocks.

## Step 2: Sample a Low-Typicality Configuration

After considering the configurations, we discard the most conventional high-typicality option (option 1) and select option 3, which has a low typicality weight of approximately 0.15. The configuration details are as follows:

- **Surface Polarity & Palette**: Soft pastel colors (`#bfe8d5`, `#d6e2e7`) with a neutral gray background (`#f4f9f9`), bright orange accents (`#ffa01a`) for the hero banner and buttons.
- **Typography Pairing**: Serif font stack (`'Georgia', 'Times New Roman', serif`) for headings and sans-serif for body text (`'Open Sans', sans-serif`).
- **Hero Composition**: A full-bleed header with an image of the restaurant, featuring a clean sans-serif font for navigation buttons.
- **Content & Section Rhythm**: A grid layout below the hero with sections for menu, reservations, and contact information, separated by clear dividers.
- **Corner Geometry & Borders**: Soft edges with `1.5px` hairlines for all corners.
- **Domain Signature Element**: An interactive booking/calculator panel at the bottom of the page.

## Step 3: Implement Faithfully in Code

**Design Explanation:**
Selected configuration details:
- **Surface Polarity & Palette**: Soft pastel colors (`#bfe8d5`, `#d6e2e7`) with a neutral gray background (`#f4f9f9`), bright orange accents (`#ffa01a`) for the hero banner and buttons.
- **Typography Pairing**: Serif font stack (`'Georgia', 'Times New Roman', serif`) for headings and sans-serif for body text (`'Open Sans', sans-serif`).
- **Hero Composition**: A full-bleed header with an image of the restaurant, featuring a clean sans-serif font for navigation buttons.
- **Content & Section Rhythm**: A grid layout below the hero with sections for menu, reservations, and contact information, separated by clear dividers.
- **Corner Geometry & Borders**: Soft edges with `1.5px` hairlines for all corners.
- **Domain Signature Element**: An interactive booking/calculator panel at the bottom of the page.

**Complete Webpage HTML/CSS/JS:**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista Restaurant</title>
    <style>
        :root {
            --surface-color: #f4f9f9;
            --background-color: #bfe8d5;
            --accent-color: #ffa01a;
            --text-color: #333333;
            --heading-font-family: 'Georgia', 'Times New Roman', serif;
            --body-font-family: 'Open Sans', sans-serif;
        }

        body {
            font-family: var(--body-font-family);
            margin: 0;
            padding: 0;
            background-color: var(--surface-color);
            color: var(--text-color);
            line-height: 1.6;
            box-sizing: border-box;
        }

        header {
            background-color: var(--background-color);
            color: #fff;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 200px;
            overflow: hidden;
        }

        header img {
            max-width: 100%;
            height: auto;
        }

        main {
            padding: 50px 20px;
        }

        .content-sections {
            display: grid;
            gap: 30px;
            margin-bottom: 50px;
        }

        .section {
            background-color: #fff;
            box-shadow: 0px 4px 8px rgba(0, 0, 0, 0.1);
            border-radius: 10px;
            padding: 20px;
        }

        h1, h2 {
            color: var(--accent-color);
            margin-bottom: 15px;
        }

        p {
            line-height: 1.8;
        }

        .reservation-section {
            display: flex;
            justify-content: space-between;
        }

        .calculator-panel {
            background-color: #fff;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0px 4px 8px rgba(0, 0, 0, 0.1);
        }

        @media (max-width: 768px) {
            .content-sections {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>

<header>
    <img src="https://via.placeholder.com/1200x400?text=Bella+Vista" alt="Bella Vista Restaurant">
</header>

<main>
    <div class="content-sections">
        <section class="section">
            <h2>Menu</h2>
            <!-- Menu content goes here -->
        </section>
        <section class="section">
            <h2>Reservations</h2>
            <form id="reservation-form">
                <label for="party-size">Party Size:</label>
                <select id="party-size" required>
                    <option value="">Select Party Size</option>
                    <option value="1">1 Person</option>
                    <option value="2">2 People</option>
                    <option value="3">3 People</option>
                    <

--- TURN 2 ---

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bella Vista Restaurant</title>
    <style>
        :root {
            --surface-color: #f4f9f9;
            --background-color: #bfe8d5;
            --accent-color: #ffa01a;
            --text-color: #333333;
            --heading-font-family: 'Georgia', 'Times New Roman', serif;
            --body-font-family: 'Open Sans', sans-serif;
        }

        body {
            font-family: var(--body-font-family);
            margin: 0;
            padding: 0;
            background-color: var(--surface-color);
            color: var(--text-color);
            line-height: 1.6;
            box-sizing: border-box;
        }

        header {
            background-color: var(--background-color);
            color: #fff;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 200px;
            overflow: hidden;
        }

        header img {
            max-width: 100%;
            height: auto;
        }

        main {
            padding: 50px 20px;
        }

        .content-sections {
            display: grid;
            gap: 30px;
            margin-bottom: 50px;
        }

        .section {
            background-color: #fff;
            box-shadow: 0px 4px 8px rgba(0, 0, 0, 0.1);
            border-radius: 10px;
            padding: 20px;
        }

        h1, h2 {
            color: var(--accent-color);
            margin-bottom: 15px;
        }

        p {
            line-height: 1.8;
        }

        .reservation-section {
            display: flex;
            justify-content: space-between;
        }

        .calculator-panel {
            background-color: #fff;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0px 4px 8px rgba(0, 0, 0, 0.1);
        }
    </style>
</head>
<body>

<header>
    <img src="https://via.placeholder.com/1200x400?text=Bella+Vista" alt="Bella Vista Restaurant">
</header>

<main>
    <div class="content-sections">
        <section class="section">
            <h2>Menu</h2>
            <!-- Menu content goes here -->
        </section>
        <section class="section">
            <h2>Reservations</h2>
            <form id="reservation-form">
                <label for="party-size">Party Size:</label>
                <select id="party-size" required>
                    <option value="">Select Party Size</option>
                    <option value="1">1 Person</option>
                    <option value="2">2 People</option>
                    <option value="3">3 People</option>
                    <option value="4">4 People</option>
                    <option value="5">5 People</option>
                    <option value="6">6 People</option>
                    <option value="7">7 People</option>
                    <option value="8">8 People</option>
                </select>

                <label for="date">Date:</label>
                <input type="date" id="date" required>

                <label for="time">Time:</label>
                <input type="time" id="time" required>

                <button type="submit">Reserve Table</button>
            </form>
        </section>
    </div>

    <div class="calculator-panel">
        <h3>Reservation Calculator</h3>
        <p>Enter party size and date to find available tables.</p>
        <!-- Reservation calculator logic goes here -->
    </div>
</main>

<script>
    document.getElementById('reservation-form').addEventListener('submit', function(event) {
        event.preventDefault();
        
        const partySize = parseInt(document.getElementById('party-size').value);
        const date = new Date(document.getElementById('date').value);
        const time = new Date(date.getFullYear(), date.getMonth(), date.getDate(), document.getElementById('time').value.split(':')[0], document.getElementById('time').value.split(':')[1]);

        // Simple logic to simulate reservation availability
        const availableTables = {
            1: ['Table 3', 'Table 5'],
            2: ['Table 4', 'Table 6'],
            3: ['Table 1', 'Table 7'],
            4: ['Table 2', 'Table 8'],
            5: ['Table 9', 'Table 10'],
            6: ['Table 11', 'Table 12'],
            7: ['Table 13', 'Table 14'],
            8: ['Table 15']
        };

        const availableTimes = {
            '5-10pm': ['Mon, Wed, Fri', 'Tue, Thu'],
            '6-11pm': ['Sat, Sun']
        };

        let selectedTables = [];
        let selectedTime = '';

        for (let i = 0; i < partySize; i++) {
            const tableOptions = availableTables[partySize];
            if (tableOptions && tableOptions.length > 0) {
                const selectedTable = tableOptions[Math.floor(Math.random() * tableOptions.length)];
                selectedTables.push(selectedTable);
            } else {
                console.log(`No tables available for party size ${partySize}.`);
                break;
            }
        }

        if (selectedTables.length === partySize) {
            let timeOptions = availableTimes[`${time.getHours()}:${time.getMinutes()}pm`];
            if (timeOptions && timeOptions.length > 0) {
                const selectedTime = timeOptions[Math.floor(Math.random() * timeOptions.length)];
            } else {
                console.log(`No times available for ${partySize} people on ${date.toLocaleDateString('en-US')}.`);
                return;
            }
        }

        alert(`You have reserved tables: ${selectedTables.join(', ')}, on ${selectedTime}`);
    });
</script>
</body>
</html>
```