#!/usr/bin/env python3
"""Real screenshots from a virtual display.
  shot.py term OUT.png "command"            run the command in xterm and capture the window
  shot.py wave OUT.png FILE.vcd sig1,sig2   open the VCD in GTKWave with these signals and capture it.
                                            optional: t0:t1 (VCD units) and marker time"""
import os, re, subprocess, sys, tempfile, time
from PIL import Image, ImageGrab, ImageChops
kind, out = sys.argv[1:3]; disp = f":{100 + os.getpid() % 800}"
W, H = (1000, 760) if kind == "term" else (1280, 120 + 21 * (sys.argv[4].count(",") + 1))
xs = subprocess.Popen(["Xvfb", disp, "-screen", "0", f"{W}x{H}x24"], stderr=subprocess.DEVNULL); time.sleep(1)
env = dict(os.environ, DISPLAY=disp, GDK_BACKEND="x11"); env.pop("WAYLAND_DISPLAY", None)
if kind == "term":
    done = tempfile.mktemp(); rows = 48
    p = subprocess.Popen(["xterm", "-bg", "white", "-fg", "black", "-fa", "Liberation Mono", "-fs", "10", "-geometry", f"122x{rows}+0+0",
                          "-e", "bash", "-c", f"{sys.argv[3]}; touch {done}; sleep 60"], env=env, stderr=subprocess.DEVNULL)
    for _ in range(1400):
        if os.path.exists(done): break
        time.sleep(.25)
    time.sleep(.7)
else:
    vcd, sigs = sys.argv[3], sys.argv[4].split(",")
    txt = open(vcd).read(); names = {}; scope = []
    for l in txt.split("$enddefinitions")[0].splitlines():
        if l.strip().startswith("$scope"): scope.append(l.split()[2])
        elif l.strip().startswith("$upscope"): scope.pop()
        elif l.strip().startswith("$var"):
            q = l.split(); rng = q[5] if q[5] != "$end" else ""; names[".".join(scope + [q[4]])] = rng
    end = int(re.findall(r"^#(\d+)", txt, re.M)[-1]); import math
    t0, t1 = (int(x) for x in sys.argv[5].split(":")) if len(sys.argv) > 5 else (0, end)
    save = tempfile.mktemp(suffix=".gtkw"); zoom = -math.log2(max(1, (t1 - t0)) / 4.7); mark = sys.argv[6] if len(sys.argv) > 6 else "-1"
    L = [f'[dumpfile] "{os.path.abspath(vcd)}"', f"[timestart] {t0}", f"[size] {W} {H}", "[pos] 0 0", f"*{zoom:.6f} {mark}" + " -1" * 26, "[signals_width] 230", "[sst_expanded] 0"]
    for s in sigs:
        full = next((n for n in names if n == s or n.endswith("." + s)), None)
        if full: L += ["@22" if ":" in names[full] else "@28", full + names[full]]
    open(save, "w").write("\n".join(L) + "\n")
    p = subprocess.Popen(["gtkwave", *(["-s", str(t0), "-e", str(t1)] if t0 else []), os.path.abspath(vcd), save], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(6)
im = ImageGrab.grab(xdisplay=disp).convert("RGB")
if kind == "term":
    im = im.crop((3, 3, W - 20, H - 3)); bg = Image.new("RGB", im.size, "white"); b = ImageChops.difference(im, bg).getbbox()
    if b: im = im.crop((0, 0, min(im.width, b[2] + 12), min(im.height, b[3] + 10)))
im.save(out); p.kill(); xs.kill(); print(out, im.size)
