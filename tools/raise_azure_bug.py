import os
import sys
import json
import base64
import requests

def raise_azure_bug():
    pm_config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp", "pm_config.json")
    if not os.path.exists(pm_config_path):
        print("❌ ERROR: Missing pm_config.json.")
        sys.exit(1)
        
    with open(pm_config_path, "r") as f:
        ui_config = json.load(f)

    AZURE_URL = ui_config.get("azure_url", "").rstrip('/')
    AZURE_TOKEN = ui_config.get("azure_token", "")
    AZURE_PROJECT = ui_config.get("azure_project", "")

    if not all([AZURE_URL, AZURE_TOKEN, AZURE_PROJECT]):
        print("❌ ERROR: Missing Azure DevOps configuration from UI.")
        sys.exit(1)

    tmp_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp", "ai_analysis.json")
    if not os.path.exists(tmp_file):
        print("❌ ERROR: Could not find ai_analysis.json.")
        sys.exit(1)
        
    with open(tmp_file, "r") as f:
        data = json.load(f)
        
    summary = data.get("summary", "New Bug Report")
    description = data.get("description", "No description provided.")

    # Azure DevOps works with JSON Patch format to create items
    url = f"{AZURE_URL}/{AZURE_PROJECT}/_apis/wit/workitems/$Bug?api-version=7.0"
    
    auth_str = f":{AZURE_TOKEN}"
    b64_auth = base64.b64encode(auth_str.encode()).decode()
    
    headers = {
        "Content-Type": "application/json-patch+json",
        "Authorization": f"Basic {b64_auth}"
    }

    payload = [
        {
            "op": "add",
            "path": "/fields/System.Title",
            "value": summary
        },
        {
            "op": "add",
            "path": "/fields/Microsoft.VSTS.TCM.ReproSteps",
            "value": description
        }
    ]

    print(f"Submitting Bug to Azure DevOps Project: {AZURE_PROJECT}...")
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code not in [200, 201]:
        print(f"❌ ERROR: Failed to create Azure DevOps item. Status: {response.status_code}")
        print(response.text)
        sys.exit(1)
        
    res_data = response.json()
    issue_id = str(res_data.get("id", "Unknown"))
    
    # Try fetching the web URL
    issue_url = res_data.get("_links", {}).get("html", {}).get("href", f"{AZURE_URL}/{AZURE_PROJECT}/_workitems/edit/{issue_id}")
    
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
    raise_azure_bug()
