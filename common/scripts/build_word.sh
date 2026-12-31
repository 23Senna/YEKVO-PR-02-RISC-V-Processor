#!/bin/bash
# Host side: build the English and the Indonesian Word report of one day. Usage: build_word.sh CH00 CH01 ...
B=../../../Tools/report/build_report.js
read -r day closing < <(python common/scripts/days.py $1 | tr -d "\r")
python common/scripts/split_lang.py "$@" $closing && python common/scripts/check_outline.py "$@" && python common/scripts/check_id.py "$@" && python common/scripts/front.py "$@" || exit 1
en=(common/report/front.md); id=(common/report/front.id.md)
for c in "$@"; do en+=($c/REPORT.md); id+=($c/REPORT.id.md); done
en+=(common/report/$closing.md); id+=(common/report/$closing.id.md)
node $B . DAY${day}_Report.docx "${en[@]}" && node $B --id . DAY${day}_Laporan.docx "${id[@]}"
