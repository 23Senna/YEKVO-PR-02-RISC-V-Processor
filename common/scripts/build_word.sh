#!/bin/bash
# Host side: build the English and the Indonesian Day 1 Word reports. Usage: build_word.sh CH00 CH01 ...
B=../../../Tools/report/build_report.js
python common/scripts/split_lang.py "$@" closing && python common/scripts/check_outline.py "$@" && python common/scripts/check_id.py "$@" && python common/scripts/front.py "$@" || exit 1
en=(common/report/front.md); id=(common/report/front.id.md)
for c in "$@"; do en+=($c/REPORT.md); id+=($c/REPORT.id.md); done
[ -f common/report/closing.md ] && en+=(common/report/closing.md) && id+=(common/report/closing.id.md)
node $B . DAY1_Report.docx "${en[@]}" && node $B --id . DAY1_Laporan.docx "${id[@]}"
