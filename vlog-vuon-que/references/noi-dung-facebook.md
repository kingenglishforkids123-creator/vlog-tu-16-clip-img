# Soi bia, rượu, thuốc lá trước khi dựng

Video đăng Facebook để xây thương hiệu cá nhân, nên người dùng muốn nội dung sạch theo Tiêu chuẩn cộng đồng. Làm bước này ngay sau khi quét clip, trước khi viết lời: phát hiện muộn thì phải thu lại giọng và dựng lại.

## Tìm gì

- Ly, chai, lon bia rượu, tháp bia, tủ rượu, người đang nhậu, kể cả trong tranh vẽ.
- Bảng hiệu, áp phích, câu đùa trên tường về bia rượu. Câu đùa vui mấy cũng không lấy làm hook.
- Thuốc lá, bao thuốc, gạt tàn, thuốc lá điện tử, tủ bán thuốc ở hậu cảnh.
- Ly có chân đựng nước màu: không chắc là gì thì coi như rượu, vì người xem cũng sẽ nghĩ vậy.

Vườn quê ít khi dính. Quán ăn, quán cà phê, khách sạn, tiệc, phố xá thì gần như lúc nào cũng có.

## Soi thế nào

Hình nhỏ của `scan.py` không đủ rõ để thấy bao thuốc hay chữ trên bảng. Với clip quay ở những nơi trên, xuất hình lớn rồi mở xem từng tấm:

```bash
ffmpeg -v error -y -i clip.mov -vf "fps=2,scale=540:-2,tile=4x3" <nháp>/soi_%02d.jpg
```

Nhìn cả mép khung, trong cửa sổ, tủ kính và sau lưng món ăn.

## Xử lý, theo thứ tự ưu tiên

1. Chọn đoạn khác trong clip, hoặc clip khác.
2. Cắt khung cho mất hẳn vật đó (cỡ cắt theo tỉ lệ 9:16, đừng phóng quá 1,8 lần):

```bash
ffmpeg -v error -y -i clip.mov -vf "scale=1080:1920,crop=608:1080:X:Y,scale=1080:1920:flags=lanczos" -c:v libx264 -crf 12 -c:a copy cat.mp4
```

3. Làm mờ vùng đó. Lệnh này chỉ đúng khi máy đứng yên; máy lia thì lấy một khung hình rõ, làm mờ rồi dùng như ảnh có lia máy (mục "Dùng ảnh" trong `plan.md`):

```bash
ffmpeg -v error -y -i clip.mov -vf "scale=1080:1920,split[a][b];[b]crop=RỘNG:CAO:X:Y,gblur=sigma=45[c];[a][c]overlay=X:Y" -c:v libx264 -crf 12 -c:a copy mo.mp4
```

4. Không cứu được thì bỏ cảnh, và báo người dùng.

Bỏ luôn chữ bia, rượu, thuốc lá trong lời kể, phụ đề và caption. Tắt tiếng gốc (`gain: null`) nếu nghe hoặc ngờ có tiếng nhậu, mời rượu.

Nhân lúc soi, để ý mặt khách lạ ngồi gần: người dùng muốn che mờ mặt khách trong quán.

## Trước khi giao

Xuất hình lớn từ video thành phẩm bằng lệnh soi ở trên và xem lại một lượt, vì cảnh đã phóng to có thể làm lộ thứ lúc đầu quá nhỏ. Đọc lại lời kể và caption. Khi giao, nói đã bỏ hay làm mờ cảnh nào.

Khi người dùng nhắc chuyện này ở một video, soi luôn các video đã giao trước đó.

## Quy định

Theo tìm kiếm ngày 25/12/2026: Meta cấm mua bán rượu bia, thuốc lá và quảng bá thuốc lá; nội dung có dùng rượu bia, thuốc lá có thể bị giảm hoặc tắt kiếm tiền; quảng cáo trả tiền còn chặt hơn. Một cái ly trên bàn chưa chắc vi phạm, bỏ đi là để chắc ăn. Quy định thay đổi theo thời gian, nên khi người dùng hỏi thì xem trang gốc, đừng trả lời theo mục này:

- https://transparency.meta.com/policies/community-standards/restricted-goods-services/
- https://www.facebook.com/business/help/1348682518563619
