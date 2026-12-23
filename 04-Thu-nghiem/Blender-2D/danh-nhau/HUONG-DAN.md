# Trận giao hữu: chiêu thức và cách dựng lại

Video: `xuat/tran-dau.mp4` (60 giây, 1920×1080, 24 hình/giây, có âm thanh).

## Chiêu thức

| Nhân vật | Chiêu | Diễn biến | Hàm trong `cong-cu/chieu_thuc.py` |
|---|---|---|---|
| Chong Chóng (Vector) | Bẻ Hướng | Mũi tên vector quanh người, cầu bay tới bị lái đi | `vector_field` |
| | Đảo Chiều | Trả toàn bộ cầu về phía người đánh | `vector_field`, `shuttle` |
| | Không Bộ | Đạp lên không khí, mỗi bước để lại vòng xanh | `vector_step` |
| Vợt Bạc (Không gian) | Smash | Nhảy đập cầu năng lượng | `swoosh`, `shuttle` |
| | Multi Shuttle | Một cú vung ra sáu quả cầu | `shuttle` |
| | Flicker | Dịch chuyển qua khe sáng cam | `flicker` |
| | Phantom Rally | Phân thân đánh cầu qua lại | `flicker`, bản sao nhân vật |
| Mochi (Pink Star) | Pink Rush | Lao qua lại thành vệt hồng, để lại sao dính | `pink_streak`, `stuck_stars` |
| | Star Punch | Cú đấm tung sao | `burst` |
| | Detonate | Búng tay, các sao đã dính phát nổ | `explosion(stars=True)` |
| | Supernova | Gom sao thành quả cầu lớn rồi thả xuống | `supernova_ball`, `supernova_dome` |
| Phối hợp | Quỹ Đạo Cong | Vợt Bạc phát cầu, Chong Chóng bẻ quỹ đạo thành vòng vây | `vector_field`, `shuttle` |

## Biểu cảm và khớp

Chọn đối tượng đầu (`CC_Dau`, `VB_Dau`, `MC_Dau`), mở Custom Properties:
- `bieu_cam` 1–10: bình thường, vui, dịu dàng, buồn, khóc, giận, ngạc nhiên, lo lắng, trúng đòn, choáng.
- `mieng` 0–5: 0 theo biểu cảm, 1–5 là khẩu hình A, E, I, O, M.
- `nham` 0–1: nhắm mắt.

Tay chân của Chong Chóng và Vợt Bạc có thuộc tính `gap` (độ) để gập khuỷu và gối. Mochi tay chân ngắn nên không có.

## Dựng lại

Chạy trong thư mục `danh-nhau`, với `blender` là đường dẫn tới Blender 5.3:

1. Dựng cảnh: `blender --background ../doi-ba-nguoi/doi-ba-nguoi.blend --python dung_tran.py -- dung`
2. Render ảnh: `blender --background tran-dau.blend --python dung_tran.py -- render <thư mục ảnh> 1 1440`
3. Âm thanh: `python am_thanh.py kich-ban.json xuat/am-thanh.wav`
4. Chữ: `python lam_chu.py kich-ban.json xuat/chu.ass`
5. Ghép: `ffmpeg -framerate 24 -i <thư mục ảnh>/%04d.jpg -i xuat/am-thanh.wav -vf "ass=xuat/chu.ass" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -t 60 xuat/tran-dau.mp4`

Chỉ chạy một tiến trình render Full HD mỗi lần. Card 6 GB bị quá tải khi chạy bốn tiến trình cùng lúc.

Bước 1 ghi đè `tran-dau.blend`. Nếu sửa tay trong Blender, hãy lưu sang tên khác.
