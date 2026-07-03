# URL Shortener

A simple URL shortener built with **Python (Flask)**, **HTML**, **CSS**, and **JavaScript**.

## Features
- Paste any long URL and get a short one (e.g. `http://127.0.0.1:5000/aB3xY9`)
- Visiting the short URL redirects to the original long URL
- Same long URL always returns the same short URL (no duplicates)
- Copy-to-clipboard button
- Session history of recently shortened links
- Click tracking stored in a local SQLite database

## How it works
- Flask generates a random 6-character code (letters + numbers) for each new URL and stores the pair in a local SQLite database (`urls.db`).
- Visiting `/<code>` looks up the code in the database and redirects (HTTP 302) to the original long URL — so both URLs lead to the same place.
- The frontend (HTML/CSS/JS) talks to the Flask backend via a small JSON API (`/api/shorten`).

## Setup & Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the app:
   ```bash
   python app.py
   ```

3. Open your browser to:
   ```
   http://127.0.0.1:5000
   ```

That's it — paste a URL, click "Shorten", and try visiting the generated short link to confirm it redirects to the original page.

## Project structure
```
url-shortener/
├── app.py                # Flask backend (routes, shortening logic, DB)
├── requirements.txt      # Python dependencies
├── urls.db                # SQLite database (created automatically on first run)
├── templates/
│   └── index.html        # Main page
└── static/
    ├── style.css          # Styling
    └── script.js          # Frontend logic (calls the API, handles copy button)
```

## Notes / possible upgrades
- Right now short codes are random; you could switch to base62-encoded auto-increment IDs if you want shorter, sequential codes.
- Add a custom-alias field so users can pick their own short code.
- Add an expiry date for links.
- Deploy it (e.g. on Render/Railway/PythonAnywhere) to get a real public short domain instead of `127.0.0.1`.
