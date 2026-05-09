import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "acces.db")

def init_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            date_ajout TEXT DEFAULT (datetime('now'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            nom_detecte TEXT,
            statut TEXT,
            date_acces TEXT DEFAULT (datetime('now')),
            image_log TEXT,
            watermark_hash TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS watermarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_id INTEGER,
            hash_original TEXT,
            date_verification TEXT,
            statut_integrite TEXT,
            FOREIGN KEY (log_id) REFERENCES logs(id)
        )
    """)

    conn.commit()
    conn.close()
    print("Base de données créée avec succès !")
    print(f"Fichier : {DB_PATH}")

if __name__ == "__main__":
    init_database()