import os
import psycopg2
from flask import Flask, request, redirect

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            message TEXT NOT NULL
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


@app.route("/")
def index():
    init_db()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, message FROM messages ORDER BY id DESC;")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    messages_html = ""
    for row in rows:
        messages_html += f"<li><strong>{row[1]}</strong>: {row[2]}</li>"

    return f"""
    <html>
        <head>
            <title>Render Deployment Activity 3</title>
        </head>
        <body>
            <h1>Render Deployment Activity 3</h1>
            <p>This Flask app is deployed on Render and connected to PostgreSQL.</p>

            <form method="POST" action="/add">
                <input type="text" name="name" placeholder="Your name" required>
                <input type="text" name="message" placeholder="Your message" required>
                <button type="submit">Add Message</button>
            </form>

            <h2>Messages from Database</h2>
            <ul>
                {messages_html}
            </ul>
        </body>
    </html>
    """


@app.route("/add", methods=["POST"])
def add_message():
    name = request.form["name"]
    message = request.form["message"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO messages (name, message) VALUES (%s, %s);",
        (name, message)
    )
    conn.commit()
    cur.close()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run()