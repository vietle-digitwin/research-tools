# Xuất chuyên đề ra Markdown từ cùng file nội dung (cùng nội dung, cùng số TLTK như PDF của dung_tex.py).
# Chạy:  python dung_md.py duong_dan/noi_dung.py  -> Chuyen_de.md, Phu_luc_Mo_hinh_phan_bien.md cạnh file nội dung
import importlib.util, os, re, sys

if len(sys.argv) != 2:
    sys.exit("Dùng: python dung_md.py duong_dan/noi_dung.py")
SRC = os.path.abspath(sys.argv[1])
DIR = os.path.dirname(SRC)
SUF = os.path.splitext(os.path.basename(SRC))[0].removeprefix("noi_dung")
spec = importlib.util.spec_from_file_location("noi_dung", SRC)
N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)
BIB = getattr(N, "BIB", None) or getattr(N, "BIB_M2", {})
CH = getattr(N, "CHUONG_SO", 1)
INFO = getattr(N, "INFO", {})


def so_muc(S):  # như dung_tex.py: tiêu đề bắt đầu bằng "§" là mục cấp 3
    a = b = 0; o = []
    for t, *_ in S:
        if t.startswith("§"): b += 1; o.append(f"{CH}.{a}.{b}")
        else: a += 1; b = 0; o.append(f"{CH}.{a}")
    return o
SO = so_muc(N.S)

refs = {}
if getattr(N, "DOCX_TLTK", None):
    import docx
    refs = {int(m.group(1)): m.group(2) for p in docx.Document(os.path.join(DIR, N.DOCX_TLTK)).paragraphs
            if (m := re.match(r"\[(\d+)\]\s+(.*)", p.text))}
order, labels = [], {}


def cite(m):
    k = m.group(1)
    k = k[1:] if k.startswith("@") else f"r{k}"
    if k not in order: order.append(k)
    return f"[{order.index(k) + 1}]"


def tx(s):
    s = s.replace("\\\\", " ")
    s = re.sub(r"\[(\d+|@\w+)\]", cite, s)  # một lượt, giống dung_tex.py
    return re.sub(r"@tab:(\w+)@", lambda m: labels[m.group(1)], s)


def cell(s): return tx(s).replace("|", "\\|")


n = 0  # đánh số bảng theo thứ tự xuất hiện, như LaTeX
for tabs in [s[3] for s in N.S] + [["thuatngu"] if "thuatngu" in N.TABLES else []]:
    for t in tabs: n += 1; labels[t] = f"{CH}.{n}"


def md_table(t):
    head, rows, _, cap, _ = N.TABLES[t]
    o = [f"**Bảng {labels[t]}. {tx(cap)}**", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    o += [f"| **{cell(r[0])}** |" + " |" * (len(head) - 1) if not any(r[1:]) else "| " + " | ".join(cell(x) for x in r) + " |" for r in rows]
    return o + [""]


nhan = [("HOCVIEN", "Học viên"), ("GVHD", "Giảng viên hướng dẫn"), ("CHUYENNGANH", "Chuyên ngành"), ("NCM", "NCM"), ("KHOA", "Khoa"), ("TRUONG_DV", "Trường")]
out = [f"# {INFO.get('CHUYENDE', f'CHUYÊN ĐỀ {CH}')}", "", f"## {N.TITLE.replace(chr(92) * 2, ' ')}", ""]
out += [f"- **{ten}:** {INFO[k]}" for k, ten in nhan if INFO.get(k)]
out += ["", "## Tóm tắt nội dung chuyên đề", "", tx(N.TOMTAT), "", f"## Chương {CH}. {N.CHAPTER}", ""]
for so, (title, body, pb, tabs) in zip(SO, N.S):
    out += [f"{'####' if title.startswith('§') else '###'} {so}. {tx(title.lstrip('§ '))}", ""]
    for p in body: out += [tx(p), ""]
    for t in tabs: out += md_table(t)
out += ["## Kết luận", ""] + [x for p in N.KETLUAN for x in (tx(p), "")]
if "thuatngu" in N.TABLES:
    out += [f"## {N.THUAT_NGU_TITLE}", ""] + md_table("thuatngu")
out += ["## Tài liệu tham khảo", ""]
ref = lambda k: refs[int(k[1:])] if re.fullmatch(r"r\d+", k) else BIB[k]
out += [f"{i}. {ref(k)}" for i, k in enumerate(order, 1)]
n_main = len(order)
dst = os.path.join(DIR, f"Chuyen_de{SUF}.md")
open(dst, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("OK:", len(N.S), "muc,", len(labels), "bang,", n_main, "TLTK ->", dst)

if any(pb for _, _, pb, _ in N.S):  # phụ lục bảng phản biện, số trích dẫn khớp danh mục của chuyên đề
    pl = [f"# PHỤ LỤC: MÔ HÌNH PHẢN BIỆN {INFO.get('CHUYENDE', f'CHUYÊN ĐỀ {CH}').upper()}", "",
          f"*Đề tài: {N.TITLE.replace(chr(92) * 2, ' ')}*", ""]
    for so, (title, _, pb, _) in zip(SO, N.S):
        if not pb: continue
        pl += [f"## Mục {so}. {tx(title.lstrip('§ '))}", "", "| | |", "|---|---|"]
        pl += [f"| **{k}** | {cell(v)} |" for k, v in pb.items()] + [""]
    if len(order) > n_main:
        pl += ["## Tài liệu chỉ được trích trong phụ lục", ""] + [f"{i}. {ref(k)}" for i, k in enumerate(order[n_main:], n_main + 1)]
    dst = os.path.join(DIR, f"Phu_luc_Mo_hinh_phan_bien{SUF}.md")
    open(dst, "w", encoding="utf-8").write("\n".join(pl) + "\n")
    print("OK phu luc ->", dst)
