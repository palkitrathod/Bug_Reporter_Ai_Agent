# AI Bug Reporter Agent 🚀

An autonomous, deterministic agent that seamlessly bridges the gap between visual bug discovery and project management. Built entirely on the **B.L.A.S.T. Protocol** and a robust **3-Layer Architecture**, this tool accepts a screenshot, analyzes it with Google Gemini Vision AI, and automatically generates structured bug reports directly into your preferred PM tool.

## ✨ Features

- **Multi-Platform Native Integrations**: Dynamically routes and creates tickets in **Jira**, **Asana**, **Notion**, or **Azure DevOps**.
- **Multimodal AI Analysis**: Powered by Google's `gemini-2.5-flash` to extract detailed bug context visually.
- **Deterministic 3-Layer Architecture**:
  1. **Architecture/SOPs**: Markdown-driven logic definitions.
  2. **Navigation**: Flask Python backend routing engine.
  3. **Tools**: Deterministic scripts for AI and API payload handling.
- **Sleek UI/UX**: Modern Glassmorphism web interface with drag-and-drop support.

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- [Google Gemini API Key](https://aistudio.google.com/)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/palkitrathod/Bug_Reporter_Ai_Agent.git
   cd Bug_Reporter_Ai_Agent
   ```

2. Install the required dependencies:
   ```bash
   pip install flask python-dotenv requests pillow google-genai werkzeug
   ```

3. Configure your API keys:
   Create a `.env` file in the root directory and add your Gemini API Key:
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   ```
   *(Note: PM Tool credentials like Jira/Asana are handled dynamically via the Web UI)*

### Running the Agent

1. Start the Navigation Layer (Flask Server):
   ```bash
   python3 app.py
   ```
2. Open your browser and navigate to: **http://127.0.0.1:5001**
3. Select your PM platform, enter the respective credentials, upload a screenshot, and hit **Generate Ticket**.

## 🛡 Security Note
Temporary artifacts (like downloaded images and JSON configuration payloads) are securely saved to the `.tmp/` directory which is ignored by `.gitignore`. Credentials inputted in the UI are never permanently stored in the codebase.

## 🏗 Architecture Layout
```text
├── BLAST.md               # The original System Prompt instruction manual
├── gemini.md              # Project Constitution & Data Schemas
├── app.py                 # Layer 2: Navigation Web Server
├── architecture/          # Layer 1: SOPs and Rulesets
├── tools/                 # Layer 3: Atomic Python Execution Scripts
├── templates/             # HTML UI
└── static/                # CSS Styles
```
