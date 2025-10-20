<div align="center">
<img width="1200" height="475" alt="GHBanner" src="https://github.com/user-attachments/assets/0aa67016-6eaf-458a-adb2-6e31a0763ed6" />
</div>

# Run and deploy your AI Studio app

This contains everything you need to run your app locally.

View your app in AI Studio: https://ai.studio/apps/drive/151EhksxuqenPN5eFdT5vWC0wRyIE1bs0

## Run Locally (Python - Streamlit)

Prerequisites: Python 3.10+

1. Create a virtual environment (optional but recommended):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install Python dependencies:
   ```bash
   pip install -r python_app/requirements.txt
   ```
3. Export your Gemini API key:
   ```bash
   export GEMINI_API_KEY=your_key_here
   ```
4. Run the Streamlit app:
   ```bash
   streamlit run python_app/app.py
   ```

The original React app instructions are below if you still wish to run it.

## Run Locally (Original React App)

Prerequisites: Node.js

1. Install dependencies:
   ```bash
   npm install
   ```
2. Set the `GEMINI_API_KEY` in `.env.local` to your Gemini API key
3. Run the app:
   ```bash
   npm run dev
   ```
