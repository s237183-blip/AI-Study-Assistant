import os
from pypdf import PdfReader
from docx import Document

def trich_xuat_noi_dung(duong_dan):
    duoi_file = os.path.splitext(duong_dan)[1].lower()
    van_ban = ""

    if duoi_file == ".pdf":
        reader = PdfReader(duong_dan)
        for trang_so, trang in enumerate(reader.pages, start=1):
            text_trang = trang.extract_text() or ""
            if text_trang.strip():
                van_ban += f"\n[Trang {trang_so}]\n{text_trang}"

    elif duoi_file == ".docx":
        doc = Document(duong_dan)
        van_ban = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

    elif duoi_file == ".txt":
        with open(duong_dan, "r", encoding="utf-8", errors="ignore") as f:
            van_ban = f.read()

    return van_ban.strip()

def chia_nho_van_ban(van_ban, kich_thuoc=1200):
    cac_doan = []
    van_ban_sach = " ".join(van_ban.split())
    for i in range(0, len(van_ban_sach), kich_thuoc):
        cac_doan.append(van_ban_sach[i:i + kich_thuoc])
    return cac_doan
    

