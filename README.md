# research-tools

Bộ công cụ hỗ trợ nghiên cứu và viết luận văn thạc sĩ, đóng gói thành plugin Claude Code `cong-cu-luan-van`. Dùng được cả khi không có Claude: mọi công cụ là script Python chạy bằng dòng lệnh.

## Thông tin repo

| Mục | Nội dung |
|---|---|
| Plugin | `cong-cu-luan-van` v1.0.0 |
| Marketplace cục bộ | `cong-cu-luan-van-local` (`.claude-plugin/marketplace.json`) |
| Ngôn ngữ | Python ≥ 3.10, LaTeX (XeLaTeX/Tectonic) |
| Hệ điều hành đã thử | Windows 11, Python 3.13 |
| Ngôn ngữ nội dung | Tiếng Việt |

### Cấu trúc

```
research-tools/
├── .claude-plugin/marketplace.json     # khai báo marketplace để cài bằng /plugin
└── cong-cu-luan-van/                   # plugin
    ├── .claude-plugin/plugin.json
    ├── .mcp.json                       # server MCP tim-tai-lieu
    ├── cai_dat.bat                     # cài thư viện + đăng ký MCP cho Claude Desktop
    ├── requirements.txt
    ├── tim_tai_lieu/                   # tìm tài liệu: OpenAlex, Google Scholar -> CSV + BibTeX
    │   ├── tim_tai_lieu.py
    │   ├── google_scholar_server.py    # server MCP
    │   ├── google_scholar_web_search.py
    │   └── test_tim_tai_lieu.py
    ├── chuyen_de/                      # dựng chuyên đề luận văn
    │   ├── khung.tex                   # mẫu ĐATN 2019 ĐHBK Hà Nội
    │   ├── dung_tex.py                 # nội dung -> LaTeX
    │   ├── dung_md.py                  # nội dung -> Markdown
    │   ├── kiem_trich_dan.py           # đối chiếu số liệu có trích dẫn với nguồn
    │   └── mau/noi_dung.py             # file nội dung mẫu
    ├── skills/                         # skill cho Claude
    │   ├── tim-tai-lieu/
    │   ├── dung-chuyen-de/
    │   ├── quy-uoc-viet-luan-van/
    │   └── academic-* , deep-research, sr-screener   # academic-research-skills (CC BY-NC 4.0)
    └── agents/screening_reviewer_agent.md
```

### Tính năng

- **Tìm tài liệu:** OpenAlex (mặc định, API miễn phí, tìm trong tiêu đề + tóm tắt) hoặc Google Scholar; lọc năm, tác giả; sắp theo độ liên quan hoặc số trích dẫn; xuất CSV mở thẳng bằng Excel và BibTeX nhập Zotero; có link toàn văn mở.
- **Server MCP `tim-tai-lieu`:** cho Claude tự tìm (`search_openalex`, `search_google_scholar_*`, `get_author_info`).
- **Dựng chuyên đề:** một file `noi_dung.py` là nguồn duy nhất → PDF theo mẫu ĐATN 2019 ĐHBK Hà Nội, bản Markdown cùng số trích dẫn, phụ lục bảng phản biện từng mục; trích dẫn IEEE đánh số theo thứ tự xuất hiện; bảng tự giữ trọn trang.
- **Kiểm trích dẫn:** tìm từng con số của câu có trích dẫn trong toàn văn (PDF) hoặc tóm tắt (CSV, OpenAlex), xuất CSV để đọc lại những câu không khớp.
- **Skill phản biện và viết bài:** mô phỏng hội đồng phản biện 5 thành viên, viết bài theo pipeline học thuật, nghiên cứu sâu, sàng lọc tài liệu cho tổng quan hệ thống.

## Cài đặt

### 1. Thư viện và công cụ ngoài

```powershell
git clone https://github.com/vietle-digitwin/research-tools.git
cd research-tools\cong-cu-luan-van
.\cai_dat.bat
```

`cai_dat.bat` cài thư viện trong `requirements.txt`, đăng ký server MCP `tim-tai-lieu` vào Claude Desktop (backup `claude_desktop_config.json.bak`) và chạy test offline. Chỉ cần thư viện thì chạy `python -m pip install -r requirements.txt`.

Dựng PDF cần [Tectonic](https://tectonic-typesetting.github.io) hoặc MiKTeX/TeX Live có XeLaTeX.

### 2. Cài plugin vào Claude Code

Trong ô chat Claude Code:

```
/plugin marketplace add "D:\đường\dẫn\research-tools"
/plugin install cong-cu-luan-van@cong-cu-luan-van-local
```

Cách thay thế: chép các thư mục trong `cong-cu-luan-van/skills/` vào `%USERPROFILE%\.claude\skills\`.

## Hướng dẫn sử dụng

Các lệnh dưới chạy trong `cong-cu-luan-van/`. Để in tiếng Việt ra console Windows: `$env:PYTHONIOENCODING="utf-8"`.

### Tìm tài liệu

```powershell
python tim_tai_lieu\tim_tai_lieu.py "tool wear monitoring milling" -n 50 --nam 2020-2026 --sap-xep trich-dan
python tim_tai_lieu\tim_tai_lieu.py "polyoxymethylene machining" --tac-gia "Kobayashi" --thu-muc D:\du_an\ket_qua
python tim_tai_lieu\tim_tai_lieu.py "POM milling" --nguon scholar
```

| Tham số | Ý nghĩa |
|---|---|
| `tu_khoa` | từ khóa, nên dùng tiếng Anh, ít từ và cụ thể |
| `-n` | số kết quả: OpenAlex 1–200, Scholar tối đa 10 |
| `--nam 2020-2026` | khoảng năm |
| `--tac-gia` | lọc tác giả |
| `--nguon openalex\|scholar` | nguồn, mặc định OpenAlex |
| `--sap-xep lien-quan\|trich-dan` | thứ tự (trích dẫn: chỉ OpenAlex) |
| `--thu-muc` | nơi lưu CSV + .bib, mặc định `./ket_qua_tim_kiem` |

Hết lượt OpenAlex (lỗi 429): đặt biến môi trường `OPENALEX_API_KEY` (key miễn phí tại openalex.org). Scholar bị CAPTCHA: đợi vài phút hoặc mở scholar.google.com trên trình duyệt.

Kiểm tra offline: `python tim_tai_lieu\test_tim_tai_lieu.py` → `OK`.

### Dựng chuyên đề

1. Chép `chuyen_de\mau\noi_dung.py` vào thư mục dự án và điền nội dung:
   - `INFO`: thông tin bìa (trường, học viên, GVHD, NCM, khoa, thời gian, nhiệm vụ).
   - `TITLE`, `CHAPTER`, `CHUONG_SO`, `TOMTAT`, `KETLUAN`.
   - `BIB`: `khóa -> mục tài liệu định dạng IEEE`.
   - `S`: các mục `(tiêu đề, [đoạn], {phản biện}, [mã bảng])`; tiêu đề bắt đầu bằng `§ ` là mục cấp 3.
   - `TABLES`: `mã -> (tiêu đề cột, các dòng, colspec, chú thích, cỡ chữ)`.
2. Cú pháp trong chuỗi: `[@Khoa]` trích tài liệu; `@tab:ma@` tham chiếu bảng; `"..."` ngoặc kép; `[n]` trích từ danh mục Word nếu khai báo `DOCX_TLTK`.
3. Dựng:

```powershell
python chuyen_de\dung_tex.py D:\du_an\noi_dung.py     # -> main.tex, phu_luc_phan_bien.tex
python chuyen_de\dung_md.py  D:\du_an\noi_dung.py     # -> Chuyen_de.md, Phu_luc_Mo_hinh_phan_bien.md
tectonic -X compile D:\du_an\main.tex
tectonic -X compile D:\du_an\phu_luc_phan_bien.tex
```

- Chỉ sửa `noi_dung*.py`; các file `.tex`, `.md`, `.pdf` sinh ra bị ghi đè mỗi lần dựng.
- Bản nháp song song: lưu thành `noi_dung_draft02.py` → ra `main_draft02.tex`, `Chuyen_de_draft02.md`.
- Muốn đổi định dạng bìa: chép `khung.tex` vào cạnh file nội dung và sửa; bản cạnh file nội dung được ưu tiên.
- Bảng dài bị tách một dòng lẻ sang trang sau: thêm mã bảng vào `GIU_TRON`.

### Kiểm trích dẫn

```powershell
python chuyen_de\kiem_trich_dan.py D:\du_an\noi_dung.py --toan-van D:\du_an\toan_van --ket-qua D:\du_an\ket_qua
```

PDF toàn văn đặt tên `<Khoa>.pdf`. Kết quả `kiem_trich_dan.csv`: cột `nguon_doc` (toàn văn / tóm tắt / không lấy được), `so_khop` rỗng nghĩa là phải đọc tay nguồn.

### Dùng với Claude

Sau khi cài plugin, nói bằng tiếng Việt:

- "Tìm 30 bài về built-up edge khi phay nhựa nhiệt dẻo từ 2015, sắp theo trích dẫn."
- "Tạo chuyên đề mới từ mẫu", "dựng lại chuyên đề", "lưu một bản draft".
- "Kiểm số liệu có trích dẫn trong chuyên đề."
- `/academic-paper-reviewer` để phản biện bản thảo (chỉ xuất báo cáo Markdown, không sửa bản thảo).

## Giấy phép và nguồn

- `tim_tai_lieu/google_scholar_*.py` dựa trên [Google-Scholar-MCP-Server](https://github.com/JackKuo666/Google-Scholar-MCP-Server) (MIT), đã chỉnh sửa và thêm OpenAlex.
- `skills/academic-paper`, `academic-paper-reviewer`, `academic-pipeline`, `deep-research`, `sr-screener` và `agents/screening_reviewer_agent.md`: [academic-research-skills](https://github.com/Imbad0202/academic-research-skills) © 2026 Cheng-I Wu, **CC BY-NC 4.0** (`cong-cu-luan-van/LICENSE-academic-research-skills.txt`): ghi nguồn, không dùng thương mại. Bản này thiếu thư mục `scripts/`, `shared/` của repo gốc nên các script kiểm tra của skill không chạy.
- Mẫu `khung.tex` theo Mẫu ĐATN 2019 của Đại học Bách khoa Hà Nội.
