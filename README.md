# vlog-tu-16-clip-img

Dựng vlog vườn quê dọc 9:16 từ clip điện thoại: cắt cảnh 2-3 giây, chuyển cảnh, chữ dẫn chuyện, nhạc chủ đề kênh, và bản có giọng kể chuyện miền Tây.

- `vlog-vuon-que/`: skill dựng video (hướng dẫn trong `SKILL.md`), kèm font.
- `plans/`: bản dựng tiếng Việt và tiếng Anh.
- `ke-chuyen/`: bản có giọng kể. `kich-ban.md` là lời thoại, `sync.py` tìm chỗ ngắt câu rồi cắt cảnh theo lời, `mix.py` trộn giọng với nhạc, `dung.sh` chạy cả chuỗi.

## Chạy

Cần `ffmpeg` và Python 3. Nhạc chủ đề kênh để riêng tư: tự đặt file vào `vlog-vuon-que/assets/nhac_chu_de_kenh.mp3`, hoặc sửa `music` trong plan. Clip gốc, bản thu giọng và video thành phẩm không nằm trong repo.

```bash
# đặt clip gốc vào clips/ rồi:
python3 vlog-vuon-que/scripts/build.py plans/tieng-viet.json ra.mp4 --work work

# bản kể chuyện: tách từng bản thu thành câu, rồi dựng
cd ke-chuyen && mkdir -p mD rD
python3 split.py thu-lan-1.mp3 mD && python3 split.py thu-lan-2.mp3 rD
bash dung.sh D ra.mp4
```
