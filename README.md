# 🦊 FoxPy – Trợ lý học tập AI (AI Study Assistant)

Website giúp sinh viên tự học từ tài liệu PDF, Word, TXT: lưu trữ và chia sẻ tài liệu, tóm tắt, hỏi đáp, làm trắc nghiệm, ôn thẻ ghi nhớ và dịch thuật.

**🔗 Demo:** https://foxpy-study.onrender.com

> Demo dùng gói miễn phí của Render: lần truy cập đầu có thể chờ khoảng 1 phút. Dữ liệu mới tạo trên web sẽ mất khi máy chủ khởi động lại.

## Thông tin sinh viên
* **Họ và tên:** Đặng Trần Bích Ngân
* **MSSV:** 237183
* **Lớp:** DH23TIN09 – Khoa Công nghệ Thông tin
* **Trường:** Đại học Nam Cần Thơ (DNC)

## Chức năng chính
* **Tài khoản:** đăng ký, đăng nhập, đăng xuất, đổi mật khẩu.
* **Kho tài liệu:** đăng, tìm kiếm, lọc theo thời gian, xem trực tiếp, tải về, xóa tài liệu của mình.
* **Thảo luận:** bình luận và trả lời theo từng tài liệu, khách được bình luận ẩn danh.
* **Tóm tắt:** ngắn gọn, chi tiết hoặc gạch đầu dòng.
* **Hỏi đáp theo tài liệu:** tìm đoạn liên quan (theo từ khóa) trong toàn bộ tài liệu, lưu lịch sử trò chuyện.
* **Trắc nghiệm:** chọn số câu và độ khó, nộp bài chấm điểm, tạo đề khác, xem lại 5 lần làm gần nhất.
* **Thẻ ghi nhớ:** tạo bằng AI hoặc nhập tay, lật và trộn thẻ.
* **Dịch thuật:** dịch đa ngôn ngữ, tự nhận diện ngôn ngữ nguồn.
* **Trợ lý FoxPy AI:** khung trò chuyện ở góc màn hình.

Các chức năng AI yêu cầu đăng nhập và dùng tài liệu do chính bạn tải lên.

## Công nghệ
| Phần | Công nghệ |
| --- | --- |
| Máy chủ | Python, Flask, Gunicorn |
| Cơ sở dữ liệu | SQLite |
| Giao diện | HTML, CSS, JavaScript |
| AI | Google Gemini API (`google-genai`) |
| Đọc tài liệu | `pypdf`, `python-docx`; xem DOCX bằng `docx-preview` (cần Internet) |

## Cấu trúc mã nguồn
| Tệp / thư mục | Nhiệm vụ |
| --- | --- |
| `ung_dung.py` | Khởi chạy ứng dụng, định tuyến, xử lý nghiệp vụ |
| `co_so_du_lieu.py` | Kết nối và khởi tạo SQLite |
| `xu_ly_tai_lieu.py` | Trích xuất và chia đoạn văn bản |
| `xu_ly_ai.py` | Gọi Gemini: tóm tắt, hỏi đáp, trắc nghiệm, thẻ, dịch |
| `tao_bai_mau.py` | Tạo dữ liệu mẫu |
| `templates/`, `static/` | Giao diện và hình ảnh |
| `tai_lieu_tai_len/` | Tệp người dùng tải lên |

## Cơ sở dữ liệu
| Bảng | Nội dung |
| --- | --- |
| `nguoi_dung` | Tài khoản, mật khẩu đã băm |
| `tai_lieu` | Thông tin tài liệu và nội dung trích xuất |
| `doan_van_ban` | Các đoạn văn bản của tài liệu |
| `lich_su_chat` | Lịch sử hỏi đáp theo người dùng |
| `ket_qua_trac_nghiem` | Điểm và chi tiết từng lần làm bài |
| `binh_luan` | Bình luận và phản hồi (`cha_id`) |

## Cài đặt và chạy trên máy (Windows)
**Yêu cầu:** Python 3.10 trở lên, Git, có Internet.

```powershell
git clone https://github.com/s237183-blip/AI-Study-Assistant.git
cd AI-Study-Assistant
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r thu_vien.txt
```

Tạo API key tại https://aistudio.google.com/apikey, rồi tạo file `cai_dat.env` ở thư mục gốc:

```env
SECRET_KEY=chuoi_bi_mat_dai_va_ngau_nhien
GEMINI_API_KEY=api_key_cua_ban
```

Chạy ứng dụng và mở http://127.0.0.1:5000:

```powershell
python ung_dung.py
```

Không có API key, web vẫn chạy, chỉ các chức năng AI không dùng được.

**Lỗi thường gặp**
* Lệnh `py` không chạy: thử `python -m venv venv`.
* PowerShell chặn kích hoạt venv: chạy `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` rồi kích hoạt lại.

## Triển khai trên Render
| Mục | Giá trị |
| --- | --- |
| Build Command | `pip install -r thu_vien.txt` |
| Start Command | `gunicorn ung_dung:app --timeout 120` |
| Biến môi trường | `GEMINI_API_KEY`, `SECRET_KEY`, `PYTHON_VERSION=3.12.8` |

## Bảo mật
Không đưa `cai_dat.env`, API key, `venv/` hoặc `__pycache__/` lên GitHub.
