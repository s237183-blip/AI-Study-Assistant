"""Tạo vài bài đăng mẫu cho FoxPy (kèm tệp thật và bình luận mẫu).
Chạy một lần trong thư mục project:  python tao_bai_mau.py
Chạy lại nhiều lần cũng không bị trùng bài."""
import os
import secrets
from werkzeug.security import generate_password_hash
from docx import Document

from co_so_du_lieu import ket_noi_db, khoi_tao_db
from xu_ly_tai_lieu import trich_xuat_noi_dung, chia_nho_van_ban

THU_MUC = "tai_lieu_tai_len"

# Tài khoản mẫu (mật khẩu ngẫu nhiên, không ai đăng nhập được)
NGUOI_DUNG = [("Minh Anh", "minhanh_mau"), ("Quốc Bảo", "quocbao_mau"), ("Thu Hà", "thuha_mau")]

# nguoi: vị trí trong NGUOI_DUNG; gio_truoc: đăng cách đây bao nhiêu giờ
# binh_luan: (vị trí người bình luận, nội dung); vị trí None = khách ẩn danh
BAI_MAU = [
    {
        "tieu_de": "Tổng quan về Hệ điều hành", "mon_hoc": "Hệ điều hành",
        "file": "mau_he_dieu_hanh.txt", "nguoi": 0, "gio_truoc": 72,
        "noi_dung": """
Hệ điều hành là phần mềm trung gian giữa phần cứng và người dùng. Nhiệm vụ chính gồm quản lý tiến trình, quản lý bộ nhớ, quản lý tệp và quản lý thiết bị vào ra.

Tiến trình là một chương trình đang chạy. Mỗi tiến trình có các trạng thái: mới tạo, sẵn sàng, đang chạy, chờ và kết thúc. Bộ lập lịch CPU quyết định tiến trình nào được chạy tiếp theo, với các thuật toán phổ biến như FCFS, SJF và Round Robin.

Deadlock (bế tắc) xảy ra khi các tiến trình cùng chờ tài nguyên của nhau và không tiến trình nào chạy tiếp được. Deadlock cần đủ bốn điều kiện: loại trừ tương hỗ, giữ và chờ, không chiếm quyền, và chờ vòng tròn. Chỉ cần phá vỡ một trong bốn điều kiện thì có thể ngăn ngừa deadlock.

Bộ nhớ ảo cho phép chạy chương trình lớn hơn bộ nhớ vật lý bằng cách đưa các trang ít dùng ra đĩa. Khi trang cần dùng không có trong RAM sẽ xảy ra lỗi trang (page fault).
""",
        "binh_luan": [(1, "Phần deadlock tóm gọn dễ hiểu quá, cảm ơn bạn!"),
                      (None, "Có bạn nào có thêm bài tập về lập lịch CPU không?")],
    },
    {
        "tieu_de": "Cơ sở dữ liệu quan hệ và SQL cơ bản", "mon_hoc": "Cơ sở dữ liệu",
        "file": "mau_co_so_du_lieu.txt", "nguoi": 1, "gio_truoc": 50,
        "noi_dung": """
Cơ sở dữ liệu quan hệ lưu dữ liệu trong các bảng gồm hàng và cột. Khóa chính là cột hoặc nhóm cột xác định duy nhất mỗi hàng. Khóa ngoại là cột tham chiếu đến khóa chính của bảng khác để tạo mối quan hệ giữa các bảng.

Các câu lệnh SQL cơ bản gồm SELECT để truy vấn, INSERT để thêm dòng, UPDATE để sửa và DELETE để xóa. Mệnh đề WHERE lọc dữ liệu, ORDER BY sắp xếp kết quả, GROUP BY gom nhóm để dùng với các hàm tổng hợp như COUNT, SUM, AVG.

JOIN dùng để kết hợp dữ liệu từ nhiều bảng. INNER JOIN chỉ lấy các dòng khớp ở cả hai bảng, còn LEFT JOIN lấy toàn bộ dòng của bảng bên trái kể cả khi không có dòng khớp.

Chuẩn hóa giúp giảm trùng lặp dữ liệu. Dạng chuẩn 1NF yêu cầu mỗi ô chỉ chứa một giá trị, 2NF loại bỏ phụ thuộc một phần vào khóa, 3NF loại bỏ phụ thuộc bắc cầu.
""",
        "binh_luan": [(2, "Mình thêm ví dụ LEFT JOIN vào buổi thực hành được không?"),
                      (0, "Phần chuẩn hóa 3NF ở cuối rất hay, mình đang ôn thi môn này.")],
    },
    {
        "tieu_de": "Mô hình OSI và TCP/IP", "mon_hoc": "Mạng máy tính",
        "file": "mau_mang_may_tinh.docx", "nguoi": 2, "gio_truoc": 28,
        "noi_dung": """
Mô hình OSI chia quá trình truyền thông mạng thành bảy tầng: vật lý, liên kết dữ liệu, mạng, giao vận, phiên, trình diễn và ứng dụng. Mỗi tầng chỉ làm một nhiệm vụ và giao tiếp với tầng liền kề.

Mô hình TCP/IP thực tế hơn với bốn tầng: truy cập mạng, Internet, giao vận và ứng dụng. Tầng Internet dùng giao thức IP để định địa chỉ và chọn đường đi cho gói tin.

TCP là giao thức giao vận hướng kết nối, đảm bảo dữ liệu đến đủ và đúng thứ tự nhờ cơ chế bắt tay ba bước. UDP không thiết lập kết nối nên nhanh hơn nhưng không đảm bảo độ tin cậy, thường dùng cho video trực tuyến và trò chơi.

Địa chỉ IPv4 gồm 32 bit chia thành bốn nhóm số. Mặt nạ mạng con cho biết phần nào của địa chỉ là địa chỉ mạng và phần nào là địa chỉ máy.
""",
        "binh_luan": [(None, "Bài này có hình minh họa 7 tầng OSI không bạn?")],
    },
    {
        "tieu_de": "Lập trình Python cơ bản", "mon_hoc": "Lập trình Python",
        "file": "mau_python_co_ban.txt", "nguoi": 0, "gio_truoc": 6,
        "noi_dung": """
Python là ngôn ngữ lập trình bậc cao, cú pháp ngắn gọn nên rất phù hợp cho người mới học. Biến trong Python không cần khai báo kiểu, kiểu dữ liệu được xác định khi gán giá trị.

Các kiểu dữ liệu thường dùng gồm int, float, str và bool. List là danh sách có thứ tự và có thể thay đổi, tuple là danh sách không thể thay đổi, dict lưu cặp khóa và giá trị, set lưu các phần tử không trùng nhau.

Cấu trúc điều khiển gồm if, elif, else để rẽ nhánh và for, while để lặp. Hàm được định nghĩa bằng từ khóa def và trả về giá trị bằng return. Khối lệnh trong Python được xác định bằng thụt đầu dòng chứ không dùng dấu ngoặc nhọn.

Môi trường ảo venv giúp mỗi dự án có bộ thư viện riêng, và công cụ pip dùng để cài đặt thư viện.
""",
        "binh_luan": [(1, "Đoạn về venv hữu ích cho người mới lắm."),
                      (2, "Mình sẽ đăng thêm bài về lập trình hướng đối tượng nhé.")],
    },
]


def main():
    khoi_tao_db()
    os.makedirs(THU_MUC, exist_ok=True)
    conn = ket_noi_db()
    c = conn.cursor()

    ma_nguoi = []
    for ho_ten, ten_dn in NGUOI_DUNG:
        row = c.execute("SELECT id FROM nguoi_dung WHERE ten_dang_nhap = ?", (ten_dn,)).fetchone()
        if row:
            ma_nguoi.append(row["id"])
        else:
            c.execute("INSERT INTO nguoi_dung (ho_ten, ten_dang_nhap, mat_khau) VALUES (?, ?, ?)",
                      (ho_ten, ten_dn, generate_password_hash(secrets.token_hex(16))))
            ma_nguoi.append(c.lastrowid)

    them = 0
    for b in BAI_MAU:
        if c.execute("SELECT 1 FROM tai_lieu WHERE tieu_de = ?", (b["tieu_de"],)).fetchone():
            continue  # bài này đã có rồi

        duong_dan = os.path.join(THU_MUC, b["file"])
        if b["file"].endswith(".docx"):
            doc = Document()
            doc.add_heading(b["tieu_de"], 1)
            for doan in b["noi_dung"].strip().split("\n\n"):
                doc.add_paragraph(doan.strip())
            doc.save(duong_dan)
        else:
            with open(duong_dan, "w", encoding="utf-8") as f:
                f.write(b["noi_dung"].strip())

        noi_dung = trich_xuat_noi_dung(duong_dan)
        c.execute(
            "INSERT INTO tai_lieu (nguoi_dung_id, tieu_de, mon_hoc, ten_file_goc, duong_dan, noi_dung_text, ngay_tao) "
            "VALUES (?, ?, ?, ?, ?, ?, datetime('now', ?))",
            (ma_nguoi[b["nguoi"]], b["tieu_de"], b["mon_hoc"], b["file"], duong_dan, noi_dung, f"-{b['gio_truoc']} hours")
        )
        tai_lieu_id = c.lastrowid

        for idx, doan in enumerate(chia_nho_van_ban(noi_dung), start=1):
            c.execute("INSERT INTO doan_van_ban (tai_lieu_id, so_thu_tu, noi_dung) VALUES (?, ?, ?)",
                      (tai_lieu_id, idx, doan))

        for i, (nguoi, noi) in enumerate(b["binh_luan"]):
            nguoi_dung_id = None if nguoi is None else ma_nguoi[nguoi]
            ma_khach = "khach_mau" if nguoi is None else None
            c.execute(
                "INSERT INTO binh_luan (tai_lieu_id, nguoi_dung_id, ma_khach, noi_dung, ngay_tao) "
                "VALUES (?, ?, ?, ?, datetime('now', ?))",
                (tai_lieu_id, nguoi_dung_id, ma_khach, noi, f"-{max(b['gio_truoc'] - 1 - i, 0)} hours")
            )
        them += 1

    conn.commit()
    conn.close()
    print(f"Đã thêm {them} bài mẫu." if them else "Các bài mẫu đã có sẵn, không thêm nữa.")


if __name__ == "__main__":
    main()