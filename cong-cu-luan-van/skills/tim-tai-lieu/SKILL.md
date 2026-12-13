---
name: tim-tai-lieu
description: Tìm tài liệu khoa học bằng OpenAlex (mặc định) hoặc Google Scholar, lọc theo năm, tác giả, sắp theo trích dẫn; xuất CSV (Excel) và BibTeX (Zotero). Dùng khi người dùng cần tìm bài báo, lập danh mục tài liệu tham khảo, tra DOI/tóm tắt, tìm toàn văn mở, hoặc nói "tìm tài liệu", "tra cứu", "literature search".
---

# Tìm tài liệu khoa học

Hai cách dùng, cùng một lõi `tim_tai_lieu/tim_tai_lieu.py` trong plugin.

## 1. Qua công cụ MCP `tim-tai-lieu` (Claude tự gọi)

- `search_openalex(query, year_from, year_to, author, num_results, sort_by_citations)`: nên dùng trước. API chính thức, miễn phí, tìm trong tiêu đề và tóm tắt. Mọi từ khóa đều phải xuất hiện, nên dùng ít từ, cụ thể, tiếng Anh.
- `search_google_scholar_key_words`, `search_google_scholar_advanced`: tối đa 10 kết quả, tác giả bị rút gọn, không có DOI, dễ bị CAPTCHA/429. Chỉ dùng khi OpenAlex thiếu.
- `get_author_info(author_name)`: hồ sơ tác giả trên Google Scholar.

Kết quả có cột `Toan_van` (link PDF mở); đọc toàn văn khi cần kiểm số liệu.

## 2. Chạy dòng lệnh (người dùng muốn file CSV + .bib)

```powershell
python "<plugin>/tim_tai_lieu/tim_tai_lieu.py" "tool wear monitoring milling" -n 50 --nam 2020-2026 --sap-xep trich-dan
python "<plugin>/tim_tai_lieu/tim_tai_lieu.py" "POM milling" --nguon scholar --thu-muc ket_qua_tim_kiem
```

- `-n` 1–200 (Scholar tối đa 10); `--tac-gia`; `--sap-xep lien-quan|trich-dan` (chỉ OpenAlex).
- Ghi `<thời gian>_<nguồn>_<từ khóa>.csv` (utf-8-sig, mở thẳng bằng Excel) và `.bib` vào `--thu-muc` (mặc định `./ket_qua_tim_kiem`).
- Lỗi 429 với OpenAlex: hết lượt miễn phí; đặt biến môi trường `OPENALEX_API_KEY`.
- Trên console Windows đặt `PYTHONIOENCODING=utf-8` để in tiếng Việt.
- Kiểm tra offline: `python tim_tai_lieu/test_tim_tai_lieu.py` in `OK`.

## Nguyên tắc

- Chỉ dùng bằng chứng khoa học (bài báo, sách, tiêu chuẩn, tài liệu kỹ thuật của hãng); không dẫn diễn đàn.
- Không bịa tài liệu: mọi mục đưa vào danh mục phải có trong kết quả tra cứu hoặc do người dùng cung cấp; ghi DOI khi có.
- Báo rõ nguồn đọc được là toàn văn hay chỉ tóm tắt khi trích số liệu.
