"""Kiểm tra offline (không cần mạng): python test_tim_tai_lieu.py"""
from tim_tai_lieu import openalex_row, parse_gs_a, scholar_row, to_bibtex

# Scholar: dấu cách không ngắt trước " - ", nhãn [HTML][HTML]
r = scholar_row({"Title": "[HTML][HTML] Tool wear monitoring: a review",
                 "Authors": "R Munaro, A Attanasio\xa0- Journal of Manufacturing and\xa0…, 2023 - mdpi.com",
                 "Abstract": "… key advances \nin tool wear …", "URL": "https://x"})
assert r["Tieu_de"] == "Tool wear monitoring: a review", r
assert (r["Tac_gia"], r["Noi_dang"], r["Nam"]) == ("R Munaro, A Attanasio", "Journal of Manufacturing and", "2023"), r
assert r["Tom_tat"] == "… key advances in tool wear …"
assert parse_gs_a("Chỉ tên tác giả") == ("Chỉ tên tác giả", "", "")

# OpenAlex: ghép tóm tắt từ inverted index, bỏ tiền tố DOI, chịu được trường rỗng
o = openalex_row({"id": "https://openalex.org/W1", "title": "Spindle thermal error", "doi": "https://doi.org/10.1/abc",
                  "publication_year": 2022, "cited_by_count": 55,
                  "authorships": [{"author": {"display_name": "Yusuf Altıntaş"}}, {"author": {"display_name": "B Lee"}}],
                  "primary_location": {"source": {"display_name": "CIRP Annals"}},
                  "abstract_inverted_index": {"error": [1], "Thermal": [0], "matters": [2]},
                  "open_access": {"is_oa": True, "oa_url": "https://x.org/a.pdf"}})
assert o["Tom_tat"] == "Thermal error matters" and o["DOI"] == "10.1/abc" and o["Nam"] == "2022", o
assert o["Toan_van"] == "https://x.org/a.pdf" and r["Toan_van"] == ""
bare = openalex_row({"id": "https://openalex.org/W2", "title": None, "doi": None, "publication_year": None,
                     "authorships": [], "primary_location": None, "abstract_inverted_index": None})
assert bare["URL"] == "https://openalex.org/W2" and bare["Noi_dang"] == "" and bare["Tom_tat"] == "", bare
assert bare["Toan_van"] == ""  # thiếu trường open_access

# BibTeX: khóa ASCII, khóa trùng thì thêm hậu tố, có DOI khi có
bib = to_bibtex([o, o, r])
assert "@article{altintas2022spindle," in bib and "@article{altintas2022spindlea," in bib, bib
assert "author = {Yusuf Altıntaş and B Lee}" in bib and "doi = {10.1/abc}" in bib
assert bib.count("doi =") == 2  # bài Scholar không có DOI
assert "@article{dang2024tool," in to_bibtex([dict(r, Tac_gia="Văn Đặng", Nam="2024")])
print("OK")
