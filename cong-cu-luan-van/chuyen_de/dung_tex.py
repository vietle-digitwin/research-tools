# Dựng chuyên đề LaTeX (mẫu ĐATN 2019 – ĐHBK Hà Nội) từ một file nội dung Python + khung.tex.
# Chạy:  python dung_tex.py duong_dan/noi_dung.py      -> main.tex, phu_luc_phan_bien.tex cạnh file nội dung
#        python dung_tex.py duong_dan/noi_dung_draft02.py -> main_draft02.tex, phu_luc_phan_bien_draft02.tex
# Rồi:   tectonic -X compile main.tex   (hoặc xelatex hai lần)
# Cú pháp trong chuỗi nội dung: [@Khoa] = tài liệu trong BIB; [n] = tài liệu số n trong file Word DOCX_TLTK (tùy chọn);
# @tab:ma@ = tham chiếu bảng; "..." = ngoặc kép. Trích dẫn được đánh số lại theo thứ tự xuất hiện đầu tiên (IEEE).
import importlib.util, math, os, re, sys

if len(sys.argv) != 2:
    sys.exit("Dùng: python dung_tex.py duong_dan/noi_dung.py")
SRC = os.path.abspath(sys.argv[1])
DIR = os.path.dirname(SRC)
SUF = os.path.splitext(os.path.basename(SRC))[0].removeprefix("noi_dung")  # "" hoặc "_draft02"
spec = importlib.util.spec_from_file_location("noi_dung", SRC)
N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)

BIB = getattr(N, "BIB", None) or getattr(N, "BIB_M2", {})
CH = getattr(N, "CHUONG_SO", 1)
INFO = {"TENDETAI": N.TITLE.replace("\\\\", " "), "EMAIL": "", **getattr(N, "INFO", {})}


def doc_tltk_docx():
    """Danh mục [n] lấy từ file Word: mỗi đoạn dạng "[n] Tác giả, ..." (tùy chọn)."""
    p = getattr(N, "DOCX_TLTK", None)
    if not p:
        return {}
    import docx
    return {int(m.group(1)): m.group(2) for para in docx.Document(os.path.join(DIR, p)).paragraphs
            if (m := re.match(r"\[(\d+)\]\s+(.*)", para.text))}


refs = doc_tltk_docx()
order = []  # khóa theo thứ tự trích dẫn lần đầu (IEEE)


def cite(m):
    k = m.group(1)
    if k.startswith("@"):
        k = k[1:]; assert k in BIB, f"[@{k}] không có trong BIB"
    else:
        assert int(k) in refs, f"[{k}] không có trong DOCX_TLTK"; k = f"r{k}"
    if k not in order: order.append(k)
    return rf"\cite{{{k}}}"


def esc(s):
    s = s.replace("\\\\", "\x00").replace("\\", "/").replace("\x00", "\\\\")
    for a, b in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("~", r"\textasciitilde{}")]:
        s = s.replace(a, b)
    for a, b in [("ρ", r"$\rho$"), ("µ", r"\,$\mu$"), ("≥", r"$\geq$"), ("×", r"$\times$"), ("−", r"$-$"), ("→", r"$\rightarrow$")]:
        s = s.replace(a, b)
    s = re.sub(r'"([^"]*)"', r"``\1''", s)
    s = re.sub(r"\[(\d+|@\w+)\]", cite, s)  # một lượt cho cả [n] và [@Khoa] để giữ đúng thứ tự xuất hiện
    return re.sub(r" ?@tab:(\w+)@", r"~\\ref{tab:\1}", s)  # bỏ dấu cách trước để không thành hai khoảng trắng


def bib(k):
    t = refs[int(k[1:])] if re.fullmatch(r"r\d+", k) else BIB[k]
    for a, b in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_")]:
        t = t.replace(a, b)
    t = re.sub(r'"([^"]*)"', r"``\1''", t)
    t = re.sub(r"doi:(\S+?)\.?$", lambda m: r"doi:~\url{" + m.group(1).replace(r"\_", "_") + "}", t)
    t = re.sub(r"(https://\S+)", lambda m: r"\url{" + m.group(1).replace(r"\_", "_") + "}", t)
    return rf"\bibitem{{{k}}} {t}"


def est_lines(head, rows, spec, size):
    """Ước lượng chiều cao bảng (số dòng chữ thường) để quyết định có giữ trọn một trang không.
    shortcut: đếm ký tự theo bề rộng cột, sai số vài dòng; đủ để tránh bảng bị tách lẻ 1 dòng."""
    cols = re.findall(r"p\{([\d.]+)cm\}|X", spec)
    fixed = sum(float(c) for c in cols if c)
    nx = sum(1 for c in cols if not c) or 1
    widths = [float(c) if c else (15.5 - fixed) / nx for c in cols]
    cpc = 5.2 if "footnote" in size else 4.6          # ký tự / cm theo cỡ chữ bảng
    scale = 0.8 if "footnote" in size else 0.88        # chiều cao dòng bảng so với dòng chữ thường
    def row_lines(r):
        return max(math.ceil(len(re.sub(r"\[@?\w+\]", "[00]", x)) / (w * cpc)) or 1 for x, w in zip(r, widths)) + 0.4
    return math.ceil(3 + scale * (row_lines(head) + sum(row_lines(r) for r in rows)))


def table(label):
    head, rows, spec, cap, size = N.TABLES[label]
    h = " & ".join(rf"\textbf{{{x}}}" for x in head) + r" \\ \hline"
    body = []
    for r in rows:
        if not any(r[1:]):  # dòng chỉ có ô đầu = dòng nhóm
            body.append(rf"\multicolumn{{{len(head)}}}{{|l|}}{{\cellcolor{{pbnen}}\textbf{{{esc(r[0])}}}}} \\ \hline")
        else:
            body.append(" & ".join(esc(x) for x in r) + r" \\ \hline")
    lines = est_lines(head, rows, spec, size)
    # bảng ngắn giữ trọn một trang; bảng dài cần đủ chỗ cho tiêu đề + dòng đầu (tránh longtable in lặp dòng tiêu đề lẻ)
    # GIU_TRON: bảng dài nhưng vừa một trang, giữ trọn để không còn một dòng lẻ sang trang sau
    need = lines if lines <= 30 or label in getattr(N, "GIU_TRON", ()) else 16
    return (f"\n\\Needspace*{{{need}\\baselineskip}}{{{size}\\RaggedRight\\begin{{xltabular}}{{\\linewidth}}{{{spec}}}\n\\caption{{{esc(cap)}}}\\label{{tab:{label}}}\\\\\n"
            f"\\hline\\rowcolor{{pbtieude}} {h}\n\\endfirsthead\n\\hline\\rowcolor{{pbtieude}} {h}\n\\endhead\n"
            + "\n".join(body) + "\n\\end{xltabular}}\n")


def so_muc(S):  # tiêu đề bắt đầu bằng "§" là mục cấp 3 (x.y.z) của mục cấp 2 đứng trước
    a = b = 0; o = []
    for t, *_ in S:
        if t.startswith("§"): b += 1; o.append(f"{CH}.{a}.{b}")
        else: a += 1; b = 0; o.append(f"{CH}.{a}")
    return o


out = []
for title, body, pb, tabs in N.S:
    out.append(rf"\subsection{{{esc(title[1:].strip())}}}" if title.startswith("§") else rf"\section{{{esc(title)}}}")
    out += [esc(x) + "\n" for x in body]
    out += [table(t) for t in tabs]

rep = {"%%CHUONG%%": esc(N.CHAPTER).upper(), "%%CHUONG_TRUOC%%": str(CH - 1), "%%NOIDUNG%%": "\n".join(out),
       "%%KETLUAN%%": "\n\n".join(esc(x) for x in N.KETLUAN), "%%TOMTAT%%": esc(N.TOMTAT)}
rep["%%THUATNGU%%"] = (rf"\chuongkhongso{{{esc(N.THUAT_NGU_TITLE).upper()}}}" + table("thuatngu")
                       if "thuatngu" in N.TABLES else "")
KHUNG = os.path.join(DIR, "khung.tex")
if not os.path.exists(KHUNG):
    KHUNG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "khung.tex")
tex = open(KHUNG, encoding="utf-8").read()
for k, v in rep.items():
    assert k in tex, f"khung.tex thiếu {k}"
    tex = tex.replace(k, v)
for k, v in INFO.items():  # thông tin bìa: %%HOCVIEN%%, %%GVHD%%, ...
    tex = tex.replace(f"%%{k}%%", esc(v))
left = set(re.findall(r"%%([A-Z_]+)%%", tex)) - {"TLTK"}
assert not left, f"INFO trong file nội dung thiếu: {sorted(left)}"
tex = re.sub(r"\\newcommand\{\\tendetai\}\{[^\n]*\}", lambda m: r"\newcommand{\tendetai}{" + N.TITLE + "}", tex)
tex = tex.replace("%%TLTK%%", "\n".join(bib(k) for k in order))
dst = os.path.join(DIR, f"main{SUF}.tex")
open(dst, "w", encoding="utf-8").write(tex)
print("OK:", len(N.S), "muc,", len(order), "tai lieu duoc trich ->", dst)

# Phụ lục riêng: bảng phản biện từng mục (mục có pb rỗng bị bỏ qua); số trích dẫn theo danh mục của chuyên đề
n_main = len(order)
if any(pb for _, _, pb, _ in N.S):
    def esc_num(s):
        return re.sub(r"\\cite\{(\w+)\}", lambda m: f"[{order.index(m.group(1)) + 1}]", esc(s))
    ten_cd = INFO.get("CHUYENDE", f"CHUYÊN ĐỀ {CH}")
    body = [r"\begin{document}", rf"\begin{{center}}{{\bfseries\fontsize{{15}}{{18}}\selectfont PHỤ LỤC: MÔ HÌNH PHẢN BIỆN {esc(ten_cd).upper()}\par}}",
            r"\medskip{\itshape Đề tài: " + esc(N.TITLE.replace("\\\\", " ")) + r"\par}\end{center}", "",
            "Mỗi mục có một bảng phản biện: luận điểm của mục; điểm mạnh; câu hỏi hội đồng có thể đặt ra; "
            "điểm yếu, rủi ro; cách trả lời hoặc khắc phục. Số trích dẫn [n] theo danh mục tài liệu tham khảo của chuyên đề.", "",
            rf"\setcounter{{chapter}}{{{CH}}}"]
    for so, (title, _, pb, _) in zip(so_muc(N.S), N.S):
        if not pb: continue
        rows = "\n".join(rf"\textbf{{{esc(k)}}} & {esc_num(v)} \\ \hline" for k, v in pb.items())
        body += [rf"\section*{{{so}\quad {esc(title.lstrip('§ '))}}}", r"{\small\renewcommand{\arraystretch}{1.15}"
                 r"\begin{xltabular}{\linewidth}{|>{\RaggedRight}p{3.2cm}|X|}\hline", rows, r"\end{xltabular}}", ""]
    body.append(r"\end{document}")
    assert len(order) == n_main, "bảng phản biện trích tài liệu không có trong chuyên đề"
    pre = tex.split(r"\begin{document}")[0]
    dst = os.path.join(DIR, f"phu_luc_phan_bien{SUF}.tex")
    open(dst, "w", encoding="utf-8").write(pre + "\n".join(body) + "\n")
    print("OK phu luc ->", dst)
