---
name: quy-uoc-viet-luan-van
description: Quy ước viết luận văn, chuyên đề, bài báo khoa học kỹ thuật bằng tiếng Việt (và bản tiếng Anh song song) mà người dùng đã chốt: văn phong khoa học trang trọng, chỉ dùng bằng chứng khoa học, cách giới hạn khẳng định, cách lưu bản nháp. Dùng mỗi khi viết, sửa, rà soát hay phản biện nội dung luận văn, chuyên đề, phần Introduction của paper.
---

# Quy ước viết luận văn

## Văn phong

- Tiếng Việt, văn phong khoa học, trang trọng. Không viết lại theo kiểu "tự nhiên", đời thường (đã thử và bị loại).
- Câu khẳng định đi kèm nguồn. Điều chưa có bằng chứng trực tiếp thì viết dưới dạng giả thuyết, nêu cơ chế và nguồn gián tiếp ("có thể", "được dự đoán", "cần kiểm chứng"), không viết như sự thật đã được chứng minh.
- Thuật ngữ tiếng Anh ghi kèm lần đầu, thống nhất trong toàn văn; có bảng thuật ngữ cuối chuyên đề.
- Bài báo: cấu trúc IMRaD; tài liệu tham khảo IEEE đánh số theo thứ tự xuất hiện; khi cần thì làm cả bản tiếng Việt và tiếng Anh để đối chiếu, giữ cùng số trích dẫn.

## Bằng chứng

- Chỉ dẫn tài liệu khoa học: bài báo, sách, luận án, tiêu chuẩn, tài liệu kỹ thuật của hãng vật liệu/thiết bị. Không dẫn diễn đàn, blog, kinh nghiệm truyền miệng.
- Không bịa tài liệu, số liệu, DOI. Số liệu có trích dẫn phải đối chiếu được với nguồn (dùng `kiem_trich_dan.py` của skill `dung-chuyen-de`); nói rõ đã đọc toàn văn hay chỉ tóm tắt.
- Thiết bị đo đề xuất theo mục tiêu đo, chọn loại công nghiệp chuyên dụng; không đề xuất loại giá rẻ chỉ vì giá.
- Mục phương pháp tra cứu chỉ mô tả cách làm; không nêu số bản ghi hay kết quả tra cứu nếu người dùng không yêu cầu.
- Không ghi phần nào được lấy từ tài liệu tổng quan nội bộ hay ghi chú định hướng của người dùng.
- Câu hỏi thuộc pha thực nghiệm (dữ liệu chưa có, cấu hình thu dữ liệu) không cần trả lời trong phần tổng quan; ghi là việc của pha thực nghiệm.

## Thao tác với file

- Nội dung chuyên đề chỉ sửa trong `noi_dung*.py`; dựng lại bằng `dung_tex.py` / `dung_md.py`.
- Thay đổi lớn: lưu thành bản nháp mới (`noi_dung_draft0N.py`, thư mục `draft_0N/`, hoặc `<ten>_draft2.md`), giữ nguyên bản cũ; chỉ ghi đè khi người dùng duyệt.
- Phản biện (skill `academic-paper-reviewer`): chỉ xuất báo cáo ra file Markdown riêng, không sửa bản thảo.
- Xóa file: chỉ sau khi người dùng duyệt, và đưa vào Thùng rác:
  `Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($p, 'OnlyErrorDialogs', 'SendToRecycleBin')`.
- File đang mở trong Foxit bị Windows khóa: nhờ người dùng đóng, không tự tắt chương trình.
- Không đưa thông tin cá nhân (họ tên, email, đề tài) vào truy vấn gửi dịch vụ bên ngoài.
