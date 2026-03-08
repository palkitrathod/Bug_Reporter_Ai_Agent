# Project Constitution

## Data Schemas

### Input Payload (From User UI)
```json
{
  "user_details": "string",
  "platform": "string (jira | asana | notion | azure)",
  "config": {
    "jira_url": "string (optional)",
    "jira_email": "string (optional)",
    "jira_api_key": "string (optional)",
    "jira_project": "string (optional)",
    "asana_token": "string (optional)",
    "asana_workspace": "string (optional)",
    "asana_project": "string (optional)",
    "notion_secret": "string (optional)",
    "notion_database": "string (optional)",
    "azure_url": "string (optional)",
    "azure_token": "string (optional)",
    "azure_project": "string (optional)"
  }
}
```

### PM Tool Payload Standard
Each tool expects `.tmp/ai_analysis.json` and `.tmp/pm_config.json` (containing the credentials above). Each tool returns:
```json
{
  "ticket_id": "string",
  "ticket_url": "string",
  "status": "Success or Error message"
}
```

## Behavioral Rules
- Prioritize reliability over speed.
- Never guess at business logic.
- Follow the B.L.A.S.T. protocol strictly.
- Strict adherence to 3-Layer architecture (Architecture, Navigation, Tools).
- Goal: Raise bugs in JIRA format accurately reflecting user-provided information and media.
- Tone: Professional, precise, and structured bug reporting.
- Only create bug reports based on the exact information and screenshots provided.

## Architectural Invariants
- `gemini.md` is law.
- Logic changes must update the architecture SOPs before the code.
- Tools are deterministic python scripts using `.tmp/` for intermediate files.
