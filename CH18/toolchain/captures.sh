#!/bin/bash
# Pictures for the report: GTKWave windows, diagram, tool and notebook output. Needs the results of run.py CH18 and CH18/fpga/build.sh.
S=$(python3 -c "
import importlib.util as u; s=u.spec_from_file_location('t','CH18/tests.py'); t=u.module_from_spec(s); s.loader.exec_module(t); print(*t.SOC, 'CH18/tb/tb_soc.sv')"); c=evidence/CH18/captures; W=common/scripts/clean_wave.sh
PLUS=+SUITE=char bash $W CH18 tb_soc $c/gtkwave_char.png clk,rst_n,ia,cpc,st,req,we,addr,be,wd,rdat,sram,suart,none,take,busy,tx 0:520000 $S &
PLUS=+SUITE=mem bash $W CH18 tb_soc $c/gtkwave_ram.png clk,req,we,addr,be,wd,rdat,sram,suart,none 20000:190000 $S &
dot -Tpng -Gdpi=110 CH18/docs/architecture.dot -o $c/architecture.png; wait
T() { python3 common/scripts/shot.py term $c/$1 "$2"; }
T map.png "python3 CH18/toolchain/map_check.py" & T fpga.png "cat evidence/CH18/fpga/timing.csv evidence/CH18/fpga/gate_arty.log evidence/CH18/fpga/gate_ulx3s.log" & T model18_001.png "cd CH18/notebook && python3 MODEL18-001.py" & T fail18_001.png "cd CH18/notebook && python3 FAIL18-001.py" & wait
