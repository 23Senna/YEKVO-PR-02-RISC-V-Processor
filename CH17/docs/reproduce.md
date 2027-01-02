# CH17 how to reproduce the package

Needed: Docker with the image hpretl/iic-osic-tools:2026.12 and this repository. All commands start in PR-02 inside the container.

| Step | Command | Expected |
|---|---|---|
| 1 | python3 CH17/toolchain/package.py --check | all checksums equal |
| 2 | python3 common/scripts/run.py CH17 | OVERALL PASS, 41 clean checks, 54 defects detected and repaired |
| 3 | cd CH17/notebook && python3 DBG17-001.py | one wrong wire: FAIL at commit, golden program, cycle 5, rd expected 2, actual 3 |

Result of another person: OPEN. Write name, date, output of the three steps and every difference here.
