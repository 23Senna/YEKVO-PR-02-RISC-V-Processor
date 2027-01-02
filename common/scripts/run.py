#!/usr/bin/env python3
"""Chapter regression runner: clean PASS -> injected defect FAIL -> repaired PASS.

Usage: python3 common/scripts/run.py CH01 [CH02 ...]     (inside IIC-OSIC-TOOLS)
Each chapter describes its tests in CHxx/tests.py. Jobs run in parallel, each in its own
temporary directory, so an injected defect never touches the real source files.
"""
import atexit, csv, hashlib, importlib.util, os, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "common/scripts"))
WORKERS = 6

def sh(cmd, cwd, timeout=240):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout + r.stderr

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def pairs(mu): return list(zip(mu["old"], mu["new"])) if isinstance(mu["old"], (list, tuple)) else [(mu["old"], mu["new"])]

def workdir(ch, t, mutant=None):
    d = Path(tempfile.mkdtemp(prefix="ed_"))
    for f in t["src"] + t["tb"] + t.get("sva", []):
        dst = d / f; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / f, dst)
    shutil.copy(ROOT / "common/tb/tb_common.svh", d)
    v = ROOT / "evidence" / ch / "vectors"
    if v.exists(): os.symlink(v, d / "vec")
    if mutant:
        p = d / mutant["file"]; s = p.read_text()
        for old, new in pairs(mutant):
            n = s.count(old)
            if n != 1: raise SystemExit(f"{t['id']} mutant {mutant['name']}: pattern found {n} times")
            s = s.replace(old, new)
        p.write_text(s)
    return d

def pycheck(ch, t, mutant=None):
    """A Python check runs in a copy of the chapter; the rest of the project is linked. Exit code 0 = PASS."""
    d = Path(tempfile.mkdtemp(prefix="ed_")); t0 = time.time()
    try:
        for p in ROOT.iterdir():
            if p.name not in (ch, "evidence"): os.symlink(p, d / p.name)
        shutil.copytree(ROOT / ch, d / ch, ignore=shutil.ignore_patterns("__pycache__", "*.ipynb")); (d / "evidence" / ch).mkdir(parents=True)
        for p in (ROOT / "evidence").iterdir():
            if p.name != ch: os.symlink(p, d / "evidence" / p.name)
        for f in t.get("need", []): shutil.copy(ROOT / f, d / f)   # saved results that this check reads
        if mutant:
            assert mutant["file"].startswith(ch + "/"), "only copied files may get a defect"
            p = d / mutant["file"]; s = p.read_text(encoding="utf-8")
            for old, new in pairs(mutant):
                n = s.count(old)
                if n != 1: raise SystemExit(f"{t['id']} mutant {mutant['name']}: pattern found {n} times")
                s = s.replace(old, new)
            p.write_text(s, encoding="utf-8")
        rc, out = sh(t["py"], d)
        if rc == 0 and not mutant:
            for f in t.get("keep", []): shutil.copy(d / f, ROOT / f)
        return dict(verdict="PASS" if rc == 0 else "FAIL", log=out.strip(), cmd=" ".join(t["py"]), sec=time.time() - t0, note=(out.strip().splitlines() or [""])[-1])
    finally: shutil.rmtree(d, ignore_errors=True)

BUILDS, GUARD = {}, threading.Lock()

def build(cmd, d, files):
    """Equal command and equal file contents give the same program, so it is built once and then started again for every test."""
    key = hashlib.sha256("\0".join([*cmd, *(f + "\0" + sha(d / f) for f in files)]).encode()).hexdigest()
    with GUARD: b = BUILDS.setdefault(key, dict(lock=threading.Lock()))
    with b["lock"]:
        if "rc" not in b:
            b["dir"] = Path(tempfile.mkdtemp(prefix="edb_")); atexit.register(shutil.rmtree, b["dir"], True)
            for f in files: (b["dir"] / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(d / f, b["dir"] / f)
            b["rc"], b["out"] = sh(cmd, b["dir"])
    return b["rc"], b["out"], b["dir"]

def simulate(ch, t, tool, mutant=None, keep=None):
    if t.get("py"): return pycheck(ch, t, mutant)
    d = workdir(ch, t, mutant); t0 = time.time(); files = list(dict.fromkeys(t["src"] + t.get("sva", []) + t["tb"])) + ["tb_common.svh"]
    try:
        if tool == "icarus":
            (d / "f.cmd").write_text("+timescale+1ns/1ps\n" + "\n".join(t["src"] + t["tb"]) + "\n")
            cmd = ["iverilog", "-g2012", "-I.", "-s", t["top"], "-o", "simv", "-c", "f.cmd"]
            rc, out, b = build(cmd, d, files + ["f.cmd"]); run = ["vvp", "simv"] + (["+VCD"] if keep else []) + t.get("plus", [])   # waveform only when it is saved
        else:
            cmd = ["verilator", "--binary", "--timing", "--assert", "--timescale", "1ns/1ps", "-Wno-fatal", "-Wno-lint",
                   "-Wno-style", "-I.", "--top-module", t["top"], "-o", "simv"] + t["src"] + t.get("sva", []) + t["tb"]
            rc, out, b = build(cmd, d, files); run = ["./obj_dir/simv"] + t.get("plus", [])
            if rc == 0: out = ""
        if rc == 0:
            rc, o2 = sh([str(b / x) if x.endswith("simv") else x for x in run], d); out += o2; built = True
        else: built = False
        out = "\n".join(l for l in out.splitlines() if not re.match(r"VCD info|- S i m|- Verilator", l))
        ok = rc == 0 and built and bool(re.search(r"^(RESULT )?PASS", out, re.M)) and not re.search(r"RESULT FAIL|MISMATCH|%Error|^ERROR|FATAL", out, re.M)
        verdict = "PASS" if ok else ("FAIL" if built else "BUILD-ERROR")
        if ok and not mutant and tool == "icarus":
            for f in t.get("keep", []): shutil.copy(d / f, ROOT / "evidence" / ch / f)
        if keep and (d / "wave.vcd").exists(): shutil.copy(d / "wave.vcd", keep)
        return dict(verdict=verdict, log=out.strip(), cmd=" ".join(cmd) + " && " + " ".join(run), sec=time.time() - t0)
    finally: shutil.rmtree(d, ignore_errors=True)

def lint(ch, t):
    d = workdir(ch, t)
    try:
        cmd = ["verilator", "--lint-only", "-Wall", "-Wno-DECLFILENAME", "--timescale", "1ns/1ps", "--top-module", t["synth"]] + t["src"]
        rc, out = sh(cmd, d); warn = out.count("%Warning")
        return dict(verdict="PASS" if rc == 0 else "FAIL", log=out.strip() or "no warnings", cmd=" ".join(cmd), note=f"{warn} warnings")
    finally: shutil.rmtree(d, ignore_errors=True)

def synth(ch, t):
    d = workdir(ch, t)
    try:
        s = (f"read_verilog -sv {' '.join(t['src'])}; hierarchy -check -top {t['synth']}; proc; "
             "select -assert-none t:$dlatch t:$adlatch t:$dlatchsr; flatten; synth -run begin:check; check -assert; tee -o stat.txt stat")
        rc, out = sh(["yosys", "-q", "-p", s], d); st = (d / "stat.txt").read_text() if (d / "stat.txt").exists() else ""
        m = re.findall(r"^\s+(\d+)\s+cells$|Number of cells:\s+(\d+)", st, re.M)
        cells = (m[-1][0] or m[-1][1]) if m else "0"
        return dict(verdict="PASS" if rc == 0 else "FAIL", log=(out + st).strip(), cmd=f'yosys -p "{s}"', note=f"0 latches, {cells} cells" if rc == 0 else "see log")
    finally: shutil.rmtree(d, ignore_errors=True)

def first_div(log):
    for l in log.splitlines():
        if re.search(r"MISMATCH|Assertion failed|FAIL a=|%Error", l): return re.sub(r"\s+", " ", l).strip()[:170]
    return ""

def run_chapter(ch):
    spec = importlib.util.spec_from_file_location("tests_" + ch, ROOT / ch / "tests.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    ev = ROOT / "evidence" / ch; ev.mkdir(parents=True, exist_ok=True); (ev / "waves").mkdir(exist_ok=True)
    log = []; rows = []; drows = []; t0 = time.time()
    for c in getattr(m, "PRE", []):
        rc, out = sh(c, ROOT); log.append(f"$ {' '.join(c)}\n{out.strip()}\n[exit {rc}]\n")
        if rc: print(out); raise SystemExit(f"{ch} preparation failed")
    with ThreadPoolExecutor(WORKERS) as ex:
        first = []
        for t in m.TESTS:
            for tool in t.get("tools", ["icarus", "verilator"]): first.append((t, ("check, " if t.get("py") else "simulation, ") + tool, ex.submit(simulate, ch, t, tool)))
            if t.get("synth") and not t.get("nosynth"): first += [(t, "lint, verilator -Wall", ex.submit(lint, ch, t))] + ([] if t.get("lintonly") else [(t, "synthesis, yosys", ex.submit(synth, ch, t))])
        for t, k, f in first:
            r = f.result(); note = r.get("note") or (re.search(r"checks=\d+", r["log"]) or [""])[0]
            rows.append((t["id"], k, r["verdict"], note)); log.append(f"=== {t['id']} | {k} | {r['verdict']}\n$ {r['cmd']}\n{r['log']}\n")
        for i, k, c in getattr(m, "POST", []):   # checks on the saved results of the clean run
            rc, out = sh(c, ROOT); rows.append((i, k, "PASS" if rc == 0 else "FAIL", (out.strip().splitlines() or [""])[-1])); log.append(f"=== {i} | {k} | {rows[-1][2]}\n$ {' '.join(c)}\n{out.strip()}\n")
        # defects start only after the clean baseline is known; the repaired run starts only after its defect run
        def defect(t, i, mu):
            vcd = ev / "waves" / f"{t['id']}_defect{i}.vcd"
            tool = mu.get("tool", "icarus")
            bad = simulate(ch, t, tool, mu, keep=vcd if i == 1 else None); good = simulate(ch, t, tool)
            return bad, good
        for t, i, mu, f in [(t, i, mu, ex.submit(defect, t, i, mu)) for t in m.TESTS for i, mu in enumerate(t.get("mutants", []), 1)]:
            bad, good = f.result(); base = all(r[2] == "PASS" for r in rows if r[0] == t["id"])
            ok = base and bad["verdict"] == "FAIL" and good["verdict"] == "PASS"
            drows.append((t["id"], mu["name"], "PASS" if base else "FAIL", bad["verdict"], good["verdict"], first_div(bad["log"]), "DETECTED" if ok else "NOT DETECTED"))
            log.append(f"=== {t['id']} | DEFECT: {mu['name']} | {bad['verdict']} (expected FAIL)\n--- {mu['file']}\n" + "".join(f"- {a}\n+ {b}\n" for a, b in pairs(mu)) + f"{bad['log']}\n"
                       f"=== {t['id']} | REPAIRED | {good['verdict']}\n{good['log']}\n")
    files = sorted({f for t in m.TESTS for f in t["src"] + t["tb"] + t.get("sva", [])})
    ver = [sh(["iverilog", "-V"], ROOT)[1].splitlines()[0], sh(["verilator", "--version"], ROOT)[1].strip(), sh(["yosys", "-V"], ROOT)[1].strip()]
    bad = [r for r in rows if r[2] != "PASS"] + [r for r in drows if r[6] != "DETECTED"]
    g = ["git", "-c", "safe.directory=*"]; rev = sh(g + ["rev-parse", "--short", "HEAD"], ROOT)[1].strip()
    dirty = sh(g + ["status", "--porcelain", *(f"{ch}/{x}" for x in ("rtl", "tb", "sva", "model", "tests.py")), "common/scripts/run.py", "common/tb"], ROOT)[1].strip()
    head = [f"# {ch} regression", f"source revision: {rev}{' with uncommitted changes' if dirty else ''}", f"command: python3 common/scripts/run.py {ch}", *ver, f"seed: {getattr(m, 'SEED', 'not used')}",
            f"clean checks: {len(rows)}, defects: {len(drows)}, unexpected results: {len(bad)}", ""]
    (ev / "regression.log").write_text("\n".join(head) + "\n" + "\n".join(log))
    (ev / "source_hashes.txt").write_text("".join(f"{sha(ROOT / f)}  {f}\n" for f in files))
    for n, h, rs in (("results.csv", ("exercise", "check", "result", "detail"), rows),
                     ("defects.csv", ("exercise", "defect", "before", "with_defect", "repaired", "first_divergence", "verdict"), drows)):
        with open(ev / n, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(h); w.writerows(rs)
    w = max(24, *(len(t["id"]) + 1 for t in m.TESTS)); print(f"{'exercise':<{w}}{'icarus':<9}{'verilator':<11}{'lint':<7}{'synthesis':<11}defects detected / repaired")
    for t in m.TESTS:
        g = {r[1].split(", ")[1].split()[0] + r[1][:1]: r[2] for r in rows if r[0] == t["id"]}; q = [r[6] == "DETECTED" for r in drows if r[0] == t["id"]]
        if t.get("py"): print(f"{t['id']:<{w}}{'python check ' + g.get('pythonc', '-'):<38}{sum(q)}/{len(q)}"); continue
        print(f"{t['id']:<{w}}{g.get('icaruss', '-'):<9}{g.get('verilators', '-'):<11}{g.get('verilatorl', '-'):<7}{g.get('yosyss', '-'):<11}{sum(q)}/{len(q)}")
    print(f"{ch}: clean {sum(r[2] == 'PASS' for r in rows)}/{len(rows)} PASS | defects detected and repaired {sum(r[6] == 'DETECTED' for r in drows)}/{len(drows)} | {time.time() - t0:.0f} s")
    for r in bad: print("  UNEXPECTED", r)
    return not bad

if __name__ == "__main__":
    res = [run_chapter(c) for c in sys.argv[1:]]
    print("OVERALL", "PASS" if all(res) else "FAIL"); sys.exit(0 if all(res) else 1)
