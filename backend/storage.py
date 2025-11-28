import os
import sqlite3
from datetime import datetime

BASE = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE, 'data')
RAW_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DIR = os.path.join(DATA_DIR, 'processed')
META_DB = os.path.join(BASE, 'metadata.db')

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

def init_metadata_db():
    conn = sqlite3.connect(META_DB)
    cur = conn.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        path TEXT,
        created_at TEXT,
        record_count INTEGER
    )
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS schemas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        schema_json TEXT,
        created_at TEXT
    )
    ''')
    conn.commit()
    conn.close()


def register_file(filename, path, record_count):
    conn = sqlite3.connect(META_DB)
    cur = conn.cursor()
    cur.execute('INSERT INTO files (filename, path, created_at, record_count) VALUES (?,?,?,?)',
                (filename, path, datetime.utcnow().isoformat(), record_count))
    conn.commit()
    conn.close()

# init on import
init_metadata_db()