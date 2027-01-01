"""Mini-project: processor documentation baseline at the frozen Chapter 11 revision, in the folder structure of Appendix C.
Every tracked file belongs to one family. A family without files must say why. The files stay where they are; the baseline registers them."""
import re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "CH12/model"))
from intake import write
BASE = "d6a84c8"; OUT = ROOT / "CH12/BIBC_INPUT_PACK"
git = lambda *a: subprocess.run(["git", "-c", "safe.directory=*", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout
# folder: (status, layer, file pattern, scope note)
FAMILY = {
 "00_manifest": ("present", "-", None, "Inventory, source register and checksums of this baseline."),
 "01_normative": ("outside the repository", "1 Normative", None, "RISC-V unprivileged ISA (public) and the course book (licensed, not copied). The edition of the ISA document was never recorded: open gap."),
 "02_product_system": ("not available", "2 Project", None, "No written user need exists for EduRV-32. The book gives a learning example, not a product requirement. Nothing was invented."),
 "03_architecture": ("present", "2 Project", r"requirements/adr/|\.dot$", "Decision records and diagrams. All decision records of Chapter 11 are proposals."),
 "04_hds_interfaces": ("present", "2 Project", r"requirements/(hds|interfaces)/", "Hardware requirements and interface tables of Chapters 1 to 11."),
 "05_models": ("present", "3 Executable", r"/model/|predictions\.md$|evidence/.*/vectors/|trace_\w+_ref\.csv$", "Python reference models, predictions written before the runs, test vectors and reference traces."),
 "06_implementation": ("present", "4 Implementation", r"/rtl/", "SystemVerilog of Chapters 0 to 11."),
 "07_verification": ("present", "5 Evidence", r"/(tb|sva|notebook|toolchain)/|common/tb/|tests\.py$|common/scripts/|\.sh$|^evidence/", "Testbenches, assertions and scripts, and the results that they produced. Testbenches and assertions themselves are layer 3."),
 "08_firmware": ("deferred", "4 Implementation", None, "Only short test programs exist. They are registered as verification files. Startup code and drivers come in later chapters."),
 "09_asic": ("not yet available", "5 Evidence", None, "Only generic synthesis was done. There is no cell library, timing analysis or layout."),
 "10_prototype_silicon": ("not yet available", "5 Evidence", None, "No FPGA board and no chip was tested."),
 "11_manufacturing_lifecycle": ("not applicable", "-", None, "This is a course core. It is not manufactured."),
 "12_governance": ("present", "2 Project", r"requirements/[\w]+\.(md|csv)$|ip_manifest\.md$|open_limitations\.md$|\.git(ignore|attributes)$|README", "Change control, task status, progress and IP manifests. An independent review by a second person is open."),
 "13_student_analysis": ("present", "-", r"REPORT|answers\.md$|engineering_notebook\.md$|confidence_check\.md$|common/report/|\.docx$", "Reports and written answers. They are analysis, not project truth."),
}
SCOPE = re.compile(r"^(requirements|CH\d\d|evidence|common)/|^README|^\.git|\.docx$")   # personal records of the participant are outside the scope

def register():
    last = {}; cur = None
    for l in git("log", "--format=@%h %cs", "--name-only", BASE).splitlines():
        if l.startswith("@"): cur = l[1:].split()
        elif l and l not in last: last[l] = cur
    rows = []; bad = []
    for l in git("ls-tree", "-r", "-l", BASE).splitlines():
        meta, f = l.split("\t"); _, _, blob, size = meta.split()
        if not SCOPE.search(f): continue
        fam = [k for k, v in FAMILY.items() if v[2] and re.search(v[2], f)]
        if "13_student_analysis" in fam: fam = ["13_student_analysis"]
        elif "05_models" in fam: fam = ["05_models"]
        elif "03_architecture" in fam and f.startswith("evidence/"): fam = ["07_verification"]
        if len(fam) != 1: bad.append(f"{f}: families {fam}"); continue
        rows.append(dict(id=f"BL-{len(rows) + 1:04d}", file=f, bytes=int(size), git_blob=blob, revision=last[f][0], date=last[f][1], family=fam[0], layer=FAMILY[fam[0]][1]))
    return rows, bad

if __name__ == "__main__":
    rows, bad = register(); n = {k: sum(r["family"] == k for r in rows) for k in FAMILY}
    for k, (status, layer, pat, note) in FAMILY.items():
        if (status == "present") != (n[k] > 0) and k != "00_manifest": bad.append(f"{k}: status {status}, files {n[k]}")
        d = OUT / k; d.mkdir(parents=True, exist_ok=True); g = {}
        for r in rows:
            if r["family"] == k: p = r["file"].split("/"); q = "/".join(p[:-1]) or "."; g[q] = g.get(q, 0) + 1
        (d / "SCOPE.md").write_text(f"# {k}\n\n| Field | Content |\n|---|---|\n| Status | {status} |\n| Layer | {layer} |\n| Scope | {note} |\n| Registered files | {n[k]} |\n" + ("\n| Folder | Files |\n|---|---|\n" + "".join(f"| {a} | {b} |\n" for a, b in sorted(g.items())) if g else ""), encoding="utf-8", newline="\n")
    m = OUT / "00_manifest"; write(rows, m / "document_inventory.csv", ("id", "file", "bytes", "git_blob", "revision", "date", "family", "layer"))
    (m / "checksum_manifest.txt").write_text("".join(f"{r['git_blob']}  {r['file']}\n" for r in rows), newline="\n")
    (m / "source_register.md").write_text(f"# Source register\n\nBaseline revision: {BASE} (Chapter 11 release). Checksums are Git blob hashes. Each file has the revision and date of its last change.\n\n| Family | Status | Layer | Files |\n|---|---|---|---|\n" + "".join(f"| {k} | {v[0]} | {v[1]} | {n[k]} |\n" for k, v in FAMILY.items()), encoding="utf-8", newline="\n")
    for b in bad[:10]: print("MISMATCH", b)
    print(f"{'FAIL' if bad else 'PASS'} registered files={len(rows)} families={len(FAMILY)} with files={sum(v > 0 for v in n.values())} explained without files={sum(v == 0 for v in n.values()) - 1}"); sys.exit(bool(bad))
