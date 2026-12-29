#!/bin/bash
# Host side: update status, manifest and the Word report, then commit this chapter. Usage: finish.sh CHxx "message" CH00 CH01 ...
c=$1; m=$2; shift 2
python common/scripts/status.py $c && python common/scripts/manifest.py $c && python common/scripts/front.py "$@" &&
node ../../../Tools/report/build_report.js . DAY1_Report.docx common/report/front.md $(for x in "$@"; do echo $x/REPORT.md; done) $(ls common/report/closing.md 2>/dev/null) &&
git add $c evidence/$c requirements common DAY1_Report.docx 2>/dev/null; git commit -q -m "$m" && git log --oneline | head -1
