# PR-02 Bramantio - EduRV-32 portfolio, Chapters 0-18

Educational RV32I processor work for the YEKVO 4-day WBS. Profile: EduRV-32, 37 executable RV32I
instructions. FENCE, ECALL and EBREAK are deferred.

## Setup

1. Install Docker (WSL2 on Windows) and pull the pinned image: `docker pull hpretl/iic-osic-tools:2026.12`
2. Open a shell with this folder mounted, for example:
   `docker run --rm -it -v "<this folder>:/foss/designs" hpretl/iic-osic-tools:2026.12 --skip bash`
3. `cd /foss/designs`

No other packages are needed.

## Run

| Purpose | Command |
|---|---|
| One chapter: clean, defect and repaired runs, lint, synthesis | `python3 common/scripts/run.py CH00` |
| Several chapters | `python3 common/scripts/run.py CH00 CH01 CH02` |
| Execute a chapter's notebooks | `python3 common/scripts/nb.py CH01` |
| Record tool versions | `bash common/scripts/versions.sh` |
| Code coverage of a chapter | `python3 common/scripts/coverage.py CH01` |
| Check the day manifests | `python3 common/scripts/day_manifest.py --check 1 2 3 4` |
| FPGA build, then simulation of the netlists | `bash CH18/fpga/build.sh`, `bash CH18/fpga/gate.sh` |
| Vivado build for the Arty A7-100T (Windows, Git Bash) | `bash CH18/fpga/arty.sh`, `bash CH18/fpga/arty_gate.sh`, `python CH18/fpga/arty_report.py` |
| Pack large wave files after a run (GTKWave opens .vcd.gz) | `bash common/scripts/pack_waves.sh CH15 CH16 CH17 CH18` |
| Check the release files | `python3 common/scripts/release.py --check` |

Expected: every line ends in PASS and the last line is `OVERALL PASS`. Exit code 0 means pass.
Results are written to `evidence/CHxx/`.

## Layout

- `CHxx/`: answers, predictions, notebooks, models, RTL, testbenches, confidence check
- `requirements/`: interface tables, HDS, decision records, traceability, task status
- `evidence/`: commands, versions, hashes, logs, waveforms, captures
- `final/`: P0/P1 ledger and release evidence (Day 4)
- `common/`: shared scripts and testbench helpers
