import os
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_URL = os.getenv("JIRA_URL")
JIRA_API_KEY = os.getenv("JIRA_API_KEY")
JIRA_EMAIL = os.getenv("JIRA_EMAIL", "").strip()

def check_jira_health():
    print(f"Connecting to JIRA at: {JIRA_URL}")
    
    url = f"{JIRA_URL.rstrip('/')}/rest/api/3/myself"
    
    headers = {
        "Accept": "application/json"
    }
    
    auth = None
    if JIRA_EMAIL:
        auth = (JIRA_EMAIL, JIRA_API_KEY)
        print(f"Using Basic Auth with email: {JIRA_EMAIL}")
    else:
        # Try both Bearer and Basic (sometimes PAT acts as Bearer)
        headers["Authorization"] = f"Bearer {JIRA_API_KEY}"
        print("Using Bearer Auth (No email provided)")

    try:
        response = requests.get(url, headers=headers, auth=auth)
        
        if response.status_code == 200:
            user_data = response.json()
            print("\n✅ SUCCESS: Connection established!")
            print(f"Logged in as: {user_data.get('displayName')} ({user_data.get('emailAddress')})")
            return True
        else:
            print(f"\n❌ ERROR: Connection failed with status code {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: Failed to make request to JIRA")
        print(str(e))
        return False

if __name__ == "__main__":
    check_jira_health()
