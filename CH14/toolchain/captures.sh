#!/bin/bash
# Pictures for the report: GTKWave windows of the golden trace, programs, both violations, three cores; diagrams.
S=$(python3 -c "
import importlib.util as u; s=u.spec_from_file_location('t','CH14/tests.py'); t=u.module_from_spec(s); s.loader.exec_module(t); print(*t.SRC)"); M="CH11/tb/edurv32_imem_model.sv CH14/tb/edurv32_dmem_1r1w_model.sv"; c=evidence/CH14/captures; W=common/scripts/clean_wave.sh; V=clk,sv,ia,cv,cpc,we,rd,wb
PLUS=+SUITE=golden bash $W CH14 tb_pipeline $c/gtkwave_golden.png $V 0:100000 $S $M CH14/tb/tb_pipeline.sv &
PLUS=+SUITE=isa bash $W CH14 tb_pipeline $c/gtkwave_arithmetic.png $V 0:170000 $S $M CH14/tb/tb_pipeline.sv &
PLUS=+SUITE=outside bash $W CH14 tb_pipeline $c/gtkwave_raw.png $V 0:90000 $S $M CH14/tb/tb_pipeline.sv &
bash $W CH14 tb_pipe_reg $c/gtkwave_register.png clk,rst_n,en,v,p,vo,po 0:150000 CH14/rtl/edurv32_pipe_pkg.sv CH14/rtl/edurv32_pipe_reg.sv CH14/rtl/edurv32_pipe_front.sv CH14/rtl/edurv32_pipe_back.sv CH14/rtl/edurv32_pipe_commit_gate.sv CH14/tb/tb_pipe_blocks.sv &
dot -Tpng -Gdpi=110 CH14/logic_diagram.dot -o $c/logic_diagram.png; dot -Tpng -Gdpi=110 CH14/selected_hds/HDS-PL-026.dot -o $c/hds_pl_026.png; wait
n() { python3 common/scripts/shot.py term $c/$2 "cd CH14/notebook && python3 $1.py"; }   # needs the results of run.py CH14
n NB14-001 nb14_001.png & n NB14-003 nb14_003.png & n HDS14-001 hds14_001.png & wait
