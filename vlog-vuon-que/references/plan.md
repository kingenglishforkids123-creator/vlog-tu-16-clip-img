# Cấu trúc plan.json

```json
{
  "clips_dir": "/đường/dẫn/thư/mục/clip",
  "music": "theme",
  "bed": {"clip": "IMG_8213", "in": 0.1, "len": 2.9},
  "shots": [ ... ]
}
```

- `clips_dir`: nơi tìm clip. Có thể bỏ nếu mỗi `clip` là đường dẫn đầy đủ.
- `music`: `"theme"` (nhạc kênh, mặc định), đường dẫn file khác, hoặc `null` để không có nhạc.
- `bed`: một đoạn chỉ có tiếng nền vườn, không tiếng nói, không va chạm. Được lặp liền mạch dưới cả video để âm nền không giật giữa các cảnh. Bỏ trống thì không có tiếng nền.
- `look`: bộ lọc màu ffmpeg cho cả video, ví dụ `"eq=saturation=1.07:contrast=1.03"`. Bỏ trống thì giữ màu gốc.

## Mỗi cảnh trong `shots`

| Trường | Ý nghĩa | Mặc định |
|---|---|---|
| `clip` | Một phần tên file (`IMG_8233`) hoặc đường dẫn đầy đủ | bắt buộc |
| `in` | Giây bắt đầu trong clip gốc | bắt buộc |
| `len` | Số giây lấy từ clip gốc | bắt buộc |
| `out` | Số giây trong video sau khi làm chậm | bằng `len` |
| `real` | Số giây đầu giữ tốc độ thật trước khi làm chậm | 0 |
| `gain` | Chỉnh tiếng gốc (dB), `null` là tắt | 0 |
| `trans` | Chuyển cảnh đi VÀO cảnh này: `fade`, `smoothleft`, `smoothup`, `smoothright`, `smoothdown`, `zoomin` | `fade` |
| `hold` | Giữ khung hình đầu trong lúc chuyển cảnh, cho cảnh có vật rơi ngay đầu | false |
| `push` | Đẩy máy nhẹ cho cảnh tĩnh, 0.03 đến 0.06 | 0 |
| `text` | Chữ dẫn chuyện. `\|` xuống dòng, `{...}` tô vàng | không |
| `texts` | Nhiều chữ trong một cảnh: `[[từ, đến, "chữ"], ...]`, tính bằng giây từ đầu cảnh | không |
| `text_delay` | Lùi chữ thêm vài giây, ví dụ chờ quả rơi xong | 0 |

Chuyển cảnh dài 1/3 giây và chồng lên hai cảnh, nên tổng độ dài ngắn hơn tổng `out` khoảng 0,33 giây mỗi lần chuyển.

Ví dụ clip chỉ 0,93 giây, quả rơi ở đầu: `{"clip":"IMG_8202","in":0.03,"len":0.77,"real":0.42,"out":2.03,"hold":true,"push":0.04,"text":"{3 trái}…","text_delay":0.35}`
