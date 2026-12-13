"""Tìm tài liệu khoa học (OpenAlex hoặc Google Scholar), xuất CSV + BibTeX vào ./ket_qua_tim_kiem/ (đổi bằng --thu-muc).

Ví dụ:
  python tim_tai_lieu.py "tool wear monitoring edge AI" -n 50
  python tim_tai_lieu.py "spindle thermal" --nam 2018-2026 --tac-gia "Altintas" --sap-xep trich-dan
  python tim_tai_lieu.py "POM milling tool wear" --nguon scholar

OpenAlex không cần key (~100 lượt/ngày cho mỗi IP). Có key miễn phí (https://openalex.org/settings/api)
thì đặt biến môi trường OPENALEX_API_KEY để được nhiều lượt hơn.
"""
import argparse, csv, os, re, sys, unicodedata
from datetime import datetime
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # google_scholar_web_search.py nằm cùng thư mục
from google_scholar_web_search import advanced_google_scholar_search  # noqa: E402

OPENALEX_FIELDS = "id,title,doi,publication_year,cited_by_count,authorships,primary_location,abstract_inverted_index,open_access"


def parse_gs_a(line):
    """'A Tác, B Giả - Tạp chí, 2021 - nxb' -> (tác giả, nơi đăng, năm)."""
    # shortcut: dòng gs_a của Google Scholar bị rút gọn ("…"), đủ để lọc; cần BibTeX chuẩn thì dùng nguồn OpenAlex
    parts = [p.strip() for p in line.replace("\xa0", " ").split(" - ")]  # Scholar dùng dấu cách không ngắt trước " - "
    authors = parts[0] if parts else ""
    venue = parts[1] if len(parts) > 1 else ""
    m = re.search(r"\b(19|20)\d{2}\b", venue)
    year = m.group(0) if m else ""
    venue = re.sub(r",?\s*\b(19|20)\d{2}\b", "", venue).strip(" ,…")
    return authors, venue, year


def scholar_row(r):
    authors, venue, year = parse_gs_a(r["Authors"])
    title = re.sub(r"^(\[[A-Z]+\]\s*)+", "", r["Title"]).strip()  # bỏ nhãn [PDF]/[HTML][HTML]/[BOOK]
    return {"Tieu_de": title, "Tac_gia": authors, "Noi_dang": venue, "Nam": year, "Trich_dan": "", "DOI": "",
            "Tom_tat": " ".join(r["Abstract"].split()), "URL": r["URL"], "Toan_van": ""}


def openalex_row(w):
    # OpenAlex lưu tóm tắt dạng {từ: [vị trí, ...]} -> ghép lại theo vị trí
    words = sorted((i, word) for word, pos in (w.get("abstract_inverted_index") or {}).items() for i in pos)
    source = (w.get("primary_location") or {}).get("source") or {}
    return {"Tieu_de": w.get("title") or "",
            "Tac_gia": ", ".join(a["author"].get("display_name") or "" for a in w.get("authorships") or []),
            "Noi_dang": source.get("display_name") or "",
            "Nam": str(w.get("publication_year") or ""),
            "Trich_dan": w.get("cited_by_count", 0),
            "DOI": (w.get("doi") or "").removeprefix("https://doi.org/"),
            "Tom_tat": " ".join(word for _, word in words),
            "URL": w.get("doi") or w["id"],
            "Toan_van": (w.get("open_access") or {}).get("oa_url") or ""}  # link PDF/trang đọc miễn phí, rỗng nếu bài đóng


def tim_openalex(query, author, years, n, by_cites):
    # tìm trong tiêu đề + tóm tắt; tham số "search" tìm cả toàn văn nên kéo vào nhiều bài lạc đề
    filters = [f"title_and_abstract.search:{query.replace(',', ' ')}"]  # dấu phẩy là ký tự ngăn cách bộ lọc
    if years:
        filters.append(f"publication_year:{years[0]}-{years[1]}")
    if author:
        filters.append(f"raw_author_name.search:{author.replace(',', ' ')}")
    params = {"filter": ",".join(filters), "per_page": n, "select": OPENALEX_FIELDS,
              "sort": "cited_by_count:desc" if by_cites else "relevance_score:desc"}
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    r = requests.get("https://api.openalex.org/works", params=params, timeout=30)
    r.raise_for_status()
    return [openalex_row(w) for w in r.json()["results"]]


def bib_key(authors, year, title):
    first = authors.split(",")[0].split()[-1] if authors.strip() else "anon"
    word = (re.findall(r"[A-Za-z]{4,}", title) or ["paper"])[0]
    key = f"{first}{year}{word}".lower().translate(str.maketrans("đıłø", "dilo"))  # NFKD không tách được các chữ này
    return unicodedata.normalize("NFKD", key).encode("ascii", "ignore").decode()


def to_bibtex(rows):
    out, seen = [], set()
    for r in rows:
        key = bib_key(r["Tac_gia"], r["Nam"], r["Tieu_de"])
        while key in seen:
            key += "a"
        seen.add(key)
        authors = " and ".join(a.strip() for a in r["Tac_gia"].replace("…", "").split(",") if a.strip())
        doi = f"  doi = {{{r['DOI']}}},\n" if r["DOI"] else ""
        out.append(
            f"@article{{{key},\n  title = {{{r['Tieu_de']}}},\n  author = {{{authors}}},\n"
            f"  journal = {{{r['Noi_dang']}}},\n  year = {{{r['Nam']}}},\n{doi}  url = {{{r['URL']}}}\n}}\n"
        )
    return "\n".join(out)


def main():
    sys.stdout.reconfigure(errors="replace")  # console Windows (cp1252) không in được mọi ký tự trong tên tác giả
    ap = argparse.ArgumentParser(description="Tìm tài liệu khoa học, xuất CSV + BibTeX")
    ap.add_argument("tu_khoa", help="Từ khóa tìm kiếm (nên dùng tiếng Anh)")
    ap.add_argument("-n", type=int, default=25, help="Số kết quả: OpenAlex tối đa 200, Scholar tối đa 10")
    ap.add_argument("--nam", help="Khoảng năm, ví dụ 2020-2026")
    ap.add_argument("--tac-gia", help="Lọc theo tác giả")
    ap.add_argument("--nguon", choices=["openalex", "scholar"], default="openalex")
    ap.add_argument("--sap-xep", choices=["lien-quan", "trich-dan"], default="lien-quan",
                    help="trich-dan: bài được trích dẫn nhiều nhất trước (chỉ OpenAlex)")
    ap.add_argument("--thu-muc", default="ket_qua_tim_kiem", help="Thư mục lưu CSV + BibTeX (mặc định ./ket_qua_tim_kiem)")
    a = ap.parse_args()

    if not 1 <= a.n <= 200:
        ap.error("-n phải từ 1 đến 200")
    if a.nguon == "scholar" and a.sap_xep == "trich-dan":
        ap.error("--sap-xep trich-dan chỉ dùng với --nguon openalex")
    years = None
    if a.nam:
        m = re.fullmatch(r"(\d{4})-(\d{4})", a.nam)
        if not m:
            ap.error("--nam phải có dạng 2020-2026")
        years = (int(m.group(1)), int(m.group(2)))

    try:
        if a.nguon == "openalex":
            rows = tim_openalex(a.tu_khoa, a.tac_gia, years, a.n, a.sap_xep == "trich-dan")
        else:
            rows = [scholar_row(r) for r in advanced_google_scholar_search(a.tu_khoa, a.tac_gia, years, min(a.n, 10))]
    except Exception as e:  # HTTP lỗi, hết lượt, CAPTCHA, mất mạng
        hint = ("Nếu bị CAPTCHA: đợi vài phút hoặc mở scholar.google.com trên trình duyệt để xác minh."
                if a.nguon == "scholar" else
                "Nếu lỗi 429: đã hết lượt miễn phí hôm nay, đặt OPENALEX_API_KEY hoặc thử --nguon scholar.")
        sys.exit(f"Lỗi khi tìm: {e}\n{hint}")
    if not rows:
        sys.exit("Không có kết quả cho từ khóa này.")

    outdir = Path(a.thu_muc).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"\W+", "_", a.tu_khoa).strip("_")[:40]
    stem = outdir / f"{datetime.now():%Y%m%d_%H%M}_{a.nguon}_{slug}"
    with open(f"{stem}.csv", "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig để Excel đọc đúng tiếng Việt
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    Path(f"{stem}.bib").write_text(to_bibtex(rows), encoding="utf-8")

    for i, r in enumerate(rows, 1):
        cites = f" · {r['Trich_dan']} trích dẫn" if r["Trich_dan"] != "" else ""
        oa = f"\n    Toàn văn: {r['Toan_van']}" if r["Toan_van"] else ""
        print(f"{i:2}. [{r['Nam'] or '----'}] {r['Tieu_de']}\n    {r['Tac_gia'][:100]} — {r['Noi_dang']}{cites}\n    {r['URL']}{oa}")
    print(f"\nĐã lưu {len(rows)} bài: {stem}.csv và {stem}.bib")


if __name__ == "__main__":
    main()
