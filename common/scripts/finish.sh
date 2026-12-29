#!/bin/bash
# Host side: update status, manifest and both Word reports, then commit this chapter. Usage: finish.sh CHxx "message" CH00 CH01 ...
c=$1; m=$2; shift 2
python common/scripts/status.py $c && python common/scripts/manifest.py $c &&
bash common/scripts/build_word.sh "$@" &&
git add $c evidence/$c requirements common DAY1_Report.docx DAY1_Laporan.docx 2>/dev/null; git commit -q -m "$m" && git log --oneline | head -1
