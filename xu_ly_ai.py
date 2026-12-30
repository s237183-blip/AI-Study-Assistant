import json
import math
import random
import os
import re
import time
from dotenv import load_dotenv
from google import genai

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, "cai_dat.env"))

NGON_NGU_HO_TRO = {
    "auto": "Tự động nhận diện",
    "vi": "Tiếng Việt",
    "en": "Tiếng Anh",
    "ja": "Tiếng Nhật",
    "ko": "Tiếng Hàn",
    "zh": "Tiếng Trung (Giản thể)",
    "fr": "Tiếng Pháp",
    "de": "Tiếng Đức",
    "es": "Tiếng Tây Ban Nha",
    "th": "Tiếng Thái",
}


def _lay_client():
    api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


def _chuan_hoa_ten_model(ten):
    ten = (ten or "").strip()
    if ten.startswith("models/"):
        ten = ten.split("/", 1)[1]
    return ten


def _lay_danh_sach_model():
    raw_models = [
        os.getenv("GEMINI_MODEL", ""),
        "gemini-3.5-flash-lite",
        "gemini-2.5-flash-lite",
        "gemini-2.0-flash",
    ]
    danh_sach = []
    for m in raw_models:
        cm = _chuan_hoa_ten_model(m)
        if cm and cm not in danh_sach:
            danh_sach.append(cm)
    return danh_sach


def _la_loi_tam_thoi(err_msg):
    msg = (err_msg or "").lower()
    return any(
        k in msg
        for k in (
            "503",
            "unavailable",
            "high demand",
            "overloaded",
            "429",
            "resource_exhausted",
            "rate limit",
            "timeout",
            "deadline",
        )
    )


def _la_loi_khong_tim_thay(err_msg):
    msg = (err_msg or "").lower()
    return "404" in msg or "not_found" in msg or "not found" in msg


def _goi_gemini(prompt):
    client = _lay_client()
    if client is None:
        raise RuntimeError("Chưa cấu hình GEMINI_API_KEY trong biến môi trường hoặc file cai_dat.env")

    danh_sach_model = _lay_danh_sach_model()
    loi_cuoi = None
    for model_name in danh_sach_model:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                text = (getattr(resp, "text", None) or "").strip()
                if text:
                    return text
            except Exception as e:
                loi_cuoi = e
                msg = str(e)
                if _la_loi_khong_tim_thay(msg):
                    break
                if _la_loi_tam_thoi(msg):
                    if attempt == 0:
                        time.sleep(1.2)
                        continue
                    break
                raise

    if loi_cuoi:
        raise loi_cuoi
    raise RuntimeError("Không nhận được phản hồi từ Gemini.")


def _tach_json(text):
    raw = (text or "").strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except Exception:
        match = re.search(r"(\[.*\]|\{.*\})", raw, flags=re.DOTALL)
        if match:
            return json.loads(match.group(1))
        raise


def tom_tat_tai_lieu(noi_dung, che_do="ngan_gon"):
    doan = (noi_dung or "")[:18000]
    if che_do == "chi_tiet":
        yeu_cau = "Tóm tắt chi tiết, đầy đủ các luận điểm, khái niệm và ví dụ chính bằng tiếng Việt."
    elif che_do == "gach_dau_dong":
        yeu_cau = "Tóm tắt dưới dạng các gạch đầu dòng ngắn gọn, rõ ý bằng tiếng Việt."
    else:
        yeu_cau = "Tóm tắt ngắn gọn, súc tích các ý cốt lõi nhất bằng tiếng Việt."

    prompt = (
        f"{yeu_cau}\n\n"
        f"Nội dung tài liệu:\n{doan}"
    )
    return _goi_gemini(prompt)


TU_BO_QUA = set(
    "là gì của và các những có cho trong về được một này đó khi thì với hãy như thế nào "
    "bao nhiêu tại sao vì nêu cho biết bạn mình tài liệu the is of a an and what".split()
)


def _tach_tu(van_ban):
    """Tách tiếng và cặp tiếng liền nhau (từ tiếng Việt thường gồm 2 tiếng)."""
    tieng = re.findall(r"\w+", (van_ban or "").lower())
    don = [t for t in tieng if t not in TU_BO_QUA and len(t) > 1]
    doi = [f"{a} {b}" for a, b in zip(tieng, tieng[1:])
           if a not in TU_BO_QUA or b not in TU_BO_QUA]
    return don + doi


def chon_doan_lien_quan(cau_hoi, cac_doan, so_doan=12):
    """Tìm trong TOÀN BỘ tài liệu những đoạn liên quan nhất đến câu hỏi."""
    ds = sorted(cac_doan or [], key=lambda d: d["so_thu_tu"])
    if len(ds) <= so_doan:
        return ds

    tap_tu = [set(_tach_tu(d["noi_dung"])) for d in ds]
    diem = [0.0] * len(ds)
    for tu in set(_tach_tu(cau_hoi)):
        vi_tri = [i for i, tap in enumerate(tap_tu) if tu in tap]
        if vi_tri:
            trong_so = math.log(1 + len(ds) / len(vi_tri))  # từ càng hiếm càng nặng
            for i in vi_tri:
                diem[i] += trong_so

    chon = {0}  # đoạn mở đầu thường nêu chủ đề
    for i in sorted(range(len(ds)), key=lambda i: -diem[i]):
        if diem[i] <= 0 or len(chon) >= so_doan:
            break
        chon.add(i)

    # Còn chỗ (câu hỏi chung chung) thì lấy thêm các đoạn rải đều khắp tài liệu
    con_lai = [i for i in range(len(ds)) if i not in chon]
    thieu = so_doan - len(chon)
    if thieu > 0:
        buoc = len(con_lai) / thieu
        chon.update(con_lai[int((k + 0.5) * buoc)] for k in range(thieu))

    return [ds[i] for i in sorted(chon)]


def tra_loi_chatbot(cau_hoi, cac_doan):
    ngu_canh = "\n\n".join(
        f"[Đoạn {d['so_thu_tu']}] {d['noi_dung']}" for d in chon_doan_lien_quan(cau_hoi, cac_doan)
    )[:16000]
    prompt = (
        "Bạn là trợ lý học tập FoxPy. Trả lời câu hỏi bám sát ngữ cảnh tài liệu bên dưới bằng tiếng Việt. "
        "Nếu tài liệu không đề cập, hãy nói rõ.\n\n"
        f"Ngữ cảnh:\n{ngu_canh}\n\n"
        f"Câu hỏi: {cau_hoi}"
    )
    return _goi_gemini(prompt)


def _lay_mau(noi_dung, toi_da=16000, co_khuc=2000):
    """Tài liệu dài thì lấy ngẫu nhiên nhiều khúc, để mỗi đề hỏi phần khác nhau."""
    noi_dung = noi_dung or ""
    if len(noi_dung) <= toi_da:
        return noi_dung
    khuc = [noi_dung[i:i + co_khuc] for i in range(0, len(noi_dung), co_khuc)]
    chon = sorted(random.sample(range(len(khuc)), toi_da // co_khuc))
    return "\n...\n".join(khuc[i] for i in chon)


def tao_cau_hoi_trac_nghiem(noi_dung, so_cau=5, do_kho="trung bình", tranh=None):
    doan = _lay_mau(noi_dung, toi_da=15900)
    yeu_cau_moi = ""
    if tranh:
        yeu_cau_moi = (
            "Hãy hỏi về các ý KHÁC, không lặp lại hay diễn đạt lại những câu đã hỏi sau:\n- "
            + "\n- ".join(tranh) + "\n\n"
        )
    prompt = (
        f"Tạo {so_cau} câu hỏi trắc nghiệm mức độ {do_kho} dựa trên tài liệu sau. "
        "Trả về DUY NHẤT một JSON array hợp lệ theo cấu trúc:\n"
        '[{"cau_hoi":"...","lua_chon":{"A":"...","B":"...","C":"...","D":"..."},"dap_an":"A","giai_thich":"..."}]\n\n'
        f"{yeu_cau_moi}Tài liệu:\n{doan}"
    )
    return _tach_json(_goi_gemini(prompt))


def tao_the_ghi_nho(noi_dung, so_the=6):
    doan = (noi_dung or "")[:16000]
    prompt = (
        f"Tạo {so_the} thẻ ghi nhớ (flashcards) để ôn tập tài liệu sau. "
        "Trả về DUY NHẤT một JSON array hợp lệ theo cấu trúc:\n"
        '[{"mat_truoc":"...","mat_sau":"..."}]\n\n'
        f"Tài liệu:\n{doan}"
    )
    return _tach_json(_goi_gemini(prompt))


def dich_da_ngon_ngu(van_ban, nguon="auto", dich="vi"):
    doan = (van_ban or "")[:14000]
    ma_nguon = (nguon or "auto").strip().lower()
    ma_dich = (dich or "vi").strip().lower()
    ten_dich = NGON_NGU_HO_TRO.get(ma_dich, ma_dich or "Tiếng Việt")

    if ma_nguon in ("auto", ""):
        chi_dan = f"Tự động nhận diện ngôn ngữ gốc của đoạn văn sau và dịch chính xác sang {ten_dich}."
    else:
        ten_nguon = NGON_NGU_HO_TRO.get(ma_nguon, ma_nguon)
        chi_dan = f"Dịch chính xác đoạn văn sau từ {ten_nguon} sang {ten_dich}."

    prompt = (
        f"{chi_dan} "
        "Chỉ xuất ra DUY NHẤT bản dịch thuần, không chào hỏi, không giải thích, "
        "không mở ngoặc, không dùng dấu ngoặc kép hay markdown.\n\n"
        f"{doan}"
    )
    kq = _goi_gemini(prompt).strip()
    kq = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", kq).strip()
    kq = kq.strip('"').strip("'").strip()
    return kq


def dich_tieng_anh(van_ban, huong="vi_en"):
    if huong == "en_vi":
        return dich_da_ngon_ngu(van_ban, "en", "vi")
    if "_" in (huong or ""):
        parts = huong.split("_", 1)
        return dich_da_ngon_ngu(van_ban, parts[0], parts[1])
    return dich_da_ngon_ngu(van_ban, "vi", "en")


def tro_chuyen_chung(cau_hoi, lich_su=None):
    lines = []
    for item in (lich_su or [])[-8:]:
        role = item.get("vai_tro") or item.get("role") or "user"
        content = item.get("noi_dung") or item.get("content") or ""
        if content:
            lines.append(f"{role}: {content}")
    lines.append(f"user: {cau_hoi}")
    prompt = "Bạn là trợ lý học tập FoxPy. Trả lời ngắn gọn, hữu ích bằng tiếng Việt.\n\n" + "\n".join(lines)
    return _goi_gemini(prompt)
