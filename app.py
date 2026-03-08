import os
import json
import traceback
import subprocess
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Basic Config
app.config['UPLOAD_FOLDER'] = '.tmp'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max

# Ensure .tmp exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/report-bug', methods=['POST'])
def report_bug():
    try:
        platform = request.form.get('platform', 'jira')
        
        # Save credentials as a JSON file deterministically 
        config_data = {
            'platform': platform,
            'jira_url': request.form.get('jira_url', ''),
            'jira_email': request.form.get('jira_email', ''),
            'jira_api_key': request.form.get('jira_api_key', ''),
            'jira_project': request.form.get('jira_project', ''),
            'asana_token': request.form.get('asana_token', ''),
            'asana_workspace': request.form.get('asana_workspace', ''),
            'asana_project': request.form.get('asana_project', ''),
            'notion_secret': request.form.get('notion_secret', ''),
            'notion_database': request.form.get('notion_database', ''),
            'azure_url': request.form.get('azure_url', ''),
            'azure_token': request.form.get('azure_token', ''),
            'azure_project': request.form.get('azure_project', '')
        }
        
        config_path = os.path.join(os.path.abspath(app.config['UPLOAD_FOLDER']), 'pm_config.json')
        with open(config_path, 'w') as f:
            json.dump(config_data, f, indent=2)

        if 'screenshot' not in request.files:
            return jsonify({'status': 'error', 'message': 'No screenshot file provided'}), 400
            
        file = request.files['screenshot']
        user_details = request.form.get('description', '').strip()
        
        if file.filename == '' or not user_details:
            return jsonify({'status': 'error', 'message': 'Screenshot and description are both required.'}), 400
            
        # Secure and save the file
        filename = secure_filename(file.filename)
        filepath = os.path.join(os.path.abspath(app.config['UPLOAD_FOLDER']), filename)
        file.save(filepath)
        
        # Step 1: Analyze Screenshot (Tool 1)
        print(f"Running analyze_screenshot.py with file: {filepath}")
        analysis_process = subprocess.run(
            ['python3', 'tools/analyze_screenshot.py', user_details, filepath],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if analysis_process.returncode != 0:
            print("AI Analysis Error:", analysis_process.stdout, analysis_process.stderr)
            return jsonify({
                'status': 'error', 
                'message': 'AI analysis failed. Please review logs on the server.',
                'details': analysis_process.stdout + "\n" + analysis_process.stderr
            }), 500
            
        # Step 2: Route to the proper PM tool
        tool_script = f"tools/raise_{platform}_bug.py"
        
        # Ensure the tool exists
        if not os.path.exists(tool_script):
           return jsonify({
                'status': 'error', 
                'message': f'Script for platform ({platform}) not found or not created yet.',
                'details': f"Missing expected script at: {tool_script}"
            }), 500 
            
        print(f"Running {tool_script}")
        pm_process = subprocess.run(
            ['python3', tool_script],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        if pm_process.returncode != 0:
            print(f"{platform.upper()} API Error:", pm_process.stdout, pm_process.stderr)
            return jsonify({
                'status': 'error', 
                'message': f'Failed to create {platform.upper()} ticket.',
                'details': pm_process.stdout + "\n" + pm_process.stderr
            }), 500
            
        # Success! Read the final result
        final_result_path = os.path.join(app.config['UPLOAD_FOLDER'], 'final_result.json')
        if os.path.exists(final_result_path):
            with open(final_result_path, 'r') as f:
                result_data = json.load(f)
            return jsonify(result_data)
        else:
            return jsonify({'status': 'error', 'message': 'Ticket created but unable to read the result file.'}), 500
            
    except Exception as e:
        print(f"Server Error: {str(e)}")
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)
