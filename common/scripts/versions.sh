#!/bin/bash
# Tool-version evidence (book section 0.4.1). Run inside the container.
q(){ printf '$ %s\n' "$*"; "$@" 2>&1 | head -${N:-1}; }
q git --version; q python3 --version; q iverilog -V; q vvp -V; q yosys -V; q verilator --version
q python3 -m pytest --version; q riscv64-unknown-elf-gcc --version; q uname -srm; N=2 q cat /etc/os-release
