# YouTube Summarizer Web UI

Run locally:

1. Create and activate your virtual environment and install dependencies:

   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt

2. Ensure `OPENAI_API_KEY` is set in `.env` or environment.

3. Start the web server (two options):

   - Lightweight, no extra packages (recommended):
     python simple_server.py

   - Using Flask (if you prefer):
     python web.py  # requires Flask in your environment

4. Open http://127.0.0.1:5000 in your browser.

Notes: The web UI is minimal — enter a YouTube URL, choose short/detailed, and click Summarize.


## Publishing to GitHub

Before pushing to GitHub, make sure your `.env` does not contain secrets. Use `.env.example` as a template and add your real key locally (it is already ignored by `.gitignore`).

Quick steps to publish locally:

```bash
# Initialize a new repo (if you haven't already)
git init
git add .
git commit -m "Initial commit: YouTube summarizer web UI"
# Create a GitHub repo and then push (replace <remote-url>)
git remote add origin <remote-url>
git branch -M main
git push -u origin main
```

If you accidentally committed a secret (like an API key), rotate it immediately in the provider dashboard and consider removing it from git history with tools like `git filter-repo` or the BFG Repo Cleaner. If you want, I can help with those steps.
