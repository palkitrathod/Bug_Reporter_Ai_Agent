# JIRA Bug Report Architect SOP

## 1. Goal
To provide a deterministic, step-by-step workflow for generating a JIRA bug ticket based on a user-provided screenshot and brief description.

## 2. Inputs
- `user_details` (String): A brief description or title provided by the user.
- `screenshot_path` (String): A valid absolute local file path to the screenshot image.

## 3. Tool Logic Sequence (Layer 3)

### Tool 1: `tools/analyze_screenshot.py`
**Purpose:** Use an LLM API (e.g., Google Gemini Vision) to analyze the provided image.
1. Read the image file from `screenshot_path`.
2. Construct a prompt that includes `user_details` focusing on extracting a robust "Summary" and detailed "Description" describing the visual bug context.
3. Save the result into a temporary JSON file (`.tmp/ai_analysis.json`). Note: this ensures deterministic storage between steps.

**Expected `.tmp/ai_analysis.json` Output:**
```json
{
  "summary": "Generated descriptive summary (Max 255 chars)",
  "description": "A long, formatted markdown or text description of the bug seen in the screenshot, combined with the user's details."
}
```

### Tool 2: `tools/raise_jira_bug.py`
**Purpose:** Construct the JIRA-compliant Issue Payload and hit the JIRA API.
1. Read `.tmp/ai_analysis.json`.
2. Map the data into JIRA's ADF (Atlassian Document Format) standard for `description`.
3. Hit `POST /rest/api/3/issue`.
4. If successful, attach the screenshot using `POST /rest/api/3/issue/{issueIdOrKey}/attachments` with headers `X-Atlassian-Token: no-check`.
5. Return the JSON payload containing `jira_ticket_id` and `jira_ticket_url`.

## 4. Edge Cases
- **Screenshot Not Found:** Script must halt immediately and throw FileNotFoundError.
- **AI Analysis Failure:** Fallback to standard JIRA payload using just the `user_details` if the LLM fails to respond.
- **JIRA Rate Limits:** Wrap JIRA API calls in a retry/backoff mechanism (max 3 retries).
- **Attachment Failure:** Still return the `jira_ticket_id` but log a warning that attaching the screenshot failed.
