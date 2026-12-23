#!/bin/bash
# Thu một lần: ./long-tieng.sh <lần>
cd "$(dirname "$0")"; export PYTHONUTF8=1 HF_HUB_OFFLINE=1; R=../../../..
V="$(cygpath -m "$(pwd)/../05-Am-thanh/Thu-dien")"
python long_tieng.py viec $1
"/e/01 Project/yoiut/.venv-vieneu/Scripts/python.exe" -I -X utf8 $R/05-Cong-cu/fairy-tale-video/vieneu_job.py "$V/viec-nguoi-lon.json" 2>&1 | grep -E "FAIL"
grep -q out "$V/viec-tre-em.json" && $R/05-Cong-cu/OmniVoice/.venv/Scripts/python.exe long_tieng.py omni $1 2>&1 | tail -2
"/e/01 Project/yoiut/.venv/Scripts/python.exe" long_tieng.py nghe $1 0 1 2>&1 | tail -3
python long_tieng.py soat
