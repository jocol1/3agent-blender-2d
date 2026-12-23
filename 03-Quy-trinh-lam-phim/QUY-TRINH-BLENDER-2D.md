# Quy trình làm phim hoạt hình 2D bằng Blender (rút từ Tập 1 "Người thổi sáo")

Kết quả của Tập 1: phim 15 phút 18 giây, 1080p, 24 hình/giây, lồng tiếng, nhạc, tiếng động, phụ đề.
Mã mẫu: `02-San-xuat/Ba-tho-san/Tap-001/07-Animation/`. Các lệnh dưới đây chạy bằng **Git Bash** trong thư mục đó.

```
Cốt truyện → Tạo hình → Viết cảnh → Thu giọng → Dựng theo giọng → Xem thử → Render → Ghép → Kiểm tra → Phát hành
```

## 0. Chuẩn bị (một lần)

| Công cụ | Dùng để | Ở đâu |
|---|---|---|
| Blender 5.3.1 | Vẽ (Grease Pencil), diễn hoạt, render | `C:\Program Files\Blender Foundation\Blender 5.3\` |
| ffmpeg | Ghép hình, tiếng, phụ đề | đã có trong PATH |
| VieNeu | Giọng người lớn | `E:\01 Project\yoiut\.venv-vieneu` |
| OmniVoice | Giọng trẻ em, chọn bản thu | `05-Cong-cu/OmniVoice` |
| faster-whisper | Máy nghe lại, chấm đúng lời | `E:\01 Project\yoiut\.venv` |

```bash
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
GOC=../../../../04-Thu-nghiem/Blender-2D/khoi-dau-2D.blend
export PYTHONUTF8=1
```

## 1. Cốt truyện

Lưu nguyên văn vào `01-Kich-ban/cot-truyen-goc.md`. Chốt thời lượng, đối tượng, có dẫn truyện hay không, rồi chia thành cảnh (Tập 1: 10 đoạn truyện thành 10 cảnh C01–C10).

## 2. Tạo hình (vẽ một lần, dùng lại cả tập)

- Nhân vật chính: lấy từ Character Library, vẽ trong Blender (`04-Thu-nghiem/Blender-2D/`), duyệt xong mới làm tiếp. Mỗi người có 10 biểu cảm, 5 khẩu hình; tay chân tách khớp.
- Nhân vật phụ: `nguoi.py`. Bối cảnh chia lớp xa/gần: `boi_canh.py`. Đạo cụ và hiệu ứng: `dao_cu.py`.

```bash
"$B" -b $GOC --python nguoi.py -- "$(cygpath -m "$PWD/../04-Assets/nhan-vat")"
"$B" -b $GOC --python boi_canh.py -- "$(cygpath -m "$PWD/../04-Assets/boi-canh")"
"$B" -b $GOC --python boi_canh.py -- anh "$(cygpath -m "$PWD/../04-Assets/nhan-vat")"   # ảnh phẳng cho đám đông
```

Vẽ xong phải xem ảnh, sửa hết lỗi rồi mới dựng cảnh.

## 3. Viết cảnh

Viết trong `canh.py`, mỗi cảnh một hàm: ai đứng đâu (`dat`, `di`), diễn gì (`dang`, `mat`), nói gì (`noi`, `dan` là dẫn truyện), máy quay (`toan`, `can`), nghỉ (`nghi`). Biểu cảm: 1 thường, 2 vui, 3 dịu dàng, 4 buồn, 5 khóc, 6 giận, 7 ngạc nhiên, 8 lo lắng, 9 trúng đòn, 10 choáng.

Xuất danh sách thoại và thời lượng dự kiến:

```bash
"$B" -b $GOC --python dung.py -- thoai
```

Đọc duyệt lời và tổng thời lượng **trước khi thu**. Sửa ở bước này rẻ nhất.

## 4. Thu giọng

Mỗi vai một giọng cố định (`Ho-so-du-an/GIONG-NOI.md`, khai báo trong `long_tieng.py`). Thu nhiều lượt; mỗi lượt chỉ thu lại câu chưa đạt.

```bash
for n in 1 2 3; do bash long-tieng.sh $n; done
../../../../05-Cong-cu/OmniVoice/.venv/Scripts/python.exe long_tieng.py chon
```

Lệnh `long-tieng.sh` in ra các câu còn lệch lời; chạy thêm lượt 4, 5… nếu cần. Câu máy vẫn nghe chưa chắc thì nghe bằng tai.

## 5. Dựng cảnh theo giọng thật và trộn tiếng

Nhịp hình chạy theo độ dài giọng, miệng nhép theo âm lượng.

```bash
bash xuat.sh dung            # cả tập; hoặc: bash xuat.sh dung C05
```

Kết quả: `Canh/Cxx.blend` và `05-Am-thanh/Tron/Cxx.wav`. Kiểm tra dòng "thiếu giọng 0".

## 6. Xem thử trước khi render

Vẽ vài khung ở 50% để bắt lỗi che khuất, lệch chỗ (mỗi câu thoại một khung là đủ).

```bash
echo "[100, 400, 900]" > thu.json
"$B" -b Canh/C01.blend --python dung.py -- render "$(cygpath -m "$PWD/thu")" thu.json 50
```

## 7. Render

```bash
bash xuat.sh render "$(cygpath -m "$PWD/Khung")" C01 C02 C03 C04 C05 C06 C07 C08 C09 C10
```

- Tập 1 có 12.513 khung phải vẽ, máy này được khoảng 2 khung/giây, tức gần 2 giờ.
- Chỉ chạy **một** tiến trình Blender render. Không khởi động lại máy giữa chừng.
- Bị ngắt thì chạy lại đúng lệnh: khung đã có được bỏ qua.

## 8. Ghép phim

```bash
bash xuat.sh tap
```

Ra `09-Thanh-pham/Tap-01-Nguoi-thoi-sao.mp4` (âm lượng -16 LUFS, phụ đề bật/tắt được) và file `.srt`.

## 9. Kiểm tra

```bash
cd ../09-Thanh-pham; f=Tap-01-Nguoi-thoi-sao.mp4
ffmpeg -v error -i $f -map 0:v -map 0:a -f null -                          # giải mã hết, không báo lỗi
ffmpeg -hide_banner -i $f -vn -af ebur128=peak=true -f null - 2>&1 | tail -12
ffmpeg -hide_banner -nostats -i $f -map 0:v -vf "blackdetect=d=0.3,freezedetect=n=-55dB:d=4" -f null - 2>&1 | grep -E "black_|freeze_"
ffmpeg -y -v error -i $f -vf "fps=1/19.2,scale=320:-2,tile=6x8" -frames:v 1 ca_tap.jpg
cd ../07-Animation
```

Sau đó **xem và nghe cả tập ở tốc độ thật**. Máy không đánh giá được diễn xuất, nhịp hài hay giọng.

## 10. Phát hành

Bản nhẹ 720p:

```bash
cd ../09-Thanh-pham; n=Tap-01-Nguoi-thoi-sao
ffmpeg -i $n.mp4 -map 0 -vf scale=1280:720 -c:v libx264 -preset veryfast -crf 25 -pix_fmt yuv420p -c:a aac -b:a 128k -c:s copy -movflags +faststart $n-720p.mp4
```

Đổi tốc độ 1.25x (giữ nguyên cao độ giọng, không mất khung). Trước hết tính lại mốc phụ đề:

```bash
python - <<'E'
import re
t = open('Tap-01-Nguoi-thoi-sao.srt', encoding='utf-8').read()
def f(m):
    h, mi, s, ms = map(int, m.groups()); v = round((h*3600000 + mi*60000 + s*1000 + ms) / 1.25)
    return f"{v//3600000:02d}:{v//60000%60:02d}:{v//1000%60:02d},{v%1000:03d}"
open('Tap-01-Nguoi-thoi-sao-1.25x.srt', 'w', encoding='utf-8', newline='\n').write(re.sub(r'(\d\d):(\d\d):(\d\d),(\d{3})', f, t))
E
ffmpeg -itsscale 0.8 -i $n.mp4 -i $n.mp4 -i $n-1.25x.srt -map 0:v:0 -map 1:a:0 -map 2:0 -c:v copy -af atempo=1.25 -c:a aac -b:a 192k -c:s mov_text -metadata:s:a:0 language=vie -metadata:s:s:0 language=vie -movflags +faststart $n-1.25x.mp4
cd ../07-Animation
```

Tốc độ khác: đổi `1.25`, và `itsscale` bằng 1 chia tốc độ.

## Sửa một phần

| Sửa gì | Làm lại |
|---|---|
| Lời thoại | 3 (`canh.py`, `thoai`) → 4 → 5 → 7 → 8 cho cảnh đó |
| Diễn xuất, vị trí, máy quay | 5 → 7 → 8 cho cảnh đó |
| Tạo hình, bối cảnh | 2 → 5 → 7 → 8 cho các cảnh dùng tới |
| Nhạc, tiếng động | `python tron.py Cxx` → `python hau_ky.py canh Cxx <thư mục khung>/Cxx` → 8 |

**Trước khi render lại một cảnh, xóa thư mục khung của cảnh đó** (`Khung/Cxx`), nếu không khung cũ được giữ lại.

## Bài học từ Tập 1

- Duyệt kịch bản và tạo hình sớm: sửa sau khi render tốn hàng giờ.
- Đường dẫn ảnh đầu ra đưa cho Blender phải là đường dẫn đầy đủ.
- Mỗi tiến trình Blender chỉ dựng một cảnh.
- Giữ thư mục khung ở nơi không bị dọn tự động cho đến khi chốt phim.
