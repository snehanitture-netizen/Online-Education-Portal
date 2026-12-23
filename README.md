# Fieldnotes Academy

A small Flask learning portal with account registration, login, and a searchable course catalog. The catalog includes Java, Python, Native C, and JavaScript courses in frontend, backend, and TypeScript tracks.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser. The SQLite database is created automatically at `instance/portal.db`.

Set a private `SECRET_KEY` environment variable before deploying. The built-in key is only suitable for local development. Set `PORTAL_DATABASE` to use a different SQLite file path.