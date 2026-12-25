---
name: vlog-vuon-que
description: Dựng vlog dọc 9:16 từ clip và ảnh quay bằng điện thoại về vườn cây, nhà quê, vật nuôi, thu hoạch, bữa ăn, quán xá. Cắt phần thừa, mỗi cảnh 2-3 giây, chọn hook, sắp thành câu chuyện, chuyển cảnh mượt, chữ dẫn chuyện, nhạc riêng của kênh, và giọng kể miền Tây (Dang Pham, Linh Phuong trên GenMax hoặc tự thu) với cảnh khớp từng câu. Dùng khi người dùng gửi nhiều file .mov/.mp4/.jpg (IMG_xxxx) hoặc nói "edit thành vlog", "ghép các đoạn video này", "cắt bỏ đầu cuối", "sắp xếp video", "làm vlog vườn / đồng quê", "vlog bữa ăn", "thêm clip vào video trên", "đưa lên hook", "dùng nhạc kênh", "thêm giọng đọc", "kể chuyện storytelling", "thu giọng genmax", "khớp lời thoại", "kịch bản xây thương hiệu", "bỏ bia rượu thuốc lá", kể cả khi không nhắc tên skill. Không dùng cho video affiliate sản phẩm hay video tạo bằng AI.
---

# Vlog vườn quê

Biến một loạt clip điện thoại thành vlog dọc 1080x1920, 30 fps, khoảng 30-60 giây. Mặc định làm trọn gói trong một lượt: hook, chuyển cảnh mượt, chữ dẫn chuyện, nhạc kênh. Chỉ bỏ phần nào khi người dùng nói không cần.

Cần `ffmpeg`, `ffprobe`, `python3` (không cần thư viện ngoài). Đặt file tạm trong thư mục nháp, video giao trong thư mục làm việc.

## Bước 1: Xem hết clip

```bash
python3 <skill>/scripts/scan.py --out <nháp>/scan <clip1> <clip2> ...
```

Script in độ dài từng clip, báo clip trùng nội dung, và tạo các tấm `sheet_*.jpg` (mỗi hàng một clip, có mốc giây) cùng `sound.jpg` (phổ âm thanh, trục ngang là thời gian từ đầu đến cuối clip). Mở xem tất cả. Với clip dài hơn 10 giây, chạy lại riêng clip đó với `--cols 24` để tìm khoảnh khắc đẹp.

Đọc phổ âm: vệt dọc sáng phủ mọi tần số là tiếng va chạm (quả rơi). Các vệt ngang uốn lượn xếp tầng ở phần thấp là tiếng người nói.

**Soi bia, rượu, thuốc lá.** Video đăng Facebook nên trong hình, lời kể, chữ và caption đều không được có bia, rượu, thuốc lá, kể cả bảng hiệu hay câu đùa trên tường. Clip quay ở quán ăn, quán cà phê, khách sạn, tiệc, phố xá thì đọc `references/noi-dung-facebook.md` và soi bằng hình lớn trước khi viết lời.

## Bước 2: Lên kịch bản cảnh

Thứ tự đã được người dùng ưng:

1. **Hook, 1-3 cảnh:** có chuyển động và gây tò mò, ưu tiên con vật đi sát ống kính. Người dùng chỉ định cảnh nào làm hook thì theo cảnh đó.
2. **Bối cảnh:** toàn cảnh đồng ruộng, khu vườn.
3. **Khám phá:** hoa, quả non, điều lạ. Xen cảnh rộng với cận cảnh.
4. **Hành động:** hái, bỏ vào mẹt, mẹt đầy dần. Giữ đúng thứ tự số quả tăng dần, vì đảo cảnh sẽ lộ ngay.
5. **Thành quả và câu hỏi:** cận cảnh món đẹp nhất, hỏi người xem một câu dễ trả lời.

Chọn đoạn trong từng clip:

- Bỏ khoảng 0,1-0,3 giây ở hai đầu với clip ngắn, nhiều hơn với clip dài. Tránh lúc máy lia nhòe hoặc tay che ống kính.
- Mỗi cảnh ra khoảng 2-3 giây. Clip ngắn hơn thì dùng `out` để làm chậm. Có cảnh rơi, ném thì đặt `real` để phần hành động chạy tốc độ thật, chỉ làm chậm phần đã nằm yên; làm chậm cả cú rơi sẽ bị méo hình và mất tiếng va chạm.
- Không cắt giữa câu nói: chọn đoạn không có tiếng nói, hoặc lấy trọn câu, hoặc đặt `gain: null` để thay bằng tiếng nền vườn. Cảnh làm chậm toàn bộ cũng dùng `null`.
- Clip trùng nội dung chỉ dùng một lần và báo người dùng.
- Người dùng gửi kèm ảnh thì dùng ảnh như một cảnh có lia máy, xem "Dùng ảnh" trong `references/plan.md`.

## Bước 3: Viết chữ dẫn chuyện

Tiếng Việt giọng miền Nam, thân mật như đang dắt bạn đi vườn. Dùng tiếng Anh nếu người dùng nói video cho khán giả nước ngoài.

- Mỗi cảnh một câu, tối đa 2 dòng, mỗi dòng khoảng 22 ký tự để kịp đọc trong 2 giây.
- Trong vài giây đầu đặt một câu đố mà cuối video mới trả lời. Ví dụ "Đoán xem hôm nay hái được mấy trái ổi?" rồi đếm "1 trái…", "2 trái…".
- Câu đố phải khớp với hình. Nếu sau đó còn thêm quả vào mẹt thì đừng chốt con số quá sớm.
- Chỉ viết điều nhìn thấy trong hình. Không bịa tên giống cây, sản lượng, cách chăm. Câu nào là suy đoán thì nêu ra khi giao để người dùng sửa.

## Bước 4: Viết plan.json và dựng

Xem `references/plan.md` để biết từng trường, và `references/vi-du-plan.json` là kịch bản thật đã giao.

```bash
python3 <skill>/scripts/build.py plan.json <thư mục làm việc>/vlog_<chủ-đề>.mp4 --work <nháp>/seg
```

Các đoạn đã cắt được lưu lại trong `--work`, nên khi sửa chữ, đổi thứ tự hay thêm clip thì chỉ đoạn thay đổi mới phải cắt lại. Mỗi lần xuất mất khoảng 1-3 phút: nếu lâu thì chạy nền.

Chọn chuyển cảnh theo ý nghĩa, đừng dùng ngẫu nhiên: `fade` trong cùng một phần, `smoothleft` hoặc `smoothup` khi sang phần mới, `zoomin` khi đi từ rộng vào cận. Cảnh có vật rơi ngay đầu clip cần `hold: true`, nếu không cú rơi sẽ bị che mất trong lúc chuyển.

## Bước 5: Kiểm tra rồi giao

`build.py` tự tạo `<nháp>/seg/check.jpg` và in độ dài, âm lượng, các đoạn hình bị đứng. Mở ảnh xem: chữ đúng dấu và không tràn, đúng thứ tự, không khung hình nhòe hay đen. Đỉnh âm nên dưới -1 dB, âm lượng khoảng -14 đến -16 LUFS. Có hình đứng ngoài cảnh `hold` thì sửa. Còn bia, rượu, thuốc lá trong hình, lời hay caption thì sửa rồi mới giao.

Gửi video cho người dùng kèm bảng thời gian ngắn, những clip bị làm chậm hoặc thay tiếng, và những câu chữ cần họ xác nhận. Nói rõ là chỉ kiểm tra âm thanh bằng phân tích chứ không nghe được.

## Bản có giọng kể chuyện

Viết kịch bản trước, theo `references/kich-ban-storytelling.md`: các nhịp Móc, Thiếu (tùy chọn), Thấy, Lặng, Mời, dựa trên chuyện thật của người dùng. Đây là phần người dùng coi trọng nhất vì video dùng để xây thương hiệu cá nhân. Mở đầu vào chuyện từ con vật hay cái cây đang thấy trong hình, không giới thiệu người kể là ai.

Khi người dùng muốn giọng đọc, kể chuyện, thu voice hoặc khớp lời thoại, đọc `references/giong-ke.md` rồi dùng `scripts/narrate.py` thay cho Bước 3 và 4. Trình tự: viết lời dân dã miền Tây, thu giọng, tách câu, cắt cảnh theo chỗ ngắt câu của bản thu. Giọng quyết định độ dài cảnh, không làm ngược lại.

## Nhạc kênh

`assets/nhac_chu_de_kenh.mp3` (1 phút 56 giây, không lời) là nhạc chủ đề người dùng đã trả credit để dùng xuyên suốt kênh. Luôn dùng bản này từ giây 0 và không tạo nhạc mới trừ khi được yêu cầu, vì sự lặp lại mới làm khán giả nhớ kênh.

Mốc trong nhạc: 0-9 giây sáo mở màn (hợp với hook), 9,5 giây nhịp vào (hợp với lúc vào vườn), 29-57 giây cao trào (hợp với lúc thu hoạch), 57-76 giây lắng xuống, 76-105 giây cao trào lần hai, sau đó là đoạn kết.

**Không có file nhạc** (skill lấy từ repo công khai, nhạc để riêng tư nên không nằm trong đó): kiểm tra ngay lúc nhận clip. Người dùng gửi kèm `nhac_chu_de_kenh.mp3` thì `build.py` tự tìm và chép vào `assets/`. Chưa gửi thì xin họ file này trước khi dựng, đừng tự thay nhạc khác. Không commit file nhạc.

Nếu người dùng muốn nhạc mới, công cụ tạo nhạc của vidIQ tính credit: báo giá và chờ đồng ý trước.

## Caption đăng Facebook

Khi giao video, kèm 3-5 câu caption để chọn. Người dùng muốn câu chân chất, dân dã, gần gũi như người quê kể chuyện, không hashtag, không icon.

- Một đến hai câu ngắn, giọng miền Nam: "bữa nay", "hồi nào không hay", "của nhà".
- Nói thật cả điều chưa đẹp, ví dụ trái có vết nám. Không dùng giọng quảng cáo, không hô hào "like, share".
- Không kể chi tiết riêng mà người dùng chưa nói, như ai trồng, trồng bao lâu, bán giá bao nhiêu.

Ví dụ:
- "Chiều ra vườn hái mấy trái ổi, chùm mận. Trái không đẹp như ngoài chợ đâu, mà của nhà nên ăn thấy ngon."
- "Đi một vòng vườn, xách cái mẹt theo, lúc về đầy hồi nào không hay."

## Khi người dùng nhắn thêm

- **"thêm các video này":** quét clip mới, chèn vào đúng phần trong câu chuyện, không nối vào cuối.
- **"đưa ... lên hook":** đổi thứ tự trong plan và viết lại chữ cho mạch chuyện liền.
- **"vào chuyện tự nhiên hơn", "bỏ câu giới thiệu":** viết lại mở đầu theo mục "Mở đầu" trong `references/kich-ban-storytelling.md`, chỉ thu lại các câu đó, sửa caption cho khớp.
- **"thu lại câu ...":** chỉ thu lại câu đó, thay bằng `narrate.py split --lines`, rồi dựng lại.
- **"theo tiêu chuẩn cộng đồng", "bỏ bia rượu, thuốc lá":** làm theo `references/noi-dung-facebook.md`, soi cả các video đã giao, xuất bản mới cạnh bản cũ và viết lại caption có nhắc tới cảnh đã bỏ.
- **"video 1", "video trên" mà có nhiều bản:** làm cho bản hợp lý nhất và nói rõ đã chọn bản nào.
