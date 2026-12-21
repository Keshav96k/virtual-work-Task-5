"""Team Availability Tracker - Flask and SQLite backend.

Run locally:
    python -m venv .venv
    .venv\\Scripts\\python -m pip install -r requirements.txt   # Windows
    .venv\\Scripts\\python app.py                             # Windows

The database (team.db) is created automatically on the first run.
Set FAIL_PATCH=1 to simulate failed saves; see failure_testing.md.
"""

import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request

HERE = Path(__file__).resolve().parent
DB_PATH = HERE / "team.db"
FAIL_PATCH = os.environ.get("FAIL_PATCH") == "1"

app = Flask(__name__)


def get_db():
    """Open a SQLite connection that returns rows addressable by column name."""
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the members table and seed it once with the supplied sample data."""
    with closing(get_db()) as connection, connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                available INTEGER NOT NULL DEFAULT 0
                    CHECK (available IN (0, 1))
            )"""
        )

        current_count = connection.execute(
            "SELECT COUNT(*) FROM members"
        ).fetchone()[0]

        if current_count == 0:
            seed_file = HERE / "members.json"
            sample_members = json.loads(seed_file.read_text(encoding="utf-8"))
            connection.executemany(
                """INSERT INTO members (id, name, role, available)
                   VALUES (?, ?, ?, ?)""",
                [
                    (member["id"], member["name"], member["role"], int(member["available"]))
                    for member in sample_members
                ],
            )


def to_json(row):
    """Convert a SQLite row to the exact JSON shape in api_contract.md."""
    return {
        "id": row["id"],
        "name": row["name"],
        "role": row["role"],
        # SQLite stores booleans as 0/1. The API must return real JSON booleans.
        "available": bool(row["available"]),
    }


@app.get("/")
def home():
    """Serve the single-page application."""
    return app.send_static_file("index.html")


@app.get("/members")
def list_members():
    """Return all team members, sorted by name."""
    with closing(get_db()) as connection:
        rows = connection.execute(
            "SELECT id, name, role, available FROM members ORDER BY name COLLATE NOCASE"
        ).fetchall()
    return jsonify([to_json(row) for row in rows]), 200


@app.patch("/members/<int:member_id>")
def update_member(member_id):
    """Save one member's availability and return the value stored in SQLite."""
    if FAIL_PATCH:
        return jsonify({"error": "Saving failed (FAIL_PATCH=1 test mode)."}), 500

    data = request.get_json(silent=True)
    valid_body = (
        isinstance(data, dict)
        and "available" in data
        and isinstance(data["available"], bool)
    )
    if not valid_body:
        return jsonify({"error": 'Send {"available": true} or false.'}), 400

    with closing(get_db()) as connection, connection:
        cursor = connection.execute(
            "UPDATE members SET available = ? WHERE id = ?",
            (int(data["available"]), member_id),
        )
        if cursor.rowcount == 0:
            return jsonify({"error": f"No member with id {member_id}."}), 404

        updated_row = connection.execute(
            "SELECT id, name, role, available FROM members WHERE id = ?",
            (member_id,),
        ).fetchone()

    return jsonify(to_json(updated_row)), 200


# Initialize the database when the application is imported or started.
init_db()


if __name__ == "__main__":
    # Use 127.0.0.1 for local testing. For a phone-on-the-same-Wi-Fi test,
    # temporarily change host to "0.0.0.0" as described in mobile_checklist.md.
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
