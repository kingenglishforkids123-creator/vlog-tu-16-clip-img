# Mẫu prompt sản xuất

Thay phần trong ngoặc vuông.

## Nghiên cứu

Dùng với AI có tìm web. Nói bằng ngôn ngữ của thị trường bạn làm.

```text
I'm researching a YouTube video for a US audience about [TOPIC]. My angle: [ANGLE].
Give me:
1. One opening number that would make a viewer stop. State the month, year, publication date and scope (US or global).
2. Three to five arguments, each with one supporting number.
3. The strongest counterargument.
4. A source list with links. Prefer primary sources (filings, government data, company reports).
If sources disagree, show both numbers. If you can't verify something, say so.
```

## Viết kịch bản

Mở Claude Code tại thư mục kho này, kèm file nghiên cứu.

```text
Tôi là Dang Pham, làm YouTube về AI cho khán giả Mỹ. Tôi muốn làm 1 video [SỐ] phút về [CHỦ ĐỀ], góc nhìn: [GÓC NHÌN]. Sườn nghiên cứu ở file kèm theo.
1. Đọc CLAUDE.md và 5 kịch bản gần chủ đề nhất trong 01 Kịch bản để lấy giọng Dang Pham.
2. Kiểm lại từng số liệu trong sườn: đúng năm chưa, đúng phạm vi chưa, có số mới hơn không.
3. Tìm trong kho bài nào đã nói ý trùng, chỉ nhắc một câu và dẫn link.
4. Viết kịch bản tiếng Anh khoảng [SỐ PHÚT x 145] từ.
5. Chỗ nào cần trải nghiệm của tôi thì ghi [DANG: câu gợi ý]. Không bịa thay tôi.
6. Cuối bài có bảng kiểm: số liệu, kỳ báo cáo, nguồn, mức chắc chắn, và những gì đã bỏ.
```

## Dựng video

Đính kèm video thô và kịch bản đã chốt.

```text
Dựng video thô này theo kịch bản kèm theo.
Giai đoạn 1, chưa render:
- Nghe từng cụm, bỏ câu lặp, câu hỏng, tiếng ừ/ờ. Cụm nào nghe không rõ thì nghe lại, đừng tự cắt.
- Kiểm lại số liệu theo LỜI ĐÃ NÓI, không theo bản viết.
- Lập bảng phân cảnh đánh số: câu nói, hình chèn, nguồn hình, giấy phép.
- Hỏi tôi trước khi tải bất kỳ tư liệu nào.
Dừng ở đó cho tôi duyệt. Tôi duyệt xong mới render.
```

## Cất vào kho

Chạy sau khi đăng video.

```text
Đây là kịch bản tôi đã chốt và quay. Lưu vào 01 Kịch bản đúng nhóm, giữ nguyên lời của tôi.
Tách 2-4 thẻ tri thức mới theo Mẫu thẻ tri thức, mỗi thẻ nối ít nhất hai thẻ có sẵn.
Thêm vào bản đồ chủ đề phù hợp. Nếu tôi đã sửa bản nháp của bạn, so hai bản và đề xuất quy tắc giọng mới cho CLAUDE.md, chờ tôi đồng ý mới ghi.
```

Xem thêm [[Ghi đủ ý trong lời giao việc]]
