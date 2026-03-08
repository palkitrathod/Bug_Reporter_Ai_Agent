import os
import sys
import json
import base64
from google import genai
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

# Setup Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    print("❌ ERROR: GEMINI_API_KEY is not set.")
    sys.exit(1)

client = genai.Client(api_key=GEMINI_API_KEY)

def analyze_screenshot(user_details, screenshot_path):
    if not os.path.exists(screenshot_path):
        print(f"❌ ERROR: Screenshot not found at {screenshot_path}")
        sys.exit(1)
    
    print(f"Loading screenshot from: {screenshot_path}")
    
    try:
        image = Image.open(screenshot_path)
    except Exception as e:
        print(f"❌ ERROR: Failed to open image: {str(e)}")
        sys.exit(1)

    prompt = f"""
    You are an expert QA engineer. Analyze the attached screenshot of a software application.
    The user has provided the following additional context: "{user_details}"
    
    Please provide:
    1. A concise, professional summary for a bug ticket (max 200 characters).
    2. A detailed description of the bug based on the visual evidence and user context. Include what is seen, what seems broken, and any steps to reproduce if implicitly clear. Format the description in plain text or simple markdown.
    
    Output strictly as a JSON object with two keys: "summary" and "description". Do not include markdown codeblocks around the JSON.
    """

    print("Analyzing image with Gemini Vision Model...")
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[prompt, image]
        )
        
        # Parse output
        output_text = response.text.strip()
        # Clean up any potential markdown json blocks from the output
        if output_text.startswith("```json"):
            output_text = output_text[7:]
        if output_text.startswith("```"):
            output_text = output_text[3:]
        if output_text.endswith("```"):
            output_text = output_text[:-3]
        output_text = output_text.strip()
        
        analysis_data = json.loads(output_text)
        
        # Save to .tmp/ai_analysis.json
        tmp_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tmp")
        os.makedirs(tmp_dir, exist_ok=True)
        out_path = os.path.join(tmp_dir, "ai_analysis.json")
        
        # Append original inputs for the next step just in case
        analysis_data["original_screenshot_path"] = screenshot_path
        analysis_data["original_user_details"] = user_details
        
        with open(out_path, "w") as f:
            json.dump(analysis_data, f, indent=2)
            
        print(f"✅ SUCCESS: AI Analysis saved to {out_path}")
        return True
    
    except json.JSONDecodeError as decode_err:
        print("❌ ERROR: Failed to parse Gemini output as JSON.")
        print(f"Raw Output: {response.text}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERROR: AI Analysis failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python analyze_screenshot.py \"<user_details>\" \"<screenshot_path>\"")
        sys.exit(1)
        
    user_details_input = sys.argv[1]
    screenshot_path_input = sys.argv[2]
    
    analyze_screenshot(user_details_input, screenshot_path_input)
