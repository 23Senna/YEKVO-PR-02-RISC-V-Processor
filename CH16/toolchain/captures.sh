#!/bin/bash
# Pictures for the report: GTKWave windows, diagrams, notebook output. Needs the results of run.py CH16.
S=$(python3 -c "
import importlib.util as u; s=u.spec_from_file_location('t','CH16/tests.py'); t=u.module_from_spec(s); s.loader.exec_module(t); print(*t.SRC, *t.TB)"); c=evidence/CH16/captures; W=common/scripts/clean_wave.sh; V=clk,sv,ia,stall,turn,tgt,halt,kill,cv,cpc,we,rd,wb
PLUS=+SUITE=golden bash $W CH16 tb_control $c/gtkwave_golden.png $V 0:100000 $S &
PLUS=+SUITE=isa bash $W CH16 tb_control $c/gtkwave_wait.png $V 575000:690000 $S &
dot -Tpng -Gdpi=110 CH16/logic_diagram.dot -o $c/logic_diagram.png; dot -Tpng -Gdpi=110 CH16/selected_hds/HDS-CH-026.dot -o $c/hds_ch_026.png; dot -Tpng -Gdpi=110 CH16/selected_ip/ip_boundary.dot -o $c/ip_boundary.png; wait
n() { python3 common/scripts/shot.py term $c/$2 "cd CH16/notebook && python3 $1.py"; }
n NB16-001 nb16_001.png & n NB16-002 nb16_002.png & n NB16-003 nb16_003.png & n HDS16-001 hds16_001.png & wait
