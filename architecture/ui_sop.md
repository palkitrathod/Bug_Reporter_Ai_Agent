# Web App Navigation SOP (Layer 2 & 4)

## 1. Goal
Provide a clean, modern web interface (Stylize phase) for users to seamlessly upload screenshots and descriptions. The backend acts as the Navigation Layer, deterministically routing data to the core Layer 3 tools without modifying them.

## 2. Navigation Logic Flow
1. **User Input:** User submits a form via the `index.html` frontend (containing `description` text and `screenshot` image).
2. **Backend Processing (`app.py`):**
    - Save the uploaded screenshot to `.tmp/web_upload_X.png`.
    - Execute Tool 1 (`python3 tools/analyze_screenshot.py "<description>" ".tmp/web_upload_X.png"`).
    - If Tool 1 succeeds, `.tmp/ai_analysis.json` is generated.
    - Execute Tool 2 (`python3 tools/raise_jira_bug.py`).
    - If Tool 2 succeeds, `.tmp/final_result.json` is generated.
3. **Delivery:** `app.py` reads `.tmp/final_result.json` and returns the `jira_ticket_url` and `jira_ticket_id` to the web interface.
4. **Error Handling:** If either tool exits with a non-zero status code, catch the stdout/stderr and display a clean error to the user in the UI.

## 3. Aesthetics & UI Guidelines
- **Theme:** Dark mode, glassmorphism elements, dynamic gradients.
- **Interactivity:** Micro-animations on buttons and drag/drop zones.
- **Technology:** Python Flask backend serving Vanilla CSS & HTML5.
