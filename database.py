import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def create_table():
    conn = sqlite3.connect(
        os.path.join(BASE_DIR, "portfolio.db")
    )

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL
        )
    """)
    

    columns = [
        column[1] for column in
        cursor.execute("PRAGMA table_info(contacts)").fetchall()
    ]

    if "created_at" not in columns:
        cursor.execute(
            "ALTER TABLE contacts ADD COLUMN created_at TEXT"
        )

    cursor.execute("""
        UPDATE contacts
        SET created_at = datetime('now')
        WHERE created_at IS NULL
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_table()