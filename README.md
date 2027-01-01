# 🦊 FoxPy – Trợ lý học tập AI (AI Study Assistant)

**Học phần:** Đồ án cơ sở 02 — Khoa Công nghệ Thông tin, Trường Đại học Nam Cần Thơ

## Giới thiệu tổng quan
**FoxPy** là website trợ lý học tập tích hợp trí tuệ nhân tạo, được xây dựng cho **Đồ án cơ sở 2**.

Khi tự học, sinh viên thường phải đọc nhiều tài liệu dài, khó nắm ý chính, thiếu công cụ tự kiểm tra và phải chuyển qua lại giữa nhiều ứng dụng. FoxPy gom các công việc đó vào một nơi: **lưu trữ → đọc hiểu → ôn tập → theo dõi tiến độ**. Người học tải tài liệu PDF, Word hoặc TXT lên, AI (Google Gemini) hỗ trợ tóm tắt, hỏi đáp, tạo đề trắc nghiệm và thẻ ghi nhớ từ chính tài liệu đó.

### Quy trình sử dụng
1. Đăng ký, đăng nhập.
2. Tải tài liệu lên kho.
3. Đọc, tóm tắt, hỏi đáp hoặc dịch nội dung.
4. Làm trắc nghiệm, ôn thẻ ghi nhớ.
5. Xem lại bài đã làm và theo dõi tiến độ.

**🔗 Demo:** https://foxpy-study.onrender.com

> Demo dùng gói miễn phí của Render: lần truy cập đầu có thể chờ khoảng 1 phút. Dữ liệu mới tạo trên web sẽ mất khi máy chủ khởi động lại.

## Tài khoản demo
| Tên đăng nhập | Mật khẩu |
| --- | --- |
| `bngan` | `123456` |

Tài khoản đã có sẵn tài liệu để thử các chức năng AI. Vui lòng không đổi mật khẩu hoặc xóa tài liệu.

## Thông tin sinh viên
* **Họ và tên:** Đặng Trần Bích Ngân
* **MSSV:** 237183
* **Lớp:** DH23TIN09 – Khoa Công nghệ Thông tin
* **Trường:** Đại học Nam Cần Thơ (DNC)

## Chức năng chính
| Chức năng | Mô tả |
| --- | --- |
| Tài khoản | Đăng ký, đăng nhập, đăng xuất, đổi mật khẩu |
| Kho tài liệu | Đăng, tìm kiếm, lọc theo thời gian, xem trực tiếp, tải về, xóa tài liệu của mình |
| Thảo luận | Bình luận và trả lời theo từng tài liệu, khách được bình luận ẩn danh |
| Tóm tắt | Ngắn gọn, chi tiết hoặc gạch đầu dòng |
| Hỏi đáp theo tài liệu | Tìm đoạn liên quan (theo từ khóa) trong toàn bộ tài liệu, lưu lịch sử trò chuyện |
| Trắc nghiệm | Chọn số câu và độ khó, nộp bài chấm điểm, tạo đề khác, xem lại 5 lần làm gần nhất |
| Thẻ ghi nhớ | Tạo bằng AI hoặc nhập tay, lật và trộn thẻ |
| Dịch thuật | Dịch đa ngôn ngữ, tự nhận diện ngôn ngữ nguồn |
| Tiến độ học tập | Số lần làm bài, tỉ lệ đúng, biểu đồ 20 lần gần nhất, thống kê theo tài liệu |
| Trợ lý FoxPy AI | Khung trò chuyện học tập ở góc màn hình |

Các chức năng AI yêu cầu đăng nhập và dùng tài liệu do chính bạn tải lên.

## Phân quyền
| Người dùng | Được làm |
| --- | --- |
| Khách | Xem, tìm kiếm, tải tài liệu, bình luận ẩn danh |
| Thành viên | Thêm: đăng, xóa tài liệu của mình, dùng các công cụ AI, xem tiến độ, đổi mật khẩu |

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
| `thu_vien.txt` | Danh sách thư viện cần cài |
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

## Hướng dẫn dùng nhanh
1. Vào **Đăng nhập / Đăng ký** và tạo tài khoản (mật khẩu từ 6 ký tự).
2. Vào **Học tập AI**, chọn tệp rồi bấm **Tải lên & học**.
3. Chọn **Tóm tắt**, **Hỏi đáp** hoặc **Trắc nghiệm**.
4. Vào **Thẻ ghi nhớ** hoặc **Dịch thuật** khi cần.
5. Vào **Tiến độ** để xem kết quả các lần làm bài.

## Triển khai trên Render
| Mục | Giá trị |
| --- | --- |
| Build Command | `pip install -r thu_vien.txt` |
| Start Command | `gunicorn ung_dung:app --timeout 120` |
| Biến môi trường | `GEMINI_API_KEY`, `SECRET_KEY`, `PYTHON_VERSION=3.12.8` |

## Bảo mật
Không đưa `cai_dat.env`, API key, `venv/` hoặc `__pycache__/` lên GitHub.

## Hạn chế
* Hỏi đáp chọn đoạn theo từ khóa, chưa hiểu theo ngữ nghĩa.
* Chưa đọc được PDF dạng ảnh quét.
* Chưa có trang quản trị, giới hạn dung lượng tệp và chống giả mạo yêu cầu (CSRF).
* Câu trả lời của AI có thể chưa chính xác, cần đối chiếu với tài liệu gốc.

## Hướng phát triển
* Tìm kiếm theo ngữ nghĩa (embedding) để hỏi đáp chính xác hơn.
* Nhận dạng chữ (OCR) cho tài liệu ảnh quét, hỗ trợ thêm tệp PowerPoint.
* Ôn lại các câu đã trả lời sai, nhắc lịch ôn tập.
* Bổ sung trang quản trị, kiểm duyệt nội dung và tăng cường bảo mật.
* Dùng cơ sở dữ liệu và nơi lưu tệp bền vững khi triển khai thật.
* Tối ưu giao diện điện thoại.

## Tài liệu tham khảo
1. [Flask – Tài liệu chính thức](https://flask.palletsprojects.com/)
2. [Werkzeug – Bảo mật mật khẩu và tiện ích web](https://werkzeug.palletsprojects.com/)
3. [Jinja – Bộ máy mẫu giao diện](https://jinja.palletsprojects.com/)
4. [SQLite – Tài liệu](https://www.sqlite.org/docs.html)
5. [Google Gemini API](https://ai.google.dev/gemini-api/docs)
6. [pypdf – Đọc tệp PDF](https://pypdf.readthedocs.io/)
7. [python-docx – Đọc tệp Word](https://python-docx.readthedocs.io/)
8. [docx-preview – Hiển thị DOCX trên trình duyệt](https://github.com/VolodymyrBaydalka/docxjs)
9. [MDN Web Docs – HTML, CSS, JavaScript](https://developer.mozilla.org/)
10. [Gunicorn – Máy chủ WSGI](https://gunicorn.org/)
11. [Render – Triển khai ứng dụng Flask](https://render.com/docs/deploy-flask)
