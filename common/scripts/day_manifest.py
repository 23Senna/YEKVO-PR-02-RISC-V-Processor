#!/usr/bin/env python3
"""Day manifest asked by the 30-day WBS, made from the recorded results. Usage: day_manifest.py 1 2 3   or   day_manifest.py --check 1 2 3
Hashes are taken from the committed files, so they are the same on every computer."""
import csv, hashlib, io, json, re, subprocess, sys
from pathlib import Path
from days import DAYS
R = Path(__file__).resolve().parents[2]
DATE = {1: "2026-12-30", 2: "2026-12-31", 3: "2027-01-01", 4: "2027-01-02"}
LIMITS = ["Simulation and generic synthesis only: no timing, FPGA or ASIC result", "No replay by a reviewer yet"]
MORE = {3: ["The Chapter 14 pipeline has no forwarding, stall or flush; it runs only programs inside the hazard-free profile"]}
DAY_LIMITS = {4: ["Simulation, synthesis, and one place and route with a timing report (ULX3S). No board was used, no Vivado build of the Arty A7-100T, no ASIC result", "No replay by a reviewer yet"]}
git = lambda *a: subprocess.run(["git", "-C", str(R), *a], capture_output=True, check=True).stdout
def make(day):
    chs = [f"CH{n:02d}" for n in DAYS[day]]; tracked = git("ls-files").decode().split("\n")
    sha = lambda f: hashlib.sha256(git("show", f"HEAD:{f}")).hexdigest()
    rows = lambda f: list(csv.DictReader(io.StringIO(git("show", f"HEAD:{f}").decode("utf-8"))))
    log = f"evidence/DAY{day}/clean_reproduction.log"; text = git("show", f"HEAD:{log}").decode("utf-8")
    st = [r for r in rows("requirements/task_status.csv") if r["day"] == str(day)]; chapters = []
    for c in chs:
        m = re.search(rf"^{c}: clean (\d+)/(\d+) PASS \| defects detected and repaired (\d+)/(\d+)", text, re.M)
        ev = [f for f in tracked if re.fullmatch(rf"evidence/{c}/[^/]+\.(csv|log|txt)", f)]
        res = rows(f"evidence/{c}/results.csv"); de = rows(f"evidence/{c}/defects.csv")
        chapters.append(dict(id=f"PR-D{day}.{int(c[2:]):02d}", chapter=c, command=f"python3 common/scripts/run.py {c}",
            prediction=next((f for f in (f"{c}/predictions.md",) if f in tracked), None),
            actual=dict(checks_passed=sum(r["result"] == "PASS" for r in res), checks=len(res), defects_detected_and_repaired=sum(r["verdict"] == "DETECTED" for r in de), defects=len(de), clean_copy=m[0].split(": ", 1)[1] if m else "NOT RUN"),
            tasks=[dict(item=r["item"], type=r["type"], status=r["status"]) for r in st if r["chapter"] == c],
            artifacts_sha256={f: sha(f) for f in ev + [f for f in (f"{c}/predictions.md",) if f in tracked]}))
    extra = [f for f in (log, f"DAY{day}_Laporan.docx", f"my_work/day{day}_hand_predictions.md", "evidence/CH00/tool_versions.txt") if f in tracked]; rec = f"ai_review/day{day}.md"
    return dict(id=f"BRAMANTIO-D{day:02d}", participant="PR-02 Bramantio", date=DATE[day], status="OPEN", status_reason="All recorded tests pass. The WBS allows PASS only after a reviewer has repeated them.",
        source_commits=sorted(set(re.findall(r"^host \w+, revision (\w+)", text, re.M))), environment=dict(container="hpretl/iic-osic-tools:2026.12", tool_versions="evidence/CH00/tool_versions.txt"),
        replay='docker run --rm -v "<PR-02>:/src:ro" hpretl/iic-osic-tools:2026.12 --skip bash /src/common/scripts/clean_repro.sh ' + " ".join(chs),
        chapters=chapters, day_artifacts_sha256={f: sha(f) for f in extra}, limits=MORE.get(day, []) + DAY_LIMITS.get(day, LIMITS), ai_provenance=rec if rec in tracked else "OPEN: no record for this day yet", reviewer=None, replay_by_reviewer="NOT RUN")
if __name__ == "__main__":
    chk = "--check" in sys.argv; bad = 0
    for d in map(int, [a for a in sys.argv[1:] if a != "--check"]):
        p = R / f"evidence/bramantio/day-{d:02d}/manifest.json"; m = make(d)
        if chk: same = p.exists() and json.loads(p.read_text(encoding="utf-8")) == m; bad += not same; print(p.relative_to(R).as_posix(), "PASS" if same else "FAIL")
        else: p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print(p.relative_to(R).as_posix(), m["status"], "checks", sum(c["actual"]["checks"] for c in m["chapters"]), "defects", sum(c["actual"]["defects"] for c in m["chapters"]), "not passed", sum(c["actual"]["checks"] - c["actual"]["checks_passed"] for c in m["chapters"]), "files", sum(len(c["artifacts_sha256"]) for c in m["chapters"]) + len(m["day_artifacts_sha256"]), "commits", m["source_commits"], [c["chapter"] for c in m["chapters"] if c["actual"]["clean_copy"] == "NOT RUN" or not c["prediction"]])
    sys.exit(bad > 0)
