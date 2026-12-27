# 🦊 AI Study Assistant — FoxPy

Hệ thống web trợ lý học tập thông minh tích hợp AI, hỗ trợ quản lý tài liệu, tra cứu/tóm tắt nội dung, dịch thuật, thẻ ghi nhớ, bình luận trao đổi và trò chuyện học tập.

## 📌 Thông tin sinh viên thực hiện
* **Họ và tên:** Đặng Trần Bích Ngân
* **MSSV:** 237183
* **Lớp:** DH23TIN09 — Khoa Công nghệ Thông tin
* **Trường:** Đại học Nam Cần Thơ (DNC)
* **Repository:** https://github.com/s237183-blip/AI-Study-Assistant

## 🚀 Giới thiệu đề tài
Xây dựng hệ thống web tích hợp AI giúp tối ưu quá trình tự học từ tài liệu (PDF, Word, TXT, v.v.). Hệ thống hỗ trợ quản lý kho tài liệu, chia đoạn nội dung, tóm tắt, hỏi đáp, thẻ ghi nhớ, dịch tiếng Anh và thảo luận theo từng tài liệu.

## ✨ Chức năng chính
* Đăng ký, đăng nhập và quản lý phiên người dùng.
* Tải tài liệu học tập vào `tai_lieu_tai_len/`, trích xuất và phân đoạn nội dung (`doan_van_ban`), lưu ghi chú và xem tài liệu trực tiếp.
* Trợ lý AI hỗ trợ tóm tắt, giải thích, hỏi đáp theo tài liệu và lưu lịch sử trò chuyện (`lich_su_chat`).
* Ôn tập bằng thẻ ghi nhớ và theo dõi kết quả trắc nghiệm (`ket_qua_trac_nghiem`).
* Công cụ hỗ trợ dịch tiếng Anh phục vụ đọc hiểu tài liệu.
* Bình luận và phản hồi theo từng tài liệu (`binh_luan`, hỗ trợ phân cấp qua `cha_id`).

## 🛠️ Công nghệ sử dụng
* **Backend:** Python, Flask
* **Cơ sở dữ liệu:** SQLite (`foxpy_dulieu.db`)
* **Frontend:** HTML, CSS (`static/giao_dien.css`), JavaScript
* **AI & xử lý tài liệu:** Tích hợp qua `xu_ly_ai.py` và `xu_ly_tai_lieu.py`

## 🗄️ Cơ sở dữ liệu
Hệ thống sử dụng **SQLite** với file chính **`foxpy_dulieu.db`** (không dùng `foxpy.db` cũ/trống):

| Bảng | Nội dung lưu trữ | Ghi chú |
| --- | --- | --- |
| `nguoi_dung` | Tài khoản và hồ sơ người dùng | Xác thực và quản lý phiên |
| `tai_lieu` | Metadata tài liệu, đường dẫn tệp và ghi chú | Liên kết với `tai_lieu_tai_len/` |
| `doan_van_ban` | Các đoạn văn bản trích xuất từ tài liệu | Phục vụ tra cứu và xử lý nội dung |
| `lich_su_chat` | Lịch sử trao đổi với trợ lý AI | Lưu theo người dùng/ngữ cảnh |
| `ket_qua_trac_nghiem` | Kết quả làm bài ôn tập/trắc nghiệm | Theo dõi tiến độ học tập |
| `binh_luan` | Bình luận và phản hồi trên tài liệu | Hỗ trợ `cha_id` cho phản hồi lồng nhau |

## 🗂️ Cấu trúc thư mục
* `ung_dung.py`: Điểm khởi chạy ứng dụng web và định tuyến (routes).
* `co_so_du_lieu.py`: Kết nối, khởi tạo và thao tác SQLite (`foxpy_dulieu.db`).
* `xu_ly_ai.py`: Xử lý gọi AI, tóm tắt và hỏi đáp.
* `xu_ly_tai_lieu.py`: Đọc, trích xuất và phân đoạn tài liệu tải lên.
* `tao_bai_mau.py`: Script hỗ trợ tạo dữ liệu/bài mẫu.
* `thu_vien.txt`: Danh sách thư viện Python phụ thuộc.
* `foxpy_dulieu.db`: Cơ sở dữ liệu SQLite chính.
* `static/`: CSS (`giao_dien.css`) và hình ảnh giao diện (`anh/`).
* `templates/`: Các giao diện HTML (`khung_chinh.html`, `kho_tai_lieu.html`, `xem_tai_lieu.html`, `chuc_nang.html`, `the_ghi_nho.html`, `dich_tieng_anh.html`, `dang_nhap_dang_ky.html`, `trang_gioi_thieu.html`).
* `tai_lieu_tai_len/`: Thư mục chứa tài liệu đã tải lên.

## ⚙️ Cài đặt và chạy trên Windows (dành cho giảng viên / người chấm)
```powershell
git clone [https://github.com/s237183-blip/AI-Study-Assistant.git](https://github.com/s237183-blip/AI-Study-Assistant.git)
cd AI-Study-Assistant
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r thu_vien.txt
python ung_dung.py
```

### 1. Tải mã nguồn
* **Bằng Git:** Dùng khối lệnh phía trên để clone nhánh `main` về máy.
* **Bằng file ZIP:** Trên GitHub bấm **Code** → **Download ZIP**, giải nén ra thư mục dự án, sau đó mở PowerShell tại thư mục đó.

### 2. Cấu hình biến môi trường
Tạo file `cai_dat.env` ở thư mục gốc của dự án (hoặc sao chép từ `cai_dat.env.example` nếu có; file `cai_dat.env` nằm trong `.gitignore` nên không đẩy lên Git):
```env
SECRET_KEY=doi_thanh_chuoi_bi_mat_dai_va_ngau_nhien
GEMINI_API_KEY=your_gemini_api_key_here
```
* `SECRET_KEY`: Khóa bí mật bảo vệ session đăng nhập.
* `GEMINI_API_KEY`: Tùy chọn; nếu chưa cấu hình, các chức năng quản lý tài liệu, ghi chú, bình luận và chế độ dự phòng vẫn hoạt động.

### 3. Khởi chạy và sử dụng
File SQLite **`foxpy_dulieu.db`** đã có sẵn trong dự án nên không cần cài thêm máy chủ CSDL. Sau khi chạy `python ung_dung.py`, mở địa chỉ local hiển thị trên terminal (thường là `http://127.0.0.1:5000`), đăng ký hoặc đăng nhập và bắt đầu sử dụng.

### 4. Ghi chú môi trường (nếu gặp lỗi trên máy)
* Nếu `py -3 -m venv venv` báo thiếu launcher trên Windows, có thể thử `py -3 -m venv --copies venv` hoặc chạy trực tiếp bằng bản Python đã cài sẵn các gói trong `thu_vien.txt`.
* Nếu PowerShell chặn kích hoạt `venv`, chạy tạm `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` rồi gọi lại `.\venv\Scripts\Activate.ps1`.

## 🔒 Lưu ý bảo mật
* Không commit `cai_dat.env`, API key, `venv/`, `__pycache__/`, `foxpy.db` hoặc file sao lưu `*.db.bak` lên GitHub.
* Kiểm tra kỹ các tệp trong `tai_lieu_tai_len/` trước khi để repository ở chế độ Public.
