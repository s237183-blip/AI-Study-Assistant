import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEN_DB = os.getenv("FOXPY_DB_PATH") or os.path.join(BASE_DIR, "foxpy_dulieu.db")


def ket_noi_db():
    conn = sqlite3.connect(TEN_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _them_cot_neu_thieu(cur, ten_bang, ten_cot, kieu_cot):
    cac_cot = [r["name"] for r in cur.execute(f"PRAGMA table_info({ten_bang})").fetchall()]
    if ten_cot not in cac_cot:
        cur.execute(f"ALTER TABLE {ten_bang} ADD COLUMN {ten_cot} {kieu_cot}")


def khoi_tao_db():
    conn = ket_noi_db()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS nguoi_dung (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ho_ten TEXT NOT NULL,
            ten_dang_nhap TEXT UNIQUE NOT NULL,
            mat_khau TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS tai_lieu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nguoi_dung_id INTEGER,
            tieu_de TEXT NOT NULL,
            mon_hoc TEXT,
            ghi_chu TEXT,
            ten_file_goc TEXT,
            duong_dan TEXT,
            noi_dung_text TEXT,
            ban_tom_tat TEXT,
            ngay_tao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (nguoi_dung_id) REFERENCES nguoi_dung(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS doan_van_ban (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tai_lieu_id INTEGER,
            so_thu_tu INTEGER,
            noi_dung TEXT,
            FOREIGN KEY (tai_lieu_id) REFERENCES tai_lieu(id) ON DELETE CASCADE
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS lich_su_chat (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tai_lieu_id INTEGER,
            nguoi_dung_id INTEGER,
            vai_tro TEXT,
            noi_dung TEXT,
            thoi_gian TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (tai_lieu_id) REFERENCES tai_lieu(id) ON DELETE CASCADE,
            FOREIGN KEY (nguoi_dung_id) REFERENCES nguoi_dung(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS ket_qua_trac_nghiem (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tai_lieu_id INTEGER,
            nguoi_dung_id INTEGER,
            so_cau_dung INTEGER,
            tong_so_cau INTEGER,
            thoi_gian TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (tai_lieu_id) REFERENCES tai_lieu(id) ON DELETE CASCADE,
            FOREIGN KEY (nguoi_dung_id) REFERENCES nguoi_dung(id)
        )
    """)
    _them_cot_neu_thieu(c, "ket_qua_trac_nghiem", "chi_tiet", "TEXT")

    c.execute("""
        CREATE TABLE IF NOT EXISTS binh_luan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tai_lieu_id INTEGER,
            nguoi_dung_id INTEGER,
            ma_khach TEXT,
            cha_id INTEGER,
            noi_dung TEXT NOT NULL,
            ngay_tao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (tai_lieu_id) REFERENCES tai_lieu(id) ON DELETE CASCADE,
            FOREIGN KEY (nguoi_dung_id) REFERENCES nguoi_dung(id)
        )
    """)

    # Migration cho DB tạo từ phiên bản cũ
    _them_cot_neu_thieu(c, "tai_lieu", "ghi_chu", "TEXT")
    _them_cot_neu_thieu(c, "binh_luan", "ma_khach", "TEXT")
    _them_cot_neu_thieu(c, "binh_luan", "cha_id", "INTEGER")

    c.execute("CREATE INDEX IF NOT EXISTS idx_doan_van_ban_tl ON doan_van_ban(tai_lieu_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_lich_su_chat_tl_user ON lich_su_chat(tai_lieu_id, nguoi_dung_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_binh_luan_tl ON binh_luan(tai_lieu_id)")

    thu_muc = os.path.join(BASE_DIR, "tai_lieu_tai_len")
    for r in c.execute("SELECT id, duong_dan FROM tai_lieu").fetchall():
        ten = (r["duong_dan"] or "").replace("\\", "/").split("/")[-1]
        moi = os.path.join(thu_muc, ten)
        if ten and os.path.isfile(moi):
            c.execute("UPDATE tai_lieu SET duong_dan = ? WHERE id = ?", (moi, r["id"]))

    conn.commit()
    conn.close()
