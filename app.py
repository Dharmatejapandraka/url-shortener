from flask import Flask, request, jsonify, redirect, render_template, abort
import sqlite3
import string
import random
import os

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "urls.db")

# Characters used to build the short code
CHARS = string.ascii_letters + string.digits
CODE_LENGTH = 6


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT UNIQUE NOT NULL,
            long_url TEXT NOT NULL,
            clicks INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def generate_code(length=CODE_LENGTH):
    return "".join(random.choice(CHARS) for _ in range(length))


def get_unique_code():
    conn = get_db()
    while True:
        code = generate_code()
        existing = conn.execute(
            "SELECT 1 FROM urls WHERE short_code = ?", (code,)
        ).fetchone()
        if not existing:
            conn.close()
            return code


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json(silent=True) or {}
    long_url = (data.get("url") or "").strip()

    if not long_url:
        return jsonify({"error": "Please provide a URL"}), 400

    # Add scheme if missing so it's a valid, working link
    if not long_url.startswith(("http://", "https://")):
        long_url = "https://" + long_url

    conn = get_db()

    # If this URL was already shortened before, return the same short URL
    existing = conn.execute(
        "SELECT short_code FROM urls WHERE long_url = ?", (long_url,)
    ).fetchone()

    if existing:
        short_code = existing["short_code"]
    else:
        short_code = get_unique_code()
        conn.execute(
            "INSERT INTO urls (short_code, long_url) VALUES (?, ?)",
            (short_code, long_url),
        )
        conn.commit()

    conn.close()

    short_url = request.host_url + short_code
    return jsonify({"short_url": short_url, "long_url": long_url, "code": short_code})


@app.route("/<code>")
def redirect_to_long(code):
    conn = get_db()
    row = conn.execute(
        "SELECT long_url FROM urls WHERE short_code = ?", (code,)
    ).fetchone()

    if row is None:
        conn.close()
        abort(404)

    conn.execute(
        "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (code,)
    )
    conn.commit()
    conn.close()

    return redirect(row["long_url"])


@app.route("/api/stats/<code>")
def stats(code):
    conn = get_db()
    row = conn.execute(
        "SELECT short_code, long_url, clicks, created_at FROM urls WHERE short_code = ?",
        (code,),
    ).fetchone()
    conn.close()

    if row is None:
        return jsonify({"error": "Not found"}), 404

    return jsonify(dict(row))


@app.errorhandler(404)
def not_found(e):
    return render_template("index.html"), 404


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
