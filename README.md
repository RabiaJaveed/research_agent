# Research Desk
A single CrewAI agent that researches a topic (DuckDuckGo) and writes a report (Gemini).

## Run on your computer (Python 3.12)
1. `python -m venv venv`
2. Windows: `venv\Scripts\activate` | Mac/Linux: `source venv/bin/activate`
3. `pip install -r requirements.txt`
4. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your key.
5. `streamlit run app.py`

## Deploy
Upload to GitHub, create an app at share.streamlit.io with main file `app.py`,
choose Python 3.12 in Advanced settings, and paste your key into Secrets.
