import os
import time
from flask import Flask, request, redirect, url_for, render_template_string
import pymysql

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "notes_db")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "apppassword")

def get_connection():
    return pymysql.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER,
        password=DB_PASSWORD, database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5, autocommit=True
    )

def initialize_database():
    for attempt in range(30):
        try:
            connection = get_connection()
            with connection.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS notes (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        title VARCHAR(150) NOT NULL,
                        content TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
            connection.close()
            return
        except Exception:
            if attempt == 29:
                raise
            time.sleep(2)

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Two-Tier Notes</title>
<style>
body{font-family:Arial,sans-serif;background:#f4f6f8;margin:0;color:#202833}
main{max-width:760px;margin:45px auto;padding:28px;background:white;border-radius:12px;box-shadow:0 4px 18px #0001}
h1{margin-top:0}form{display:grid;gap:10px;margin-bottom:28px}
input,textarea{padding:12px;border:1px solid #ccd3dc;border-radius:7px;font:inherit}
textarea{min-height:85px;resize:vertical}
button{padding:11px 16px;background:#1769aa;color:white;border:0;border-radius:7px;cursor:pointer}
article{border-top:1px solid #e5e9ee;padding:16px 0}
article h3{margin:0 0 7px}small,.empty{color:#667085}
</style>
</head>
<body><main>
<h1>Two-Tier Notes App</h1>
<p>A Flask application connected to a MySQL database.</p>
<form method="post" action="/add">
<input name="title" placeholder="Note title" maxlength="150" required>
<textarea name="content" placeholder="Write your note..." required></textarea>
<button type="submit">Save note</button>
</form>
<h2>Saved notes</h2>
{% if notes %}
{% for note in notes %}
<article><h3>{{ note.title }}</h3><p>{{ note.content }}</p><small>{{ note.created_at }}</small></article>
{% endfor %}
{% else %}
<p class="empty">No notes yet. Add your first note above.</p>
{% endif %}
</main></body></html>
"""

@app.route("/")
def index():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, title, content, created_at FROM notes ORDER BY id DESC")
            notes = cursor.fetchall()
    return render_template_string(PAGE, notes=notes)

@app.route("/add", methods=["POST"])
def add_note():
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    if title and content:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO notes (title, content) VALUES (%s, %s)",
                    (title, content)
                )
    return redirect(url_for("index"))

@app.route("/health")
def health():
    try:
        connection = get_connection()
        connection.close()
        return {"status": "healthy", "database": "connected"}, 200
    except Exception as exc:
        return {"status": "unhealthy", "error": str(exc)}, 503

if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
