#!/bin/bash
# Dùng: bash dung.sh D ten-file.mp4   (D = giọng Dang Pham, P = giọng Linh Phuong)
set -e
cd "$(dirname "$0")"; v=$1; out=$2; mkdir -p "w$v" bs/scripts
ln -sfn "$PWD/../vlog-vuon-que/assets" bs/assets
# bản build của skill, thêm chỉnh màu nhẹ
sed 's/\[{prev}\]ass=c.ass/[{prev}]eq=saturation=1.07:contrast=1.03,ass=c.ass/' ../vlog-vuon-que/scripts/build.py > bs/scripts/build.py
python3 sync.py "$v"
python3 bs/scripts/build.py "plan_$v.json" "$PWD/base_$v.mp4" --work "$PWD/w$v"
python3 mix.py "$v" "$out"
