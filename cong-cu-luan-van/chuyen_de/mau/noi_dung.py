# File nội dung mẫu – NGUỒN DUY NHẤT của chuyên đề. Không sửa tay main.tex / .md sinh ra.
# Dựng:  python ../dung_tex.py noi_dung.py   ->  main.tex, phu_luc_phan_bien.tex
#        python ../dung_md.py  noi_dung.py   ->  Chuyen_de.md, Phu_luc_Mo_hinh_phan_bien.md
#        tectonic -X compile main.tex        (hoặc xelatex main.tex hai lần)
# Bản nháp song song: chép thành noi_dung_draft02.py rồi dựng file đó -> main_draft02.tex ...
#
# Cú pháp trong mọi chuỗi:
#   [@Khoa]       trích tài liệu Khoa trong BIB (đánh số lại theo thứ tự xuất hiện, kiểu IEEE)
#   [n]           trích tài liệu số n trong file Word DOCX_TLTK (tùy chọn; mỗi đoạn dạng "[n] Tác giả, ...")
#   @tab:ma@      tham chiếu "Bảng x.y" của bảng có mã ma
#   "..."         ngoặc kép
#   \\  (tức "\\\\" trong mã Python) xuống dòng trong TITLE

CHUONG_SO = 1  # số chương: mục được đánh 1.1, 1.2 ...

INFO = {  # thông tin bìa và trang đề tài
    "TRUONG": "ĐẠI HỌC BÁCH KHOA HÀ NỘI",
    "LOAI": "LUẬN VĂN THẠC SĨ",
    "CHUYENDE": "CHUYÊN ĐỀ 1: TỔNG QUAN",
    "MOTA_CHUYENDE": "Chuyên đề 1 – Tổng quan tài liệu và định hướng nghiên cứu",
    "HOCVIEN": "Nguyễn Văn A",
    "EMAIL": "",  # để trống thì không in
    "CHUYENNGANH": "Kỹ thuật Cơ điện tử",
    "GVHD": "PGS.TS. Trần Văn B",
    "NCM": "Tên nhóm chuyên môn",
    "KHOA": "Tên khoa",
    "TRUONG_DV": "Tên trường thành viên",
    "THOIGIAN": "HÀ NỘI, 01/2027",
    "NHIEMVU": "Tổng quan các nghiên cứu về ...; xác định khoảng trống nghiên cứu và đề xuất lộ trình nghiên cứu.",
}

TITLE = "Tên đề tài dòng một\\\\dòng hai"
CHAPTER = "Tổng quan về vấn đề nghiên cứu"
THUAT_NGU_TITLE = "Phụ lục thuật ngữ"
# DOCX_TLTK = "Danh_muc.docx"  # tùy chọn: đường dẫn tương đối tới file Word chứa danh mục [n]

BIB = {  # khóa -> mục tài liệu tham khảo đã định dạng IEEE (ghi "doi:..." ở cuối nếu có)
    "Smith2020": 'J. Smith and K. Lee, "An example paper on tool condition monitoring," '
                 'Journal of Examples, vol. 1, no. 2, pp. 3–14, 2020, doi:10.1000/example.2020.',
    "Tran2023": 'T. Tran, "Một ví dụ tài liệu tiếng Việt," Tạp chí Ví dụ, số 5, tr. 10–20, 2023.',
}

# S: danh sách mục. Mỗi mục = (tiêu đề, [đoạn văn], {phản biện}, [mã bảng chèn sau đoạn cuối]).
# Tiêu đề bắt đầu bằng "§ " là mục cấp 3 (1.2.1) của mục cấp 2 đứng trước.
# {phản biện}: các cặp "nhãn": "nội dung", in ra phụ lục riêng; để {} nếu mục không cần.
S = [
    ("Đặt vấn đề",
     ["Đoạn mở đầu nêu bối cảnh và lý do chọn đề tài [@Smith2020].",
      "Đoạn thứ hai dẫn tới vấn đề cụ thể; số liệu chính được tóm tắt trong Bảng @tab:vidu@ [@Tran2023]."],
     {"Luận điểm của mục": "Vấn đề có thật và đáng nghiên cứu.",
      "Điểm mạnh": "Có số liệu dẫn nguồn.",
      "Câu hỏi hội đồng có thể đặt ra": "Vì sao không chọn vật liệu khác?",
      "Điểm yếu, rủi ro": "Mới có một nguồn cho số liệu chính.",
      "Cách trả lời hoặc khắc phục": "Bổ sung nguồn thứ hai [@Smith2020]."},
     ["vidu"]),
    ("Các hướng nghiên cứu hiện có", ["Đoạn giới thiệu chung của mục cấp 2."], {}, []),
    ("§ Hướng thứ nhất", ["Nội dung mục cấp 3 [@Smith2020]."], {}, []),
]

# TABLES: mã -> (tiêu đề cột, các dòng, colspec xltabular, chú thích, cỡ chữ).
# Dòng chỉ có ô đầu khác rỗng là dòng nhóm. Bảng "thuatngu" (nếu có) in sau Kết luận.
TABLES = {
    "vidu": (["Thông số", "Giá trị", "Nguồn"],
             [["Nhóm A", "", ""],
              ["Thông số 1", "0,29 W/(m·K)", "[@Smith2020]"],
              ["Thông số 2", "165 °C", "[@Tran2023]"]],
             "|p{4cm}|X|p{2.5cm}|", "Ví dụ bảng số liệu", "\\small"),
    "thuatngu": (["Thuật ngữ", "Giải thích"],
                 [["BUE", "Built-up edge – lẹo dao"]],
                 "|p{3cm}|X|", "Thuật ngữ và chữ viết tắt", "\\small"),
}
GIU_TRON = set()  # mã bảng dài nhưng vừa một trang, buộc giữ trọn

KETLUAN = ["Đoạn kết luận thứ nhất.", "Đoạn kết luận thứ hai."]
TOMTAT = "Tóm tắt nội dung chuyên đề trong một đoạn."
