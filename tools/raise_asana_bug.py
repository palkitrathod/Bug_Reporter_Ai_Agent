import os
import sys
import json
import requests

def raise_asana_bug():
    pm_config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp", "pm_config.json")
    if not os.path.exists(pm_config_path):
        print("❌ ERROR: Missing pm_config.json.")
        sys.exit(1)
        
    with open(pm_config_path, "r") as f:
        ui_config = json.load(f)

    ASANA_TOKEN = ui_config.get("asana_token", "")
    ASANA_WORKSPACE = ui_config.get("asana_workspace", "")
    ASANA_PROJECT = ui_config.get("asana_project", "")

    if not all([ASANA_TOKEN, ASANA_WORKSPACE, ASANA_PROJECT]):
        print("❌ ERROR: Missing Asana configuration from UI.")
        sys.exit(1)

    tmp_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp", "ai_analysis.json")
    if not os.path.exists(tmp_file):
        print("❌ ERROR: Could not find ai_analysis.json.")
        sys.exit(1)
        
    with open(tmp_file, "r") as f:
        data = json.load(f)
        
    summary = data.get("summary", "New Bug Report")
    description = data.get("description", "No description provided.")

    url = "https://app.asana.com/api/1.0/tasks"
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {ASANA_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "data": {
            "name": summary,
            "notes": description,
            "workspace": ASANA_WORKSPACE,
            "projects": [ASANA_PROJECT]
        }
    }

    print("Submitting issue to Asana...")
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code not in [200, 201]:
        print(f"❌ ERROR: Failed to create Asana task. Status: {response.status_code}")
        print(response.text)
        sys.exit(1)
        
    res_data = response.json().get("data", {})
    issue_id = res_data.get("gid", "Unknown")
    issue_url = res_data.get("permalink_url", f"https://app.asana.com/0/{ASANA_PROJECT}/{issue_id}")
    
    print(f"✅ Issue created successfully! ID: {issue_id}")
    
    final_output = {
        "ticket_id": issue_id,
        "ticket_url": issue_url,
        "status": "Success"
    }
    
    out_file = os.path.join(os.path.dirname(tmp_file), "final_result.json")
    with open(out_file, "w") as f:
        json.dump(final_output, f, indent=2)

if __name__ == "__main__":
    raise_asana_bug()
