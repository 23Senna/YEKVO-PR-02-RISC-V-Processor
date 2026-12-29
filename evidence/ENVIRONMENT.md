# Environment Record

Checked: 2026-12-29

## Host

| Item | Value |
|---|---|
| OS | Windows 11 Pro 10.0.26300 |
| CPU / RAM | Intel Core i7-11370H, 8 threads / 15.7 GB |
| Free disk | C: 50.6 GB, D: 104.9 GB, E: 98.7 GB |
| Git | 2.55.0.windows.5 |
| Python (Windows) | 3.11.9, without pytest or Jupyter |

## Vivado - PASS

| Check | Result |
|---|---|
| Location | `E:\AMD-Tools\2025.2.1\Vivado` (`vivado` is on PATH) |
| Version | 2025.2.1 |
| Simulation (`xvlog`, `xelab`, `xsim`) | PASS: self-checking AND gate, all four input rows |
| Synthesis (`synth_design`) | PASS: same gate, part `xc7a35tcpg236-1` |
| Installed device families | Artix-7, Kintex-7, Spartan-7 and their low-power/automotive variants (429 parts) |

Not checked: implementation, timing, bitstream generation, cable drivers, a physical board.
Zynq, UltraScale and other families are **not** installed, so a board using them needs extra device files.

## IIC-OSIC-TOOLS - PASS

| Item | Value |
|---|---|
| WSL2 / Docker Desktop | 3.0.5 / 4.103.0 (engine 29.10.2) |
| Image | `hpretl/iic-osic-tools:2026.12`, 17 GB on disk |
| Digest | `sha256:2a21dd4f866df8b10a2ec1754348306339087e0315be6b7915a699a2aa869c19` |
| Container | `yekvo-iic-osic-tools` |
| Project folder | `D:\Documents\YEKVO-RTL` appears as `/foss/designs` (writable) |
| Launcher | `Tools\start-iic-osic-tools.bat` (Docker Desktop must be running) |
| Launcher repository | `Tools\iic-osic-tools`, commit `e780a13` |

| Tool | Version | Check |
|---|---|---|
| Icarus Verilog | 14.0 (devel) s20260301-1515-g8e688c34-dirty | PASS: correct AND gate passes, OR defect is detected |
| Verilator | 5.054 | PASS: builds and simulates the same test |
| Yosys | 0.71 | PASS: synthesizes the gate |
| RISC-V GCC | 16.1.0, `riscv64-unknown-elf-gcc` | PASS: `add x7,x5,x12` gives `00C283B3` with `-march=rv32i` |
| Python / pytest | 3.12.3 / 9.2.0 | PASS |
| Jupyter | installed | PASS: command runs; no notebook opened |
| GTKWave | installed | PASS: opened a waveform file on the desktop and stayed open |
| Git (container) | 2.43.0 | version only |

Repeat the check inside the container: `bash /foss/designs/Tools/env-check/check.sh`
