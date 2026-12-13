---
name: dung-chuyen-de
description: Dựng chuyên đề / chương luận văn thạc sĩ từ một file nội dung Python thành LaTeX, PDF (mẫu ĐATN 2019 ĐHBK Hà Nội, XeLaTeX) và Markdown, kèm phụ lục bảng phản biện và kiểm trích dẫn số liệu. Dùng khi người dùng muốn tạo chuyên đề mới, sửa nội dung chuyên đề, dựng lại PDF, lưu bản nháp draft, hoặc kiểm số liệu có trích dẫn.
---

# Dựng chuyên đề luận văn

Công cụ nằm trong `chuyen_de/` của plugin:

| File | Việc |
|---|---|
| `mau/noi_dung.py` | file nội dung mẫu, có chú thích đủ cú pháp |
| `khung.tex` | mẫu ĐATN 2019 ĐHBK Hà Nội (XeLaTeX, polyglossia, xltabular) |
| `dung_tex.py` | `noi_dung*.py` → `main*.tex`, `phu_luc_phan_bien*.tex` |
| `dung_md.py` | `noi_dung*.py` → `Chuyen_de*.md`, `Phu_luc_Mo_hinh_phan_bien*.md` |
| `kiem_trich_dan.py` | đối chiếu số trong câu có trích dẫn với toàn văn/tóm tắt → `kiem_trich_dan.csv` |

## Bắt đầu chuyên đề mới

1. Chép `mau/noi_dung.py` vào thư mục dự án của người dùng; điền `INFO`, `TITLE`, `CHAPTER`, `BIB`, `S`, `TABLES`, `KETLUAN`, `TOMTAT`.
2. Muốn sửa bìa/định dạng riêng thì chép thêm `khung.tex` vào cùng thư mục; `dung_tex.py` ưu tiên `khung.tex` cạnh file nội dung.
3. Dựng:

```powershell
python "<plugin>/chuyen_de/dung_tex.py" noi_dung.py
python "<plugin>/chuyen_de/dung_md.py" noi_dung.py
tectonic -X compile main.tex        # hoặc: xelatex main.tex (chạy 2 lần)
tectonic -X compile phu_luc_phan_bien.tex
```

## Quy tắc bắt buộc

- **`noi_dung*.py` là nguồn duy nhất.** Không sửa tay `main.tex`, `.md` hay PDF sinh ra: chúng bị ghi đè.
- Cú pháp: `[@Khoa]` (BIB), `[n]` (danh mục Word `DOCX_TLTK`, tùy chọn), `@tab:ma@` (tham chiếu bảng), `"..."` (ngoặc kép). Trích dẫn được đánh số lại theo thứ tự xuất hiện đầu tiên (IEEE), giống nhau ở PDF và MD.
- Mục: tiêu đề bắt đầu bằng `§ ` là mục cấp 3. Phản biện `{}` thì mục không có bảng trong phụ lục.
- Bảng dài bị tách lẻ một dòng sang trang sau: thêm mã bảng vào `GIU_TRON`. Không chèn `\noalign{\nopagebreak}` giữa các dòng xltabular (lỗi "Misplaced \noalign").
- **Bản nháp:** khi viết lại hoặc thêm luận điểm lớn, chép thành `noi_dung_draft0N.py` rồi dựng file đó (ra `main_draft0N.tex` …); chỉ ghi đè bản chính hoặc chép vào thư mục `draft_0N/` khi người dùng đồng ý.
- Tectonic in cảnh báo ra stderr; trong PowerShell dùng `2>$null` rồi kiểm tra file PDF có được tạo không. File PDF đang mở trong Foxit sẽ bị khóa: nhờ người dùng đóng, không tự tắt Foxit.
- Sau khi dựng: xem trang PDF có bảng hoặc nội dung mới (render ảnh trang) trước khi báo xong.

## Kiểm trích dẫn

```powershell
python "<plugin>/chuyen_de/kiem_trich_dan.py" noi_dung.py --toan-van toan_van --ket-qua ket_qua_tim_kiem
```

PDF toàn văn đặt tên `<Khoa>.pdf` hoặc `NNN_*.pdf` (cho `[n]`). Dòng nào `so_khop` rỗng thì phải đọc tay nguồn; cột `nguon_doc` cho biết đã đọc toàn văn hay chỉ tóm tắt.
