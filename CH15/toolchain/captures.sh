#!/bin/bash
# Pictures for the report: GTKWave windows, diagrams, notebook output. Needs the results of run.py CH15.
S=$(python3 -c "
import importlib.util as u; s=u.spec_from_file_location('t','CH15/tests.py'); t=u.module_from_spec(s); s.loader.exec_module(t); print(*t.SRC, *t.TB)"); c=evidence/CH15/captures; W=common/scripts/clean_wave.sh; V=clk,sv,ia,stall,fa,fb,sld,cv,cpc,we,rd,wb
PLUS=+SUITE=golden bash $W CH15 tb_hazard $c/gtkwave_golden.png $V 0:100000 $S &
PLUS=+SUITE=isa bash $W CH15 tb_hazard $c/gtkwave_load_use.png $V 230000:340000 $S &
dot -Tpng -Gdpi=110 CH15/logic_diagram.dot -o $c/logic_diagram.png; dot -Tpng -Gdpi=110 CH15/selected_hds/HDS-DH-026.dot -o $c/hds_dh_026.png; wait
n() { python3 common/scripts/shot.py term $c/$2 "cd CH15/notebook && python3 $1.py"; }
n NB15-003 nb15_003.png & n NB15-004 nb15_004.png & n HDS15-001 hds15_001.png & wait
