# vlog-tu-16-clip-img

Dựng vlog vườn quê dọc 9:16 từ clip điện thoại: cắt cảnh 2-3 giây, chuyển cảnh, chữ dẫn chuyện, nhạc chủ đề kênh, và bản có giọng kể chuyện miền Tây.

- `vlog-vuon-que/`: skill dựng video (hướng dẫn trong `SKILL.md`), kèm font.
- `plans/`: bản dựng tiếng Việt và tiếng Anh.
- `vlog-vuon-que/scripts/narrate.py`: bản có giọng kể, cắt cảnh theo từng câu nói. Hướng dẫn: `vlog-vuon-que/references/giong-ke.md`.
- `Dang Pham - Kho tri thức/`: kho tri thức của Dang Pham, mở bằng Obsidian, gồm phân tích video quy trình AI, thẻ tri thức, kịch bản và prompt mẫu.
- `trang-lien-ket-dang-pham/`: trang liên kết cá nhân của Dang Pham (link in bio). Sửa liên kết ở khối `LINKS` trong `index.html`, thay ảnh bằng cách chép đè `hero.jpg`.

## Chạy

Cần `ffmpeg` và Python 3. Clip gốc, bản thu giọng, nhạc kênh và video thành phẩm không nằm trong repo. Đặt nhạc vào `vlog-vuon-que/assets/nhac_chu_de_kenh.mp3`, hoặc sửa `music` trong plan.

```bash
# đặt clip gốc vào clips/ rồi:
python3 vlog-vuon-que/scripts/build.py plans/tieng-viet.json ra.mp4 --work work/viet

# bản kể chuyện
python3 vlog-vuon-que/scripts/narrate.py script vlog-vuon-que/references/vi-du-giong-ke.json
python3 vlog-vuon-que/scripts/narrate.py split thu.mp3 work/giong --count 15
python3 vlog-vuon-que/scripts/narrate.py build vlog-vuon-que/references/vi-du-giong-ke.json ra.mp4 --voice work/giong --work work/ke
```
