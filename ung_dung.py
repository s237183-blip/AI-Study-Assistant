import json
import hashlib
import html
import os
import secrets
import shutil
import subprocess
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, send_file
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

try:
    import mammoth
except ImportError:
    mammoth = None

from co_so_du_lieu import ket_noi_db, khoi_tao_db
from xu_ly_tai_lieu import trich_xuat_noi_dung, chia_nho_van_ban
from xu_ly_ai import (
    tom_tat_tai_lieu, tra_loi_chatbot, tao_cau_hoi_trac_nghiem,
    tro_chuyen_chung, tao_the_ghi_nho, dich_tieng_anh,
    dich_da_ngon_ngu, NGON_NGU_HO_TRO
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, "cai_dat.env"))

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "foxpy_secret")

THU_MUC_UPLOAD = os.path.join(BASE_DIR, "tai_lieu_tai_len")
XEM_CACHE_DIR = os.path.join(THU_MUC_UPLOAD, ".xem_cache")
os.makedirs(THU_MUC_UPLOAD, exist_ok=True)
os.makedirs(XEM_CACHE_DIR, exist_ok=True)
khoi_tao_db()


def la_duong_dan_an_toan(duong_dan, thu_muc_goc=THU_MUC_UPLOAD):
    if not duong_dan:
        return False
    real_path = os.path.realpath(duong_dan)
    real_base = os.path.realpath(thu_muc_goc)
    return os.path.commonpath([real_path, real_base]) == real_base and os.path.isfile(real_path)


def tim_libreoffice():
    for cmd in ("soffice", "libreoffice"):
        path = shutil.which(cmd)
        if path:
            return path
    for p in (
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ):
        if os.path.exists(p):
            return p
    return None


def chuyen_docx_sang_pdf_cache(duong_dan_docx):
    if not la_duong_dan_an_toan(duong_dan_docx):
        return None
    soffice = tim_libreoffice()
    if not soffice:
        return None

    real_docx = os.path.realpath(duong_dan_docx)
    st = os.stat(real_docx)
    key = hashlib.sha1(f"{real_docx}:{st.st_size}:{st.st_mtime_ns}".encode()).hexdigest()
    pdf_out = os.path.join(XEM_CACHE_DIR, f"{key}.pdf")
    if os.path.isfile(pdf_out):
        return pdf_out

    try:
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", XEM_CACHE_DIR, real_docx],
            check=True,
            timeout=35,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        generated = os.path.join(
            XEM_CACHE_DIR, os.path.splitext(os.path.basename(real_docx))[0] + ".pdf"
        )
        if os.path.isfile(generated):
            os.replace(generated, pdf_out)
            return pdf_out
    except Exception:
        return None
    return None


def kep_so_nguyen(gia_tri, mac_dinh, toi_thieu, toi_da):
    try:
        so = int(gia_tri)
    except (TypeError, ValueError):
        so = mac_dinh
    return max(toi_thieu, min(toi_da, so))


def chuan_hoa_che_do(che_do):
    if che_do == "the_ghi_nho":
        return "the_ghi_nho"
    if che_do == "dich_anh":
        return "dich_anh"
    if che_do in ("tom_tat", "hoi_dap", "trac_nghiem"):
        return che_do
    return "tom_tat"


def url_theo_che_do(che_do, tai_lieu_id=None):
    che_do = chuan_hoa_che_do(che_do)
    kw = {"tai_lieu": tai_lieu_id} if tai_lieu_id else {}
    if che_do == "the_ghi_nho":
        return url_for("trang_the_ghi_nho", **kw)
    if che_do == "dich_anh":
        return url_for("trang_dich_tieng_anh", **kw)
    return url_for("trang_hoc_tap_ai", che_do=che_do, **kw)


def luu_tai_lieu_vao_db(nguoi_dung_id, tieu_de, mon_hoc, file, ghi_chu=""):
    ten_an_toan = secure_filename(file.filename) or "tai_lieu"
    ten_luu = f"{secrets.token_hex(4)}_{ten_an_toan}"
    duong_dan = os.path.join(THU_MUC_UPLOAD, ten_luu)
    file.save(duong_dan)

    try:
        noi_dung = trich_xuat_noi_dung(duong_dan)
    except Exception:
        if os.path.exists(duong_dan):
            os.remove(duong_dan)
        return None, "File bị hỏng hoặc không đúng định dạng, vui lòng chọn file khác."
    if not noi_dung:
        if os.path.exists(duong_dan):
            os.remove(duong_dan)
        return None, "Không đọc được chữ từ file này (có thể là file PDF dạng ảnh scan)."

    conn = ket_noi_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tai_lieu (nguoi_dung_id, tieu_de, mon_hoc, ghi_chu, ten_file_goc, duong_dan, noi_dung_text) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            nguoi_dung_id,
            (tieu_de or file.filename).strip(),
            (mon_hoc or "").strip(),
            (ghi_chu or "").strip()[:500],
            file.filename,
            duong_dan,
            noi_dung,
        ),
    )
    tai_lieu_id = cur.lastrowid

    cac_doan = chia_nho_van_ban(noi_dung)
    for idx, doan in enumerate(cac_doan, start=1):
        cur.execute(
            "INSERT INTO doan_van_ban (tai_lieu_id, so_thu_tu, noi_dung) VALUES (?, ?, ?)",
            (tai_lieu_id, idx, doan),
        )
    conn.commit()
    conn.close()
    return tai_lieu_id, None


@app.context_processor
def chen_thong_tin_nguoi_dung():
    if "user_id" not in session:
        return {"so_tai_lieu_da_dang": 0}
    conn = ket_noi_db()
    so_tl = conn.execute(
        "SELECT COUNT(*) FROM tai_lieu WHERE nguoi_dung_id = ?",
        (session["user_id"],),
    ).fetchone()[0]
    conn.close()
    return {"so_tai_lieu_da_dang": so_tl}


def can_dang_nhap(f):
    @wraps(f)
    def boc(*args, **kwargs):
        if "user_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify(loi="Bạn cần đăng nhập để dùng chức năng này."), 401
            session["quay_lai"] = request.full_path.rstrip("?")
            flash("Bạn cần đăng nhập để dùng chức năng này!", "warning")
            return redirect(url_for("tai_khoan"))
        return f(*args, **kwargs)
    return boc


@app.route("/tien-do")
@can_dang_nhap
def trang_tien_do():
    conn = ket_noi_db()
    cac_lan = conn.execute(
        "SELECT kq.so_cau_dung, kq.tong_so_cau, datetime(kq.thoi_gian, '+7 hours') AS luc, "
        "t.id AS tai_lieu_id, t.tieu_de "
        "FROM ket_qua_trac_nghiem kq JOIN tai_lieu t ON t.id = kq.tai_lieu_id "
        "WHERE kq.nguoi_dung_id = ? AND kq.tong_so_cau > 0 ORDER BY kq.id",
        (session["user_id"],),
    ).fetchall()
    conn.close()

    cac_lan = [{**dict(r), "phan_tram": round(100 * r["so_cau_dung"] / r["tong_so_cau"])} for r in cac_lan]
    so_cau_dung = sum(r["so_cau_dung"] for r in cac_lan)
    tong_so_cau = sum(r["tong_so_cau"] for r in cac_lan)
    tong_quan = {
        "so_lan": len(cac_lan),
        "so_cau_dung": so_cau_dung,
        "tong_so_cau": tong_so_cau,
        "trung_binh": round(100 * so_cau_dung / tong_so_cau) if tong_so_cau else 0,
        "cao_nhat": max((r["phan_tram"] for r in cac_lan), default=0),
    }

    nhom = {}
    for r in cac_lan:
        t = nhom.setdefault(r["tai_lieu_id"], {"id": r["tai_lieu_id"], "tieu_de": r["tieu_de"],
                                               "so_lan": 0, "dung": 0, "tong": 0})
        t["so_lan"] += 1
        t["dung"] += r["so_cau_dung"]
        t["tong"] += r["tong_so_cau"]
        t["luc"] = r["luc"]
    theo_tai_lieu = sorted(nhom.values(), key=lambda t: t["luc"], reverse=True)
    for t in theo_tai_lieu:
        t["phan_tram"] = round(100 * t["dung"] / t["tong"])

    return render_template("tien_do.html", tong_quan=tong_quan, gan_day=cac_lan[-20:], theo_tai_lieu=theo_tai_lieu)


@app.route("/")
def trang_gioi_thieu():
    conn = ket_noi_db()
    tong_tai_lieu = conn.execute("SELECT COUNT(*) FROM tai_lieu").fetchone()[0]
    tong_thanh_vien = conn.execute("SELECT COUNT(*) FROM nguoi_dung").fetchone()[0]
    conn.close()
    return render_template("trang_gioi_thieu.html", tong_tai_lieu=tong_tai_lieu, tong_thanh_vien=tong_thanh_vien)


@app.route("/tai-khoan", methods=["GET", "POST"])
def tai_khoan():
    quay_lai_arg = (request.args.get("quay_lai") or "").strip()
    if quay_lai_arg.startswith("/") and not quay_lai_arg.startswith("//") and not quay_lai_arg.startswith("/tai-khoan"):
        session["quay_lai"] = quay_lai_arg

    che_do = request.args.get("che_do", "dang_nhap")
    if request.method == "POST":
        hanh_dong = request.form.get("hanh_dong", "dang_nhap")
        che_do = hanh_dong
        ten_dang_nhap = request.form.get("ten_dang_nhap", "").strip()
        mat_khau = request.form.get("mat_khau", "").strip()
        conn = ket_noi_db()

        if hanh_dong == "dang_ky":
            ho_ten = request.form.get("ho_ten", "").strip()
            if len(mat_khau) < 6:
                flash("Mật khẩu phải có tối thiểu 6 ký tự!", "danger")
            else:
                try:
                    conn.execute(
                        "INSERT INTO nguoi_dung (ho_ten, ten_dang_nhap, mat_khau) VALUES (?, ?, ?)",
                        (ho_ten, ten_dang_nhap, generate_password_hash(mat_khau)),
                    )
                    conn.commit()
                    flash("Đăng ký thành công! Mời bạn đăng nhập.", "success")
                    che_do = "dang_nhap"
                except Exception:
                    flash("Tên đăng nhập đã tồn tại, hãy chọn tên khác!", "danger")
        else:
            user = conn.execute(
                "SELECT * FROM nguoi_dung WHERE ten_dang_nhap = ?",
                (ten_dang_nhap,),
            ).fetchone()
            if user and check_password_hash(user["mat_khau"], mat_khau):
                session["user_id"] = user["id"]
                session["ho_ten"] = user["ho_ten"]
                conn.close()
                quay_lai = session.pop("quay_lai", None)
                if not quay_lai or not quay_lai.startswith("/") or quay_lai.startswith("//") or quay_lai.startswith("/tai-khoan"):
                    quay_lai = url_for("kho_tai_lieu")
                return redirect(quay_lai)
            flash("Sai tên đăng nhập hoặc mật khẩu!", "danger")
        conn.close()
    return render_template("dang_nhap_dang_ky.html", che_do=che_do)


@app.route("/dang-xuat")
def dang_xuat():
    session.clear()
    return redirect(url_for("trang_gioi_thieu"))


@app.route("/doi-mat-khau", methods=["POST"])
@can_dang_nhap
def doi_mat_khau():
    du_lieu = request.get_json(silent=True) or request.form
    mk_hien_tai = (du_lieu.get("mat_khau_hien_tai") or du_lieu.get("mat_khau_cu") or "").strip()
    mk_moi = (du_lieu.get("mat_khau_moi") or "").strip()
    mk_xac_nhan = (du_lieu.get("xac_nhan_mat_khau") or "").strip()

    if not mk_hien_tai or not mk_moi or not mk_xac_nhan:
        return jsonify(loi="Vui lòng nhập đầy đủ mật khẩu hiện tại, mật khẩu mới và xác nhận."), 400
    if len(mk_moi) < 6:
        return jsonify(loi="Mật khẩu mới phải có tối thiểu 6 ký tự!"), 400
    if mk_moi != mk_xac_nhan:
        return jsonify(loi="Xác nhận mật khẩu mới không khớp!"), 400
    if mk_moi == mk_hien_tai:
        return jsonify(loi="Mật khẩu mới phải khác mật khẩu hiện tại!"), 400

    user_id = session["user_id"]
    conn = ket_noi_db()
    user = conn.execute("SELECT id, mat_khau FROM nguoi_dung WHERE id = ?", (user_id,)).fetchone()
    if not user:
        conn.close()
        return jsonify(loi="Không tìm thấy tài khoản."), 404

    mk_luu = user["mat_khau"] or ""
    hop_le = (
        check_password_hash(mk_luu, mk_hien_tai)
        if mk_luu.startswith(("scrypt:", "pbkdf2:"))
        else (mk_luu == mk_hien_tai)
    )
    if not hop_le:
        conn.close()
        return jsonify(loi="Mật khẩu hiện tại không đúng!"), 400

    conn.execute(
        "UPDATE nguoi_dung SET mat_khau = ? WHERE id = ?",
        (generate_password_hash(mk_moi), user_id),
    )
    conn.commit()
    conn.close()
    return jsonify(ok=True, thong_bao="Đổi mật khẩu thành công!")


@app.route("/kho-tai-lieu", methods=["GET", "POST"])
def kho_tai_lieu():
    if request.method == "POST":
        if "user_id" not in session:
            session["quay_lai"] = url_for("kho_tai_lieu")
            flash("Bạn cần đăng nhập để tải tài liệu lên cộng đồng!", "warning")
            return redirect(url_for("tai_khoan"))

        tieu_de = request.form.get("tieu_de")
        mon_hoc = request.form.get("mon_hoc")
        ghi_chu = request.form.get("ghi_chu")
        file = request.files.get("tep_tai_lieu")

        if file and file.filename:
            tai_lieu_id, loi = luu_tai_lieu_vao_db(session["user_id"], tieu_de, mon_hoc, file, ghi_chu)
            if loi:
                flash(loi, "danger")
                return redirect(url_for("kho_tai_lieu"))
            flash("Đăng tài liệu lên FoxPy thành công!", "success")
            return redirect(url_for("kho_tai_lieu") + f"#bai-{tai_lieu_id}")
        flash("Hãy chọn tệp tài liệu trước khi đăng.", "warning")
        return redirect(url_for("kho_tai_lieu"))

    conn = ket_noi_db()
    tu_khoa = request.args.get("tim_kiem", "").strip()
    loc = request.args.get("loc", "")
    if loc not in ("moi", "cu"):
        loc = ""
    cot = "t.*, u.ho_ten, datetime(t.ngay_tao, '+7 hours') AS ngay_dang"
    dieu_kien, tham_so = [], []
    if tu_khoa:
        dieu_kien.append("(t.tieu_de LIKE ? OR t.mon_hoc LIKE ? OR t.ghi_chu LIKE ?)")
        tham_so += [f"%{tu_khoa}%", f"%{tu_khoa}%", f"%{tu_khoa}%"]
    if loc == "moi":
        dieu_kien.append("t.ngay_tao >= datetime('now', '-7 days')")
    elif loc == "cu":
        dieu_kien.append("t.ngay_tao < datetime('now', '-7 days')")
    where = ("WHERE " + " AND ".join(dieu_kien)) if dieu_kien else ""
    ds_tai_lieu = conn.execute(
        f"SELECT {cot} FROM tai_lieu t LEFT JOIN nguoi_dung u ON t.nguoi_dung_id = u.id {where} ORDER BY t.id DESC",
        tham_so,
    ).fetchall()

    binh_luan = {t["id"]: [] for t in ds_tai_lieu}
    tong_bl = {t["id"]: 0 for t in ds_tai_lieu}
    if binh_luan:
        dau_hoi = ",".join("?" * len(binh_luan))
        so_an_danh, goc = {}, {}
        for b in conn.execute(
            f"SELECT b.*, u.ho_ten, datetime(b.ngay_tao, '+7 hours') AS ngay_dang FROM binh_luan b "
            f"LEFT JOIN nguoi_dung u ON b.nguoi_dung_id = u.id WHERE b.tai_lieu_id IN ({dau_hoi}) ORDER BY b.id ASC",
            list(binh_luan),
        ).fetchall():
            d = dict(b)
            if d["nguoi_dung_id"]:
                d["ten_hien_thi"], d["khach"] = d["ho_ten"] or "Thành viên FoxPy", False
            else:
                cua_bai = so_an_danh.setdefault(d["tai_lieu_id"], {})
                so = cua_bai.setdefault(d["ma_khach"], len(cua_bai) + 1)
                d["ten_hien_thi"], d["khach"] = f"Ẩn danh {so}", True
            d["tra_loi"] = []
            tong_bl[d["tai_lieu_id"]] += 1
            cha = goc.get(d["cha_id"]) if d["cha_id"] else None
            if cha is not None:
                cha["tra_loi"].append(d)
            else:
                binh_luan[d["tai_lieu_id"]].append(d)
                goc[d["id"]] = d
    conn.close()
    return render_template(
        "kho_tai_lieu.html",
        ds_tai_lieu=ds_tai_lieu,
        tu_khoa=tu_khoa,
        loc=loc,
        binh_luan=binh_luan,
        tong_bl=tong_bl,
        mo=request.args.get("mo", type=int),
    )


@app.route("/hoc-tap-ai/tai-len", methods=["POST"])
@can_dang_nhap
def tai_len_trong_hoc_tap_ai():
    tieu_de = request.form.get("tieu_de")
    mon_hoc = request.form.get("mon_hoc")
    ghi_chu = request.form.get("ghi_chu")
    che_do = chuan_hoa_che_do(request.form.get("che_do", "tom_tat"))

    file = request.files.get("tep_tai_lieu")
    if not file or not file.filename:
        flash("Hãy chọn tệp tài liệu trước khi tải lên.", "warning")
        return redirect(url_theo_che_do(che_do))

    tai_lieu_id, loi = luu_tai_lieu_vao_db(session["user_id"], tieu_de, mon_hoc, file, ghi_chu)
    if loi:
        flash(loi, "danger")
        return redirect(url_theo_che_do(che_do))

    flash("Đã tải tài liệu lên và mở sẵn để học!", "success")
    return redirect(url_theo_che_do(che_do, tai_lieu_id))


@app.route("/xoa-tai-lieu/<int:tai_lieu_id>", methods=["POST"])
@can_dang_nhap
def xoa_tai_lieu(tai_lieu_id):
    conn = ket_noi_db()
    tl = conn.execute("SELECT * FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone()
    if not tl:
        conn.close()
        flash("Không tìm thấy tài liệu.", "warning")
        return redirect(url_for("kho_tai_lieu"))
    if tl["nguoi_dung_id"] != session["user_id"]:
        conn.close()
        flash("Bạn chỉ có thể xóa tài liệu do chính mình đăng.", "danger")
        return redirect(url_for("kho_tai_lieu"))

    duong_dan = tl["duong_dan"]
    conn.execute("DELETE FROM binh_luan WHERE tai_lieu_id = ?", (tai_lieu_id,))
    conn.execute("DELETE FROM doan_van_ban WHERE tai_lieu_id = ?", (tai_lieu_id,))
    conn.execute("DELETE FROM lich_su_chat WHERE tai_lieu_id = ?", (tai_lieu_id,))
    conn.execute("DELETE FROM tai_lieu WHERE id = ?", (tai_lieu_id,))
    conn.commit()
    conn.close()

    if la_duong_dan_an_toan(duong_dan):
        try:
            os.remove(duong_dan)
        except OSError:
            pass
    flash("Đã xóa tài liệu.", "success")
    return redirect(url_for("kho_tai_lieu"))


@app.route("/binh-luan/<int:tai_lieu_id>", methods=["POST"])
def them_binh_luan(tai_lieu_id):
    noi_dung = request.form.get("noi_dung", "").strip()[:500]
    if noi_dung:
        conn = ket_noi_db()
        if conn.execute("SELECT 1 FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone():
            cha_id = None
            cha_gui = request.form.get("cha_id", type=int)
            if cha_gui:
                cha = conn.execute(
                    "SELECT id, cha_id FROM binh_luan WHERE id = ? AND tai_lieu_id = ?",
                    (cha_gui, tai_lieu_id),
                ).fetchone()
                if cha:
                    cha_id = cha["cha_id"] or cha["id"]
            if "user_id" in session:
                nguoi_dung_id, ma_khach = session["user_id"], None
            else:
                session.setdefault("ma_khach", secrets.token_hex(8))
                nguoi_dung_id, ma_khach = None, session["ma_khach"]
            conn.execute(
                "INSERT INTO binh_luan (tai_lieu_id, nguoi_dung_id, ma_khach, cha_id, noi_dung) VALUES (?, ?, ?, ?, ?)",
                (tai_lieu_id, nguoi_dung_id, ma_khach, cha_id, noi_dung),
            )
            conn.commit()
        conn.close()
    return redirect(url_for("kho_tai_lieu", mo=tai_lieu_id) + f"#bai-{tai_lieu_id}")


@app.route("/tai-ve/<int:tai_lieu_id>")
def tai_ve_tai_lieu(tai_lieu_id):
    conn = ket_noi_db()
    tl = conn.execute("SELECT ten_file_goc, duong_dan FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone()
    conn.close()
    if not tl or not la_duong_dan_an_toan(tl["duong_dan"]):
        flash("Không tìm thấy tệp gốc của tài liệu này.", "danger")
        return redirect(url_for("kho_tai_lieu"))
    return send_file(
        os.path.realpath(tl["duong_dan"]),
        as_attachment=True,
        download_name=tl["ten_file_goc"] or os.path.basename(tl["duong_dan"]),
    )


@app.route("/xem/<int:tai_lieu_id>")
def xem_tai_lieu(tai_lieu_id):
    conn = ket_noi_db()
    tl = conn.execute(
        "SELECT t.*, u.ho_ten, datetime(t.ngay_tao, '+7 hours') AS ngay_dang FROM tai_lieu t "
        "LEFT JOIN nguoi_dung u ON t.nguoi_dung_id = u.id WHERE t.id = ?",
        (tai_lieu_id,),
    ).fetchone()
    conn.close()
    if not tl:
        flash("Không tìm thấy tài liệu này.", "danger")
        return redirect(url_for("kho_tai_lieu"))

    tl_id = tl["id"]
    duoi = os.path.splitext(tl["ten_file_goc"] or "")[1].lower()
    co_tep = la_duong_dan_an_toan(tl["duong_dan"])
    la_pdf = duoi == ".pdf" and co_tep

    xem_pdf_url = url_for("mo_tep_goc", tai_lieu_id=tl_id) if la_pdf else None
    che_do_xem = "pdf" if la_pdf else "fallback"
    noi_dung_html = ""

    if duoi == ".docx" and co_tep:
        pdf_cache = chuyen_docx_sang_pdf_cache(tl["duong_dan"])
        if pdf_cache:
            xem_pdf_url = url_for("xem_pdf_chuyen_doi", tai_lieu_id=tl_id)
            che_do_xem = "pdf"
        elif mammoth is not None:
            try:
                with open(os.path.realpath(tl["duong_dan"]), "rb") as f:
                    noi_dung_html = mammoth.convert_to_html(f).value
                che_do_xem = "html"
            except Exception:
                noi_dung_html = ""

    if che_do_xem == "fallback":
        text_goc = (tl["noi_dung_text"] or "").strip()
        if text_goc:
            noi_dung_html = "<pre class='fp-raw-text'>" + html.escape(text_goc) + "</pre>"

    return render_template(
        "xem_tai_lieu.html",
        tl=tl,
        co_tep=co_tep,
        duoi=duoi,
        che_do_xem=che_do_xem,
        xem_pdf_url=xem_pdf_url,
        noi_dung_html=noi_dung_html,
    )


@app.route("/xem-pdf/<int:tai_lieu_id>")
def xem_pdf_chuyen_doi(tai_lieu_id):
    conn = ket_noi_db()
    tl = conn.execute("SELECT ten_file_goc, duong_dan FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone()
    conn.close()
    if not tl or not la_duong_dan_an_toan(tl["duong_dan"]):
        return "Không tìm thấy tệp.", 404
    pdf_cache = chuyen_docx_sang_pdf_cache(tl["duong_dan"])
    if not pdf_cache or not la_duong_dan_an_toan(pdf_cache, XEM_CACHE_DIR):
        return "Chưa thể chuyển đổi bản xem trước PDF.", 404
    return send_file(os.path.realpath(pdf_cache), mimetype="application/pdf", as_attachment=False)


@app.route("/tep/<int:tai_lieu_id>")
def mo_tep_goc(tai_lieu_id):
    conn = ket_noi_db()
    tl = conn.execute("SELECT duong_dan FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone()
    conn.close()
    if not tl or not la_duong_dan_an_toan(tl["duong_dan"]):
        return "Không tìm thấy tệp.", 404
    return send_file(os.path.realpath(tl["duong_dan"]), as_attachment=False)


def trang_chuc_nang(che_do, tieu_de):
    user_id = session["user_id"]
    conn = ket_noi_db()
    ds = conn.execute(
        "SELECT id, tieu_de, mon_hoc FROM tai_lieu WHERE nguoi_dung_id = ? ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    tl, lich_su_chat, lich_su_diem = None, [], []
    tl_id = request.args.get("tai_lieu", type=int)
    if tl_id:
        tl = conn.execute(
            "SELECT * FROM tai_lieu WHERE id = ? AND nguoi_dung_id = ?",
            (tl_id, user_id),
        ).fetchone()
        if tl:
            lich_su_chat = conn.execute(
                "SELECT * FROM lich_su_chat WHERE tai_lieu_id = ? AND nguoi_dung_id = ? ORDER BY id ASC",
                (tl_id, user_id),
            ).fetchall()
            lich_su_diem = conn.execute(
                "SELECT so_cau_dung, tong_so_cau, chi_tiet, datetime(thoi_gian, '+7 hours') AS luc "
                "FROM ket_qua_trac_nghiem WHERE tai_lieu_id = ? AND nguoi_dung_id = ? "
                "ORDER BY id DESC LIMIT 5",
                (tl_id, user_id),
            ).fetchall()
            lich_su_diem = [
                {**dict(r), "chi_tiet": json.loads(r["chi_tiet"] or "[]")} for r in lich_su_diem
            ]
    conn.close()

    if che_do == "the_ghi_nho":
        template_name = "the_ghi_nho.html"
    elif che_do == "dich_anh":
        template_name = "dich_tieng_anh.html"
    else:
        template_name = "chuc_nang.html"

    return render_template(
        template_name,
        che_do=che_do,
        tieu_de=tieu_de,
        ds=ds,
        tl=tl,
        lich_su_chat=lich_su_chat,
        lich_su_diem=lich_su_diem,
        ngon_ngu_ho_tro=NGON_NGU_HO_TRO,
    )


@app.route("/hoc-tap-ai")
@can_dang_nhap
def trang_hoc_tap_ai():
    che_do = request.args.get("che_do", "tom_tat")
    tl_id = request.args.get("tai_lieu", type=int)
    if che_do == "the_ghi_nho":
        return redirect(url_for("trang_the_ghi_nho", tai_lieu=tl_id) if tl_id else url_for("trang_the_ghi_nho"))
    if che_do == "dich_anh":
        return redirect(url_for("trang_dich_tieng_anh", tai_lieu=tl_id) if tl_id else url_for("trang_dich_tieng_anh"))
    che_do = chuan_hoa_che_do(che_do)
    return trang_chuc_nang(che_do, "Không gian học tập FoxPy AI")


@app.route("/the-ghi-nho")
@can_dang_nhap
def trang_the_ghi_nho():
    return trang_chuc_nang("the_ghi_nho", "Thẻ ghi nhớ (Flashcards)")


@app.route("/dich-tieng-anh")
@can_dang_nhap
def trang_dich_tieng_anh():
    return trang_chuc_nang("dich_anh", "Dịch thuật")


@app.route("/tom-tat")
@can_dang_nhap
def trang_tom_tat():
    return trang_chuc_nang("tom_tat", "Không gian học tập FoxPy AI")


@app.route("/hoi-dap")
@can_dang_nhap
def trang_hoi_dap():
    return trang_chuc_nang("hoi_dap", "Không gian học tập FoxPy AI")


@app.route("/trac-nghiem")
@can_dang_nhap
def trang_trac_nghiem():
    return trang_chuc_nang("trac_nghiem", "Không gian học tập FoxPy AI")


@app.route("/hoc-tap/<int:tai_lieu_id>")
def hoc_tap_ai(tai_lieu_id):
    return redirect(url_for("trang_hoc_tap_ai", tai_lieu=tai_lieu_id))


@app.route("/api/tom-tat/<int:tai_lieu_id>", methods=["POST"])
@can_dang_nhap
def api_tom_tat(tai_lieu_id):
    che_do = (request.json or {}).get("che_do", "ngan_gon")
    conn = ket_noi_db()
    tl = conn.execute("SELECT * FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone()
    if not tl:
        conn.close()
        return jsonify(loi="Không tìm thấy tài liệu."), 404
    try:
        ket_qua = tom_tat_tai_lieu(tl["noi_dung_text"], che_do)
    except Exception as e:
        conn.close()
        return jsonify(loi=f"FoxPy chưa tóm tắt được: {e}"), 500
    conn.execute("UPDATE tai_lieu SET ban_tom_tat = ? WHERE id = ?", (ket_qua, tai_lieu_id))
    conn.commit()
    conn.close()
    return jsonify({"tom_tat": ket_qua})


@app.route("/api/chat/<int:tai_lieu_id>", methods=["POST"])
@can_dang_nhap
def api_chat(tai_lieu_id):
    cau_hoi = (request.json or {}).get("cau_hoi", "").strip()
    if not cau_hoi:
        return jsonify(loi="Hãy nhập câu hỏi."), 400
    user_id = session["user_id"]
    conn = ket_noi_db()
    cac_doan = conn.execute("SELECT * FROM doan_van_ban WHERE tai_lieu_id = ?", (tai_lieu_id,)).fetchall()
    try:
        tra_loi = tra_loi_chatbot(cau_hoi, cac_doan)
    except Exception as e:
        conn.close()
        return jsonify(loi=f"FoxPy chưa trả lời được: {e}"), 500

    conn.execute("INSERT INTO lich_su_chat (tai_lieu_id, nguoi_dung_id, vai_tro, noi_dung) VALUES (?, ?, 'user', ?)", (tai_lieu_id, user_id, cau_hoi))
    conn.execute("INSERT INTO lich_su_chat (tai_lieu_id, nguoi_dung_id, vai_tro, noi_dung) VALUES (?, ?, 'bot', ?)", (tai_lieu_id, user_id, tra_loi))
    conn.commit()
    conn.close()
    return jsonify({"tra_loi": tra_loi})


@app.route("/api/tao-trac-nghiem/<int:tai_lieu_id>", methods=["POST"])
@can_dang_nhap
def api_tao_trac_nghiem(tai_lieu_id):
    du_lieu = request.json or {}
    so_cau = kep_so_nguyen(du_lieu.get("so_cau", 5), 5, 1, 20)
    do_kho = du_lieu.get("do_kho", "trung bình")
    conn = ket_noi_db()
    tl = conn.execute("SELECT * FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone()
    conn.close()
    if not tl:
        return jsonify(loi="Không tìm thấy tài liệu."), 404
    try:
        tranh = du_lieu.get("tranh")
        tranh = [str(x)[:200] for x in tranh[-40:]] if isinstance(tranh, list) else []
        bo_cau_hoi = tao_cau_hoi_trac_nghiem(tl["noi_dung_text"], so_cau, do_kho, tranh)
    except Exception as e:
        return jsonify(loi=f"FoxPy chưa tạo được đề: {e}"), 500
    return jsonify({"cau_hoi": bo_cau_hoi})


@app.route("/api/luu-ket-qua/<int:tai_lieu_id>", methods=["POST"])
@can_dang_nhap
def api_luu_ket_qua(tai_lieu_id):
    du_lieu = request.get_json(silent=True) or {}
    cac_cau = du_lieu.get("chi_tiet")
    if not (isinstance(cac_cau, list) and 1 <= len(cac_cau) <= 20
            and all(isinstance(q, dict) and isinstance(q.get("lua_chon"), dict) for q in cac_cau)):
        return jsonify(loi="Kết quả không hợp lệ."), 400
    chi_tiet = [{
        "cau_hoi": str(q.get("cau_hoi", ""))[:1000],
        "lua_chon": {k: str(q["lua_chon"][k])[:500] for k in "ABCD" if k in q["lua_chon"]},
        "dap_an": str(q.get("dap_an", "")).strip().upper()[:1],
        "giai_thich": str(q.get("giai_thich", ""))[:1000],
        "chon": str(q.get("chon", ""))[:1],
    } for q in cac_cau]
    tong_so_cau = len(chi_tiet)
    so_cau_dung = sum(1 for q in chi_tiet if q["chon"] and q["chon"] == q["dap_an"])
    conn = ket_noi_db()
    if not conn.execute("SELECT 1 FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone():
        conn.close()
        return jsonify(loi="Không tìm thấy tài liệu."), 404
    conn.execute(
        "INSERT INTO ket_qua_trac_nghiem (tai_lieu_id, nguoi_dung_id, so_cau_dung, tong_so_cau, chi_tiet) "
        "VALUES (?, ?, ?, ?, ?)",
        (tai_lieu_id, session["user_id"], so_cau_dung, tong_so_cau, json.dumps(chi_tiet, ensure_ascii=False)),
    )
    conn.commit()
    conn.close()
    return jsonify(ok=True)


@app.route("/api/the-ghi-nho/<int:tai_lieu_id>", methods=["POST"])
@can_dang_nhap
def api_the_ghi_nho(tai_lieu_id):
    du_lieu = request.json or {}
    so_the = kep_so_nguyen(du_lieu.get("so_the", 6), 6, 1, 30)
    conn = ket_noi_db()
    tl = conn.execute("SELECT * FROM tai_lieu WHERE id = ?", (tai_lieu_id,)).fetchone()
    conn.close()
    if not tl:
        return jsonify(loi="Không tìm thấy tài liệu."), 404
    try:
        ds_the = tao_the_ghi_nho(tl["noi_dung_text"], so_the)
    except Exception as e:
        return jsonify(loi=f"FoxPy chưa tạo được thẻ ghi nhớ: {e}"), 500
    return jsonify({"the_ghi_nho": ds_the})


@app.route("/api/dich-anh", methods=["POST"])
@can_dang_nhap
def api_dich_anh():
    du_lieu = request.json or {}
    huong = du_lieu.get("huong", "vi_en")
    nguon = (du_lieu.get("nguon") or "").strip()
    dich = (du_lieu.get("dich") or "").strip()
    van_ban = (du_lieu.get("van_ban") or "").strip()
    tai_lieu_id = du_lieu.get("tai_lieu_id")

    if not van_ban and tai_lieu_id:
        conn = ket_noi_db()
        tl = conn.execute("SELECT noi_dung_text FROM tai_lieu WHERE id = ?", (int(tai_lieu_id),)).fetchone()
        conn.close()
        if tl:
            van_ban = tl["noi_dung_text"] or ""

    if not van_ban:
        return jsonify(loi="Hãy nhập nội dung hoặc chọn tài liệu cần dịch."), 400
    try:
        if dich:
            ket_qua = dich_da_ngon_ngu(van_ban, nguon or "auto", dich)
        else:
            ket_qua = dich_tieng_anh(van_ban, huong)
    except Exception as e:
        return jsonify(loi=f"FoxPy chưa dịch được: {e}"), 500
    return jsonify({"ban_dich": ket_qua})


@app.route("/api/chatbot", methods=["POST"])
@can_dang_nhap
def api_chatbot_chung():
    du_lieu = request.json or {}
    cau_hoi = du_lieu.get("cau_hoi", "").strip()
    if not cau_hoi:
        return jsonify(loi="Hãy nhập câu hỏi."), 400
    try:
        return jsonify(tra_loi=tro_chuyen_chung(cau_hoi, du_lieu.get("lich_su", [])))
    except Exception as e:
        return jsonify(loi=f"FoxPy chưa trả lời được: {e}"), 500


if __name__ == "__main__":
    app.run(debug=True)