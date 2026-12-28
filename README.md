# 🦊 AI Study Assistant — FoxPy

Hệ thống web trợ lý học tập thông minh tích hợp AI, hỗ trợ quản lý tài liệu, tra cứu/tóm tắt nội dung, dịch thuật, thẻ ghi nhớ, bình luận trao đổi và trò chuyện học tập.

## 📌 Thông tin sinh viên thực hiện
* **Họ và tên:** Đặng Trần Bích Ngân
* **MSSV:** 237183
* **Lớp:** DH23TIN09 — Khoa Công nghệ Thông tin
* **Trường:** Đại học Nam Cần Thơ (DNC)
* **Repository:** https://github.com/s237183-blip/AI-Study-Assistant

## 🚀 Giới thiệu đề tài
Xây dựng hệ thống web tích hợp AI giúp tối ưu quá trình tự học từ tài liệu (PDF, Word, TXT). Hệ thống hỗ trợ quản lý kho tài liệu, chia đoạn nội dung, tóm tắt, hỏi đáp, tạo câu hỏi trắc nghiệm, thẻ ghi nhớ, dịch tiếng Anh và thảo luận theo từng tài liệu.

## ✨ Chức năng chính
* Đăng ký, đăng nhập và quản lý phiên người dùng.
* Tải tài liệu học tập vào `tai_lieu_tai_len/`, trích xuất và phân đoạn nội dung (`doan_van_ban`), lưu ghi chú và xem tài liệu trực tiếp.
* Trợ lý AI hỗ trợ tóm tắt, giải thích, hỏi đáp theo tài liệu và lưu lịch sử trò chuyện (`lich_su_chat`).
* Ôn tập bằng thẻ ghi nhớ và câu hỏi trắc nghiệm.
* Hỗ trợ dịch tiếng Anh phục vụ đọc hiểu tài liệu.
* Bình luận và phản hồi theo từng tài liệu (`binh_luan`, phân cấp qua `cha_id`).

## 🛠️ Công nghệ sử dụng
* **Backend:** Python, Flask
* **Cơ sở dữ liệu:** SQLite (`foxpy_dulieu.db`)
* **Frontend:** HTML, CSS (`static/giao_dien.css`), JavaScript
* **AI:** Google Gemini API (`xu_ly_ai.py`)
* **Xử lý tài liệu:** `xu_ly_tai_lieu.py`

## 🗄️ Cơ sở dữ liệu

| Bảng | Nội dung lưu trữ | Ghi chú |
| --- | --- | --- |
| `nguoi_dung` | Tài khoản và hồ sơ người dùng | Xác thực và quản lý phiên |
| `tai_lieu` | Thông tin tài liệu, đường dẫn tệp, ghi chú | Liên kết với `tai_lieu_tai_len/` |
| `doan_van_ban` | Các đoạn văn bản trích xuất | Phục vụ tra cứu và xử lý nội dung |
| `lich_su_chat` | Lịch sử trao đổi với trợ lý AI | Lưu theo người dùng |
| `ket_qua_trac_nghiem` | Kết quả làm trắc nghiệm | Dự kiến dùng để theo dõi tiến độ |
| `binh_luan` | Bình luận và phản hồi | Hỗ trợ phản hồi lồng nhau |

## 🗂️ Cấu trúc thư mục
* `ung_dung.py`: Khởi chạy ứng dụng web và định tuyến.
* `co_so_du_lieu.py`: Kết nối, khởi tạo và thao tác SQLite.
* `xu_ly_ai.py`: Gọi AI, tóm tắt và hỏi đáp.
* `xu_ly_tai_lieu.py`: Đọc, trích xuất và phân đoạn tài liệu.
* `tao_bai_mau.py`: Tạo dữ liệu mẫu.
* `thu_vien.txt`: Danh sách thư viện Python.
* `static/`: CSS và hình ảnh giao diện.
* `templates/`: Các giao diện HTML.
* `tai_lieu_tai_len/`: Tài liệu đã tải lên.

## ⚙️ Cài đặt và chạy trên Windows (dành cho giảng viên / người chấm)

**Yêu cầu:** Python 3.10 trở lên, Git (hoặc tải ZIP), có Internet để cài thư viện và dùng AI. LibreOffice là tùy chọn, giúp xem file Word đẹp hơn.

### Bước 1. Tải mã nguồn

```powershell
git clone https://github.com/s237183-blip/AI-Study-Assistant.git
cd AI-Study-Assistant
```

Hoặc trên GitHub bấm **Code → Download ZIP**, giải nén rồi mở PowerShell tại thư mục dự án.

### Bước 2. Cài thư viện

```powershell
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r thu_vien.txt
```

### Bước 3. Cấu hình API key

Tạo API key tại https://aistudio.google.com/apikey, sau đó tạo file `cai_dat.env` ở thư mục gốc dự án:

```env
SECRET_KEY=doi_thanh_chuoi_bi_mat_dai_va_ngau_nhien
GEMINI_API_KEY=dan_api_key_vao_day
```

Không có API key, web vẫn chạy (quản lý tài liệu, bình luận), chỉ các chức năng AI không dùng được.

### Bước 4. Chạy ứng dụng

```powershell
python ung_dung.py
```

Mở http://127.0.0.1:5000, đăng ký tài khoản mới rồi đăng nhập. Cơ sở dữ liệu `foxpy_dulieu.db` đã có sẵn, không cần cài máy chủ CSDL.

### Nếu gặp lỗi
* Lệnh `py` không chạy: thử `python -m venv venv`.
* PowerShell chặn kích hoạt venv: chạy `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` rồi kích hoạt lại.

## 🔒 Lưu ý bảo mật
* Không commit `cai_dat.env`, API key, `venv/`, `__pycache__/` hoặc file sao lưu `*.db.bak`.
* Kiểm tra kỹ các tệp trong `tai_lieu_tai_len/` trước khi để repository ở chế độ Public.