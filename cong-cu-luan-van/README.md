# Công cụ luận văn: tìm tài liệu và viết chuyên đề

Plugin Claude Code (dùng được cả không cần Claude) gồm:

| Thành phần | Thư mục | Dùng để |
|---|---|---|
| Tìm tài liệu | `tim_tai_lieu/` | OpenAlex / Google Scholar → CSV (Excel) + BibTeX (Zotero); server MCP `tim-tai-lieu` |
| Dựng chuyên đề | `chuyen_de/` | file nội dung Python → LaTeX/PDF (mẫu ĐATN 2019 ĐHBK Hà Nội) + Markdown + phụ lục phản biện; kiểm trích dẫn |
| Skill riêng | `skills/tim-tai-lieu`, `skills/dung-chuyen-de`, `skills/quy-uoc-viet-luan-van` | hướng dẫn Claude dùng các công cụ trên và giữ quy ước viết |
| Skill phản biện, viết bài | `skills/academic-*`, `skills/deep-research`, `skills/sr-screener`, `agents/` | bộ academic-research-skills của Cheng-I Wu (xem phần Giấy phép) |

## Yêu cầu

- Windows, Python ≥ 3.10 (đã thử với 3.13).
- Dựng PDF: [Tectonic](https://tectonic-typesetting.github.io) hoặc MiKTeX/TeX Live có XeLaTeX. Phông Times New Roman (không có thì dùng TeX Gyre Termes).

## Cài đặt

1. Giải nén, chạy `cong-cu-luan-van\cai_dat.bat`: cài thư viện Python, đăng ký server MCP `tim-tai-lieu` vào Claude Desktop (có backup `.bak`), chạy test offline.
   Trên máy đã có server `google-scholar` cũ trỏ vào cùng công cụ thì bỏ bước đăng ký, hoặc xóa mục cũ trong `claude_desktop_config.json` để không bị trùng.
2. Claude Code: trong ô chat gõ

   ```
   /plugin marketplace add "<đường dẫn tới thư mục chứa .claude-plugin/marketplace.json>"
   /plugin install cong-cu-luan-van@cong-cu-luan-van-local
   ```

   Plugin nạp skill, agent và server MCP (lệnh `python` phải có trong PATH).
   Không dùng được `/plugin` thì chép các thư mục trong `skills/` vào `%USERPROFILE%\.claude\skills\` (dùng cho mọi dự án) hoặc `<dự án>\.claude\skills\`.

## Dùng nhanh

```powershell
# Tìm tài liệu -> ./ket_qua_tim_kiem/*.csv, *.bib
python tim_tai_lieu\tim_tai_lieu.py "tool wear monitoring milling" -n 50 --nam 2020-2026 --sap-xep trich-dan

# Chuyên đề mới: chép chuyen_de\mau\noi_dung.py vào thư mục dự án, sửa, rồi dựng
python chuyen_de\dung_tex.py D:\du_an\noi_dung.py
python chuyen_de\dung_md.py  D:\du_an\noi_dung.py
tectonic -X compile D:\du_an\main.tex

# Kiểm số liệu có trích dẫn
python chuyen_de\kiem_trich_dan.py D:\du_an\noi_dung.py --toan-van D:\du_an\toan_van --ket-qua ket_qua_tim_kiem
```

In tiếng Việt ra console: `$env:PYTHONIOENCODING="utf-8"`. Biến tùy chọn `OPENALEX_API_KEY` tăng hạn mức OpenAlex.

Trong Claude chỉ cần nói: "tìm tài liệu về …", "dựng lại chuyên đề", "lưu bản draft", "phản biện chuyên đề" (`/academic-paper-reviewer`).

## Khác với bản đang dùng trong thư mục luận văn

- `dung_tex.py`/`dung_md.py` thay `tex1.py`/`md1.py`: nhận đường dẫn file nội dung; thông tin bìa lấy từ `INFO` thay vì sửa `khung.tex`; danh mục Word `[n]` là tùy chọn (`DOCX_TLTK`); `BIB` (tên cũ `BIB_M2` vẫn đọc được); `CHUONG_SO` cho chương khác 1.
- Sửa lỗi thứ tự trích dẫn: `[n]` và `[@Khoa]` được đánh số trong cùng một lượt, đúng thứ tự xuất hiện (IEEE). Đã thử trên nội dung draft_04: thân bài giống hệt, chỉ khác số thứ tự tài liệu.
- Bỏ khoảng trắng kép trước "Bảng ~\ref".

## Giấy phép

- `tim_tai_lieu/google_scholar_*.py` dựa trên [Google-Scholar-MCP-Server](https://github.com/JackKuo666/Google-Scholar-MCP-Server) (giấy phép MIT), đã chỉnh sửa và thêm OpenAlex; phần còn lại là công cụ riêng.
- Các skill `academic-paper`, `academic-paper-reviewer`, `academic-pipeline`, `deep-research`, `sr-screener` và `agents/screening_reviewer_agent.md` thuộc [academic-research-skills](https://github.com/Imbad0202/academic-research-skills), © 2026 Cheng-I Wu, giấy phép **CC BY-NC 4.0** (`LICENSE-academic-research-skills.txt`): được dùng, chia sẻ, chỉnh sửa với điều kiện ghi nguồn và **không dùng vào mục đích thương mại**. Bản chép này thiếu thư mục `scripts/`, `shared/` của repo gốc nên các script kiểm tra tự động của skill không chạy được.
