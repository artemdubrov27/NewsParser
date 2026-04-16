# database.py
import sqlite3
from datetime import datetime

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "news_stats.db")

def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            url TEXT UNIQUE,
            date TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS clicks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            news_id INTEGER,
            click_time TEXT,
            FOREIGN KEY(news_id) REFERENCES news(id)
        )
    """)

    conn.commit()
    conn.close()


def save_news(title, url, date_str=None):
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT OR IGNORE INTO news (title, url, date) VALUES (?, ?, ?)",
            (title, url, date_str)
        )
        conn.commit()
    finally:
        conn.close()


def get_news_id_by_url(url):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM news WHERE url = ?", (url,))
    row = cur.fetchone()

    conn.close()
    return row[0] if row else None


def save_click(news_id):
    conn = get_connection()
    cur = conn.cursor()
     # перевіряємо, чи вже є клік для цієї новини
    cur.execute("SELECT id FROM clicks WHERE news_id = ?", (news_id,))
    row = cur.fetchone()

    if not row:  # якщо ще не було кліку

        cur.execute(
        "INSERT INTO clicks (news_id, click_time) VALUES (?, ?)",
        (news_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
    conn.close()