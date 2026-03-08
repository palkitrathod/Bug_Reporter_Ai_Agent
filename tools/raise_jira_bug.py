import os
import sys
import json
import requests
from dotenv import load_dotenv

load_dotenv()

# Try to load from UI config first, fallback to .env
pm_config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp", "pm_config.json")
ui_config = {}
if os.path.exists(pm_config_path):
    with open(pm_config_path, "r") as f:
        ui_config = json.load(f)

JIRA_URL = ui_config.get("jira_url") or os.getenv("JIRA_URL", "")
JIRA_URL = JIRA_URL.rstrip('/')
JIRA_API_KEY = ui_config.get("jira_api_key") or os.getenv("JIRA_API_KEY")
JIRA_EMAIL = (ui_config.get("jira_email") or os.getenv("JIRA_EMAIL", "")).strip()
JIRA_PROJECT_KEY = ui_config.get("jira_project") or os.getenv("JIRA_PROJECT_KEY")

if not all([JIRA_URL, JIRA_API_KEY, JIRA_PROJECT_KEY]):
    print("❌ ERROR: Missing JIRA configuration (.env variables).")
    sys.exit(1)

def raise_jira_bug():
    tmp_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp", "ai_analysis.json")
    
    if not os.path.exists(tmp_file):
        print("❌ ERROR: Could not find .tmp/ai_analysis.json. Did the analyze_screenshot.py step run?")
        sys.exit(1)
        
    with open(tmp_file, "r") as f:
        data = json.load(f)
        
    summary = data.get("summary", "New Bug Report")
    description = data.get("description", "No description provided.")
    screenshot_path = data.get("original_screenshot_path")
    
    # 1. Create the Issue
    create_url = f"{JIRA_URL}/rest/api/3/issue"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Atlassian Document Format (ADF) for description
    adf_description = {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "paragraph",
                "content": [
                    {
                        "text": description,
                        "type": "text"
                    }
                ]
            }
        ]
    }

    payload = {
        "fields": {
            "project": {"key": JIRA_PROJECT_KEY},
            "summary": summary,
            "description": adf_description,
            "issuetype": {"name": "Task"}
        }
    }

    auth = (JIRA_EMAIL, JIRA_API_KEY) if JIRA_EMAIL else None
    if not auth:
        headers["Authorization"] = f"Bearer {JIRA_API_KEY}"
        
    print(f"Submitting issue to {JIRA_PROJECT_KEY} project...")
    
    response = requests.post(create_url, json=payload, headers=headers, auth=auth)
    
    if response.status_code != 201:
        print(f"❌ ERROR: Failed to create jira issue. Status: {response.status_code}")
        print(response.text)
        sys.exit(1)
        
    res_data = response.json()
    issue_id = res_data.get("id")
    issue_key = res_data.get("key")
    issue_url = f"{JIRA_URL}/browse/{issue_key}"
    
    print(f"✅ Issue created successfully! ID: {issue_key}")
    
    # 2. Attach Screenshot
    if screenshot_path and os.path.exists(screenshot_path):
        print(f"Uploading attachment: {screenshot_path}...")
        attach_url = f"{JIRA_URL}/rest/api/3/issue/{issue_key}/attachments"
        attach_headers = {
            "Accept": "application/json",
            "X-Atlassian-Token": "no-check"
        }
        if not auth:
            attach_headers["Authorization"] = f"Bearer {JIRA_API_KEY}"
            
        with open(screenshot_path, 'rb') as f:
            files = {
                "file": (os.path.basename(screenshot_path), f, "image/png")
            }
            att_response = requests.post(attach_url, headers=attach_headers, auth=auth, files=files)
            
            if att_response.status_code == 200:
                print("✅ Attachment uploaded successfully!")
            else:
                print(f"⚠️ Warning: Failed to upload attachment. Status: {att_response.status_code}")
                print(att_response.text)
    
    # 3. Final JSON Output 
    final_output = {
        "ticket_id": issue_key,
        "ticket_url": issue_url,
        "status": "Success"
    }
    print("\n--- FINAL OUTPUT ---")
    print(json.dumps(final_output, indent=2))
    
    # Store locally for record
    out_file = os.path.join(os.path.dirname(tmp_file), "final_result.json")
    with open(out_file, "w") as f:
        json.dump(final_output, f, indent=2)

if __name__ == "__main__":
    raise_jira_bug()
