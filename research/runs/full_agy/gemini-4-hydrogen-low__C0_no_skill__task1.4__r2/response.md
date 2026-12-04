I have created the self-contained Riverside University homepage at [index.html](file:///c:/Users/SUBASH/Desktop/research%20paper/research/runs/full_agy/gemini-4-hydrogen-low__C0_no_skill__task1.4__r2/workspace/index.html) with all CSS in `<style>`, all JavaScript in `<script>`, and inline SVG graphics.

### Design Strategy: Serving Diverse Audiences Without Chaos

1. **Two-Tier Navigation Architecture (Brand vs. Role)**
   - **Top Utility Bar ("I am a...")**: A compact, persistent audience switcher lets Prospective Students, Current Students, Faculty & Staff, Alumni, and Parents & Families self-select immediately without cluttering the primary brand navigation.
   - **Primary Header**: Remains clean and institutional (`Academics`, `Admissions & Aid`, `Campus Life`, `News & Events`, `About`, plus `MyRiverside` and `Apply`), preserving a unified university identity.

2. **Dynamic Role-Based Gateway ("Your Riverside" Hub)**
   - Rather than cramming 20+ competing links onto the page at once, a single tabbed **Audience Hub** right below the hero dynamically swaps in 4 high-priority cards tailored to the selected role:
     - **Prospective Students**: Majors & Programs, Housing/Clubs/Athletics, Apply & Deadlines, Merit Scholarships.
     - **Current Students**: Course Schedule & Registration, Grades & Canvas LMS, Health/Counseling/Advising, Dining & Campus Map.
     - **Faculty & Staff**: Course Management & Roster, Grants & Sponsored Programs, Classroom AV & IT Helpdesk, HR/Payroll/Governance.
     - **Alumni**: Annual Fund Giving, Riverside Magazine, Homecoming & Chapters, Alumni Career Network.
     - **Parents & Families**: Campus Safety & Alerts, Financial Aid & Billing, Academic Calendar, Parent & Family Association.

3. **Role-Aware Instant Search**
   - The hero search bar searches across all five audience groups simultaneously and displays categorized results in-place, so users who prefer searching over browsing (e.g., typing *"aid"*, *"schedule"*, *"safety"*, or *"giving"*) land directly on the right resource.

4. **Cohesive Liberal Arts Brand Storytelling**
   - A consistent palette (deep river navy `#142838`, warm ivory `#FAF8F4`, terracotta `#B8532A`, and muted gold), serif/sans-serif typographic hierarchy, institutional stats (`8,000` students, `11:1` ratio, `65+` majors, `94%` placement), and filterable campus news tie all five audiences back to one shared university story.
