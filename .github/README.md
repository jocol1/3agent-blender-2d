# Phim hoạt hình 2D bằng Blender

Quy trình làm phim hoạt hình 2D lồng tiếng Việt bằng Blender (Grease Pencil) và mã đã dùng để làm Tập 1 "Người thổi sáo" (khoảng 15 phút, 1080p).

## Ví dụ: Tập 1 "Người thổi sáo"

[![Ảnh bìa Tập 1](../02-San-xuat/Ba-tho-san/Tap-001/09-Thanh-pham/Tap-01-anh-bia.jpg)](https://github.com/jocol1/3agent-blender-2d/releases/tag/tap-1)

[Tải phim trong Release Tập 1](https://github.com/jocol1/3agent-blender-2d/releases/tag/tap-1): bản thường 15 phút 18 giây, bản 1.25x 12 phút 14 giây. Cả hai còn lời dẫn truyện.

**Bắt đầu ở đây:** [Quy trình từng bước](../03-Quy-trinh-lam-phim/QUY-TRINH-BLENDER-2D.md)

## Trong repo

| Thư mục | Nội dung |
|---|---|
| `03-Quy-trinh-lam-phim/` | Tài liệu quy trình |
| `04-Thu-nghiem/Blender-2D/` | Bộ công cụ vẽ và diễn hoạt, mã vẽ nhân vật, file Blender gốc của ba nhân vật chính |
| `02-San-xuat/Ba-tho-san/` | Tập 1: kịch bản, phân cảnh, mã dựng cảnh, thu giọng, trộn tiếng, hậu kỳ |
| `05-Cong-cu/fairy-tale-video/vieneu_job.py` | Gọi VieNeu để đọc thoại người lớn |

## Không có trong repo

- Video, âm thanh, khung hình: dựng lại được bằng mã.
- Nhân vật phụ và bối cảnh (`04-Assets/`), cảnh `.blend`: sinh lại bằng `nguoi.py`, `boi_canh.py`, `xuat.sh dung`.
- Giọng mẫu và mô hình giọng (OmniVoice, VieNeu, faster-whisper): cài và đặt riêng. Chỉ có `vai.json` để biết cấu trúc giọng trẻ em.

## Khi chạy trên máy khác

- Sửa đường dẫn Blender trong `xuat.sh` và hai đường dẫn Python (`E:\01 Project\yoiut\…`) trong `long-tieng.sh`.
- Cần Git Bash, ffmpeg, Python có numpy.
- `canh.py` hiện là bản **đã bỏ dẫn truyện**. Bản còn dẫn truyện ở `07-Animation/sao-luu/canh-co-dan-truyen.py`.
- Quy trình chưa được chạy thử lại từ đầu trên một bản clone sạch.
