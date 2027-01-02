#!/bin/bash
# Pictures for the report: GTKWave windows, diagrams, tool and notebook output. Needs the results of run.py CH17.
S=$(python3 -c "
import importlib.util as u; s=u.spec_from_file_location('t','CH17/tests.py'); t=u.module_from_spec(s); s.loader.exec_module(t); print(*t.SRC, *t.TB)"); c=evidence/CH17/captures; W=common/scripts/clean_wave.sh
PLUS=+SUITE=golden bash $W CH17 tb_core17 $c/gtkwave_golden.png clk,sv,ia,fa,fb,stall,turn,halt,kill,req,mwe,addr,wd,be,st,cpc,we,rd,wb 0:180000 $S &
PLUS=+SUITE=chain bash $W CH17 tb_core17 $c/gtkwave_store.png clk,sv,ia,fa,fb,req,mwe,addr,wd,be,st,cpc,we,rd,wb 0:170000 $S &
for v in datapath state control authority full; do dot -Tpng -Gdpi=110 CH17/docs/$v.dot -o $c/view_$v.png & done; dot -Tpng -Gdpi=110 CH17/selected_hds/HDS-PI-026.dot -o $c/hds_pi_026.png; wait
python3 common/scripts/shot.py term $c/connect.png "python3 CH17/toolchain/connect_check.py" & python3 common/scripts/shot.py term $c/isa_check.png "python3 CH17/toolchain/isa_check.py" & wait
n() { python3 common/scripts/shot.py term $c/$2 "cd CH17/notebook && python3 $1.py"; }
n ISA17-001 isa17_001.png & n DBG17-001 dbg17_001.png & wait
