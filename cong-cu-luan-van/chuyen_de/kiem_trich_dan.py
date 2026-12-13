# Đối chiếu số liệu có trích dẫn trong file nội dung với văn bản nguồn (ghi rõ nguồn đọc được là toàn văn hay tóm tắt).
# Bước tự động: tìm từng con số của câu trong văn bản nguồn. Câu không khớp phải đọc tay.
# Chạy:  python kiem_trich_dan.py duong_dan/noi_dung.py [--toan-van THU_MUC_PDF] [--ket-qua THU_MUC_CSV]
#   --toan-van: PDF toàn văn, đặt tên <Khoa>.pdf (cho [@Khoa]) hoặc 3 chữ số đầu = n (cho [n], ví dụ 007_ten.pdf)
#   --ket-qua : các CSV do tim_tai_lieu.py xuất (lấy cột DOI + Tom_tat làm tóm tắt)
# Kết quả: kiem_trich_dan.csv cạnh file nội dung. Tóm tắt lấy thêm từ OpenAlex được cache trong _openalex_abstracts.json.
import argparse, csv, glob, importlib.util, json, os, re, time
from collections import Counter
import requests

ap = argparse.ArgumentParser()
ap.add_argument("noi_dung")
ap.add_argument("--toan-van")
ap.add_argument("--ket-qua")
a = ap.parse_args()
SRC = os.path.abspath(a.noi_dung); DIR = os.path.dirname(SRC)
spec = importlib.util.spec_from_file_location("noi_dung", SRC)
N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)

refs = dict(getattr(N, "BIB", None) or getattr(N, "BIB_M2", {}))
if getattr(N, "DOCX_TLTK", None):
    import docx
    refs.update({f"r{m.group(1)}": m.group(2) for p in docx.Document(os.path.join(DIR, N.DOCX_TLTK)).paragraphs
                 if (m := re.match(r"\[(\d+)\]\s+(.*)", p.text))})
doi_of = {k: (m.group(1).rstrip(".").lower() if (m := re.search(r"doi:\s*(\S+)", v)) else None) for k, v in refs.items()}

full = {}
if a.toan_van:
    import fitz  # PyMuPDF
    for f in glob.glob(os.path.join(a.toan_van, "*.pdf")):
        stem = os.path.splitext(os.path.basename(f))[0]
        k = f"r{int(stem[:3])}" if stem[:3].isdigit() else stem
        full[k] = " ".join(p.get_text() for p in fitz.open(f))
abstract = {}
if a.ket_qua:
    for f in glob.glob(os.path.join(a.ket_qua, "*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            if r.get("DOI") and r.get("Tom_tat"): abstract[r["DOI"].lower()] = r["Tom_tat"]

cache_f = os.path.join(DIR, "_openalex_abstracts.json")
cache = json.load(open(cache_f, encoding="utf-8")) if os.path.exists(cache_f) else {}


def openalex(key):
    """Tóm tắt từ OpenAlex theo DOI, hoặc theo tiêu đề khi không có DOI."""
    if key in cache: return cache[key]
    d = doi_of[key]
    title = (re.search(r'"([^"]+)"', refs[key]) or [None, None])[1]
    url = (f"https://api.openalex.org/works/doi:{d}" if d else
           f"https://api.openalex.org/works?per-page=1&filter=title.search:{requests.utils.quote(re.sub(r'[,:]', ' ', title or ''))}")
    try:
        j = requests.get(url, timeout=30).json(); w = j["results"][0] if "results" in j else j
        inv = w.get("abstract_inverted_index") or {}
        txt = " ".join(t for _, t in sorted((i, t) for t, ps in inv.items() for i in ps))
    except Exception:  # không tìm thấy / mất mạng: báo "không lấy được", người dùng đọc tay
        txt = ""
    cache[key] = txt; time.sleep(0.2)
    return txt


def source(key):
    if key in full: return "toàn văn", full[key]
    d = doi_of.get(key)
    if d and d in abstract: return "tóm tắt", abstract[d]
    t = openalex(key)
    return ("tóm tắt", t) if t else ("không lấy được", "")


def nums(s):
    s = re.sub(r"\[@?\w+\]", " ", s)  # bỏ số trích dẫn
    return [n for n in re.findall(r"\d+(?:[.,]\d+)?", s) if not re.fullmatch(r"(19|20)\d\d", n)]  # bỏ năm


def found(n, text):
    v = {n, n.replace(",", "."), n.replace(".", ",")}
    return any(re.search(rf"(?<![\d.,]){re.escape(x)}(?![\d])", text) for x in v)


units = []
for title, body, _, tabs in N.S:
    units += [(title, p) for p in body]
    for t in tabs: units += [(title, " | ".join(r)) for r in N.TABLES[t][1]]
rows = []
for sec, u in units:
    for s in re.split(r"(?<=[.;])\s+(?=[A-ZĐÂĂÊÔƠƯ(])", u):
        keys = re.findall(r"\[(\d+)\]|\[@(\w+)\]", s)
        ns = nums(s)
        if not keys or not ns: continue
        for x, y in keys:
            k = f"r{x}" if x else y
            if k not in refs: continue
            how, txt = source(k)
            rows.append({"muc": sec, "khoa": k, "nguon_doc": how, "so_trong_cau": " ".join(ns),
                         "so_khop": " ".join(n for n in ns if found(n, txt)), "cau": s.strip()[:400], "tai_lieu": refs[k][:120]})
json.dump(cache, open(cache_f, "w", encoding="utf-8"), ensure_ascii=False)
if not rows:
    raise SystemExit("Không có câu nào vừa có trích dẫn vừa có số.")
out = os.path.join(DIR, "kiem_trich_dan.csv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "cặp câu–trích dẫn;", dict(Counter(r["nguon_doc"] for r in rows)))
print("có ít nhất 1 số khớp:", sum(bool(r["so_khop"]) for r in rows), "->", out)
