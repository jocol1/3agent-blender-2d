#!/bin/bash
# Xuất tập phim. Chạy lại được: khung đã render thì bỏ qua (muốn vẽ lại cảnh nào thì xóa thư mục khung của cảnh đó).
#   ./xuat.sh dung [C01 C02...]         dựng .blend từ kịch bản + giọng, trộn tiếng
#   ./xuat.sh render <thư mục khung> C01 C02...   render + ghép lần lượt
#   ./xuat.sh tap                       phụ đề + phim hoàn chỉnh
cd "$(dirname "$0")"; export PYTHONUTF8=1; R=../../../..
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; V=$1; shift
ALL="C01 C02 C03 C04 C05 C06 C07 C08 C09 C10"
if [ $V = dung ]; then
  one(){ "$B" -b $R/04-Thu-nghiem/Blender-2D/khoi-dau-2D.blend --python-exit-code 1 --python dung.py -- dung $1 2>&1 | grep -E "DUNG|Error|line " | sed "s/^/$1: /"; python tron.py $1; }
  export -f one; export B R
  echo ${@:-$ALL} | tr ' ' '\n' | xargs -P 3 -I{} bash -c "one {}"
elif [ $V = render ]; then
  K=$1; shift
  for c in $@; do
    mkdir -p "$K/$c"
    python -c "import json,sys;json.dump(json.load(open('../02-Phan-canh/$c.json',encoding='utf-8'))['khung'],open(sys.argv[1],'w'))" "$K/$c.json"
    for lan in 1 2 3; do
      "$B" -b Canh/$c.blend --python-exit-code 1 --python dung.py -- render "$K/$c" "$K/$c.json" 2>&1 | grep -E "XONG|Error|Traceback"
      python hau_ky.py canh $c "$K/$c" && break
    done
  done
elif [ $V = tap ]; then
  python hau_ky.py tap
  cd ../08-Hau-ky; O=../09-Thanh-pham; mkdir -p $O
  LOUD=$(ffmpeg -hide_banner -f concat -safe 0 -i ghep.txt -vn -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | grep -E '^[[:space:]]*"')
  g(){ echo "$LOUD" | grep "\"$1\"" | grep -oE -- '-?[0-9]+\.[0-9]+'; }
  AF="loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000"
  ffmpeg -y -v error -f concat -safe 0 -i ghep.txt -i nguoi-thoi-sao.srt -map 0:v -map 0:a -map 1 -c:v copy -af "$AF" -c:a aac -b:a 192k -c:s mov_text -metadata:s:s:0 language=vie -metadata:s:a:0 language=vie -metadata title="Ba thợ săn - Tập 1: Người thổi sáo" -movflags +faststart $O/Tap-01-Nguoi-thoi-sao.mp4
  cp nguoi-thoi-sao.srt $O/Tap-01-Nguoi-thoi-sao.srt
  ffprobe -v error -show_entries format=duration,size -of csv=p=0 $O/Tap-01-Nguoi-thoi-sao.mp4
fi
