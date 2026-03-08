import os
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_URL = os.getenv("JIRA_URL", "").rstrip('/')
JIRA_API_KEY = os.getenv("JIRA_API_KEY")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "").strip()
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY")

def list_issue_types():
    url = f"{JIRA_URL}/rest/api/3/project/{JIRA_PROJECT_KEY}"
    headers = {
        "Accept": "application/json"
    }
    
    auth = (JIRA_EMAIL, JIRA_API_KEY) if JIRA_EMAIL else None
    if not auth:
        headers["Authorization"] = f"Bearer {JIRA_API_KEY}"
        
    response = requests.get(url, headers=headers, auth=auth)
    
    if response.status_code == 200:
        data = response.json()
        issue_types = data.get("issueTypes", [])
        print("Available Issue Types:")
        for it in issue_types:
            print(f"- {it.get('name')} (ID: {it.get('id')})")
    else:
        print(f"Error fetching project info: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    list_issue_types()
