# Ba thợ săn · Tập 1 · Người thổi sáo

Giai đoạn hiện tại — Đã xuất thành phẩm (15 phút 18 giây), chờ người xem duyệt
Việc tiếp theo — Xem toàn tập ở tốc độ thật; nghe lại C02-02, C02-12; cân nhắc đoạn tờ thông báo đứng yên gần 10 giây (khoảng 1:00–1:10)
Bản xem mới nhất — `09-Thanh-pham/Tap-01-Nguoi-thoi-sao.mp4` (1080p, phụ đề bật/tắt được); bản nhẹ `…-720p.mp4`; phụ đề rời `.srt`; ảnh bìa `Tap-01-anh-bia.jpg`
Kịch bản nguồn và giới hạn thêm lời — `01-Kich-ban/cot-truyen-goc.md`; phần thêm được liệt kê đầu `01-Kich-ban/kich-ban-thoai.md`
Bản nghe đang dùng theo cảnh — `05-Am-thanh/Tron/<cảnh>`; bản thu gốc của từng câu ghi trong `05-Am-thanh/ban-thu-da-chon.json`
Mã câu cần thu lại và lý do — C02-02 ("chưa" nghe gần "trưa"), C02-12 ("Có ma!" nghe gần "con ma"); máy nghe chưa chắc, cần tai người

| Cảnh | Tên | Số câu | Thời lượng | Điểm đổi cảm xúc |
|---|---|---|---|---|
| C01 | Những thợ săn hết tiền | 21 | 84.9 s | Hy vọng → vỡ mộng → thấy tờ thưởng |
| C02 | Ngôi làng kỳ lạ | 29 | 109.7 s | Hóm → lạnh khi biết 17 đứa mất tích |
| C03 | Cuộc truy đuổi trong đêm | 18 | 66.9 s | Căng thẳng → vụng về |
| C04 | Quân đoàn chuột | 23 | 80.2 s | Hài → quyết liệt "Vì gia đình!" |
| C05 | Thiên đường bị lãng quên | 30 | 119.6 s | Rợn → rực rỡ → ấm |
| C06 | Người thổi sáo | 15 | 59.0 s | Vui → sầm mặt khi nhắc tiền thưởng |
| C07 | Trận chiến cuối cùng | 17 | 60.6 s | Phối hợp được → vẫn thua |
| C08 | Sự thật năm xưa | 21 | 104.3 s | Ấm → tuyệt vọng |
| C09 | Sự lựa chọn | 20 | 97.2 s | Buông kiếm, tháo mũ |
| C10 | Một nhiệm vụ mới | 32 | 135.2 s | Vỡ òa → trắng tay → hài |

- [x] 01 Kịch bản
- [x] Chọn tạo hình: bộ ba lấy từ bản vẽ Blender đã duyệt; nhân vật phụ vẽ mới trong `07-Animation/nguoi.py`, dùng cố định cả tập
- [x] 02 Phân cảnh
- [x] Chọn giọng theo vai (`Ho-so-du-an/GIONG-NOI.md`)
- [x] Thu thoại nhiều lần, chọn bản đúng lời nhất bằng máy nghe
- [ ] Người nghe duyệt giọng khi tắt hình và nhạc
- [x] 05 Lưu WAV, mốc câu, tiếng động và nhạc
- [x] 07 Animation
- [x] 08 Hậu kỳ: kiểm bằng máy (giải mã hết phim, -16 LUFS, đỉnh -1.3 dBFS, không đoạn lặng quá 2 giây) và khung trích
- [x] 09 Thành phẩm
- [ ] Xem toàn tập ở tốc độ thật

## Làm lại một phần

Chạy trong `07-Animation`. Sửa lời hoặc diễn xuất ở `canh.py`.

```bash
bash long-tieng.sh 9              # thu các câu mới hoặc chưa đạt
bash xuat.sh dung C05             # dựng lại một cảnh theo giọng thật
bash xuat.sh render <thư mục khung> C05
bash xuat.sh tap                  # ghép lại cả phim
```

Sau khi thu, chạy `long_tieng.py chon` bằng Python của OmniVoice để chọn bản thu. Xóa thư mục khung của cảnh trước khi render lại cảnh đó. Chỉ chạy một tiến trình render mỗi lúc.
