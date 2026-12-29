#!/bin/bash
# Host side: update status, rebuild the Word report, commit. Usage: finish.sh CHxx "message" CH00 CH01 ...
c=$1; m=$2; shift 2
python common/scripts/status.py $c && python common/scripts/front.py "$@" &&
node ../../../Tools/report/build_report.js . DAY1_Report.docx common/report/front.md $(for x in "$@"; do echo $x/REPORT.md; done) &&
git add -A && git commit -q -m "$m" && git log --oneline | head -1
