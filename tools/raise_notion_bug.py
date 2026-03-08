import os
import sys
import json
import requests

def raise_notion_bug():
    pm_config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp", "pm_config.json")
    if not os.path.exists(pm_config_path):
        print("❌ ERROR: Missing pm_config.json.")
        sys.exit(1)
        
    with open(pm_config_path, "r") as f:
        ui_config = json.load(f)

    NOTION_SECRET = ui_config.get("notion_secret", "")
    NOTION_DATABASE = ui_config.get("notion_database", "")

    if not all([NOTION_SECRET, NOTION_DATABASE]):
        print("❌ ERROR: Missing Notion configuration from UI.")
        sys.exit(1)

    tmp_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp", "ai_analysis.json")
    if not os.path.exists(tmp_file):
        print("❌ ERROR: Could not find ai_analysis.json.")
        sys.exit(1)
        
    with open(tmp_file, "r") as f:
        data = json.load(f)
        
    summary = data.get("summary", "New Bug Report")
    description = data.get("description", "No description provided.")

    url = "https://api.notion.com/v1/pages"
    
    headers = {
        "Authorization": f"Bearer {NOTION_SECRET}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    payload = {
        "parent": { "database_id": NOTION_DATABASE },
        "properties": {
            "title": {
                "title": [
                    {
                        "text": {
                            "content": summary
                        }
                    }
                ]
            }
        },
        "children": [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": description[:2000] # Notion has char limits per block
                            }
                        }
                    ]
                }
            }
        ]
    }

    print("Submitting Bug to Notion Database...")
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code not in [200, 201]:
        print(f"❌ ERROR: Failed to create Notion page. Status: {response.status_code}")
        print(response.text)
        sys.exit(1)
        
    res_data = response.json()
    issue_id = res_data.get("id", "Unknown").replace("-", "")
    # Notion URLs usually use the ID with no dashes
    issue_url = res_data.get("url", f"https://notion.so/{issue_id}")
    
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
    raise_notion_bug()
