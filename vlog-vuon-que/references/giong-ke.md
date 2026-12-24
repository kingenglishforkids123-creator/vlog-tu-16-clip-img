# Bản có giọng kể chuyện

Nguyên tắc: thu giọng trước, đo chỗ ngắt câu thật trong bản thu, rồi cắt cảnh đúng ngay đó. Đừng ép giọng nói nhanh cho vừa cảnh có sẵn, nghe sẽ mất tự nhiên. Mỗi giọng có nhịp riêng nên mỗi giọng là một lần dựng riêng.

## 1. Viết lời

- Như người miền Tây ngồi nói chuyện với bà con: "tui", "ba tui", "hổng", "nè", "hà", "nghen", "dữ thần", "quá trời". Câu ngắn, từ đơn giản, không văn vẻ, không giọng quảng cáo.
- Mở bằng con vật hay cái cây đang thấy trong hình, rồi mới dắt ra vườn: của ai, mỗi ngày nó làm gì, có gì bất ngờ. Không giới thiệu người kể. Công thức và mẫu ở mục "Mở đầu" trong `kich-ban-storytelling.md`.
- **Nói cái gì thì hình phải là cái đó.** Người dùng đã bắt sửa vì lời nói cây ổi cây mận mà hình là ruộng lúa. Cảnh nào nổi bật thì phải có câu riêng cho nó.
- Mỗi cảnh một ý, khoảng 5-12 chữ (tốc độ chừng 3,5-4 chữ mỗi giây).
- Chuyện nhà (ai trồng, ai nuôi, làm gì với trái) chỉ dùng điều người dùng đã kể. Chi tiết tự thêm thì nêu ra khi giao.
- Chốt bằng câu hỏi dễ trả lời: "Bà con thích ổi hay mận, tui hái cho!"

## 2. Thu giọng

In lời để thu: `python3 <skill>/scripts/narrate.py script plan.json`. Các câu cách nhau bằng `<#2#>` (nghỉ 2 giây) để sau đó tách tự động.

**GenMax (mặc định).** Người dùng có sẵn hai giọng nhân bản tên **Dang Pham** (nam) và **Linh Phuong** (nữ). Dùng công cụ của connector GenMax:

1. `list_voices` với `mine: true`, tìm đúng tên để lấy `voice_id`. Có giọng tiếng Anh riêng (`English-DangPham`) cho bản tiếng Anh.
2. `get_account` xem số dư. Tốn khoảng 1 credit mỗi ký tự.
3. `text_to_speech`: `provider: minimax`, `model_id: speech-2.8-hd`, `language_code: vi`, nguyên văn lời vừa in. Nếu còn `processing` thì gọi `get_task`.
4. Tải `audio_url` bằng `curl`. Máy chủ `api.genmax.io` phải được môi trường cho phép.

Chưa có connector thì hướng dẫn người dùng thêm `https://api.genmax.io/mcp` ở mục Connectors và tự đăng nhập. Không xin mật khẩu hay khóa API trong chat.

Nếu không nói rõ giọng nào thì làm mỗi giọng một bản.

**Người dùng tự thu:** gửi lời dạng danh sách, dặn nghỉ khoảng 2 giây giữa các câu. Đây là cách chân thật nhất.

**Kiểm phát âm:** `transcribe_audio` (khoảng 20 credit mỗi phút) rồi so với lời. Công cụ này hay báo hết giờ dù việc vẫn chạy: xem `list_history` với `kind: transcription` trước khi gọi lại, kẻo trả tiền hai lần. Chữ v nghe thành d là giọng miền Nam, thường không phải lỗi, nhưng nên báo để người dùng nghe lại.

## 3. Tách câu

```bash
python3 <skill>/scripts/narrate.py split thu.mp3 <nháp>/giong --count 15
```

Số câu không khớp thì script dừng, không ghi gì. Muốn thu lại vài câu, chỉ thu các câu đó rồi thay đúng số:

```bash
python3 <skill>/scripts/narrate.py split thu-lai.mp3 <nháp>/giong --lines 2,3,6
```

## 4. Viết plan

`references/vi-du-giong-ke.json` là bản thật đã giao. Phần đầu giống `plan.md` (`clips_dir`, `music`, `bed`), thêm `look` (bộ lọc màu, tùy chọn) và thay `shots` bằng `lines`. Mỗi câu:

| Trường | Ý nghĩa |
|---|---|
| `shots` | Các cảnh chiếu trong lúc nói câu này |
| `say` | Lời gửi đi thu nếu cần viết khác phụ đề. Bỏ trống thì ghép từ phụ đề |
| `gap` | Giây im lặng trước câu, mặc định 0,38 |
| `land` | Giây trong clip lúc vật chạm mẹt: tiếng nói vang đúng lúc đó |
| `at` + `caption` | Câu không có cảnh riêng, nói tại giây thứ `at` của cảnh trước. Dùng khi một clip có hai lần rơi |
| `count` | Số thứ tự khi đếm (1, 2, 3...): thêm tiếng gõ gỗ nhẹ, cao dần |
| `breath` | Một cảnh không lời chèn trước câu, cho người xem thở |

Mỗi cảnh dùng các trường của `plan.md` (`clip`, `in`, `real`, `gain`, `trans`, `hold`, `push`) nhưng **không ghi `len`/`out`**. Thay vào đó:

- Ảnh: ghi `clip` là file ảnh và `move` (xem "Dùng ảnh" trong `plan.md`), không cần `in`, `max`.
- `max`: số giây tối đa lấy được từ `in`, chừa khoảng 0,15 giây cuối clip. Câu dài hơn thì cảnh tự làm chậm.
- `captions`: phụ đề của cảnh, theo thứ tự nói. Ranh giới phụ đề phải trùng chỗ người đọc ngắt hơi (dấu phẩy, dấu chấm), vì cảnh đổi ngay tại đó.
  Câu nào chữ đã có sẵn to rõ trong hình (bảng hiệu, biển vui) thì thêm `~` ở đầu: vẫn đọc, vẫn tính nhịp, nhưng không hiện phụ đề đè lên chữ trong hình.

Đặt `gain: null` cho clip có tiếng người để khỏi chồng lên giọng kể.

## 5. Dựng

```bash
python3 <skill>/scripts/narrate.py build plan.json x.mp4 --voice <nháp>/giong --work <nháp>/seg-ten-giong --dry
```

`--dry` in bảng cảnh trong vài giây, chưa dựng. Sửa hết các dòng `note` (không thấy chỗ ngắt, cảnh dưới 0,9 giây, chậm quá 3 lần), rồi bỏ `--dry` để dựng thật (khoảng 5-6 phút, nên chạy nền). Mỗi giọng dùng một thư mục `--work` riêng.

Mở `check.jpg` soát từng câu: chữ đang hiện có đúng là thứ trong hình không. Âm lượng khoảng -13 đến -15 LUFS, đỉnh dưới -1 dB. Nhạc tự nhỏ khi có tiếng nói.

Không đưa bản thu giọng hay nhạc kênh lên nơi công khai.
