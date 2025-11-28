# history_manager.py
import sqlite3
from datetime import datetime
from pathlib import Path

DB_FILE = Path("alarm_history.db")

def _get_connection():
    """
    Helper untuk mendapatkan koneksi sqlite.
    Menggunakan fungsi ini memudahkan perubahan di satu tempat jika perlu.
    """
    return sqlite3.connect(str(DB_FILE))

def init_db():
    """Inisialisasi database dan tabel (dipanggil sekali saat startup)."""
    with _get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alarm_time TEXT,
                info TEXT,
                url TEXT,
                triggered_at TEXT
            )
        """)
        conn.commit()

def add_history(alarm_time, info, url):
    """
    Tambah record history.
    Param:
      - alarm_time: string (mis. "2025-11-09 19:00:00")
      - info: string
      - url: string (boleh kosong atau None)
    """
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO history (alarm_time, info, url, triggered_at) VALUES (?, ?, ?, ?)",
            (str(alarm_time), str(info), str(url or ""), now_str)
        )
        conn.commit()

def get_history(limit=None):
    """
    Ambil history sebagai list of tuples: (alarm_time, info, url, triggered_at)
    Default: semua record, terbaru dulu (ORDER BY id DESC).
    Optional: berikan limit (int) untuk membatasi jumlah record yang diambil.
    """
    query = "SELECT alarm_time, info, url, triggered_at FROM history ORDER BY id DESC"
    params = ()
    if limit is not None:
        # pastikan limit berupa integer untuk menghindari SQL injection
        query += " LIMIT ?"
        params = (int(limit),)

    with _get_connection() as conn:
        cur = conn.cursor()
        cur.execute(query, params)
        rows = cur.fetchall()
    return rows

def clear_history():
    """Hapus semua history."""
    with _get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM history")
        conn.commit()
