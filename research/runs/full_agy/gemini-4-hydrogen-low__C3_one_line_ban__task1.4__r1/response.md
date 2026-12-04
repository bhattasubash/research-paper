Using: `one-line-ban`

Created the self-contained Riverside University homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C3_one_line_ban__task1.4__r1/workspace/index.html) with all CSS, JavaScript, and SVG graphics inline.

### Design Strategy: Serving 5 Diverse Audiences Without Chaos

1. **Two-Tier Navigation (Brand vs. Utility)**
   - **Top Utility Bar:** Places audience-specific entry points (*Prospective Students*, *Current Students*, *Faculty & Staff*, *Alumni*, *Parents & Families*) and the *MyRiverside Portal* button in a quiet, predictable strip above the main header.
   - **Primary Brand Header:** Keeps the main navigation focused on shared institutional pillars (*Academics*, *Campus Life*, *News & Events*, and *Apply / Visit*) so the university presents a unified identity.

2. **Interactive Audience Router (Progressive Disclosure)**
   - Instead of cramming 20+ competing links onto the homepage at once, the **Audience Router** (`#audience-router`) lets visitors select their role via accessible tabs.
   - Selecting a role dynamically updates a single focused panel with that group's primary CTA and top 4 tasks (e.g., *Class Schedules* and *Grades* for current students; *LMS* and *Grants* for faculty; *Campus Safety* and *Financial Aid* for parents).

3. **Cohesive Visual Brand**
   - Uses a deep river-navy canvas (`#091524`) with elevated slate surfaces (`#112236`), river-teal (`#38b2ac`), and academic gold (`#e5a93c`) accents—maintaining high contrast and a calm, authoritative liberal-arts aesthetic without relying on off-white/cream/pale-gray backgrounds.
   - Shared institutional proof points (*8,000 Students*, *12:1 Ratio*, *$42M Aid*, *94% Outcomes*) and campus stories sit below the router so every visitor still experiences the broader university story.
