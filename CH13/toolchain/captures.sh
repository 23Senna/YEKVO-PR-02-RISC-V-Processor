#!/bin/bash
# Pictures for the report: GTKWave windows of the ISA13 programs, both cores side by side, logic and controller diagrams.
S=$(python3 -c "
import importlib.util as u; s=u.spec_from_file_location('t','CH13/tests.py'); t=u.module_from_spec(s); s.loader.exec_module(t); print(*t.SRC)"); M="CH11/tb/edurv32_imem_model.sv CH11/tb/edurv32_dmem_model.sv CH13/tb/tb_multicycle.sv"; c=evidence/CH13/captures; W=common/scripts/clean_wave.sh
bash $W CH13 tb_mc_isa $c/gtkwave_load.png clk,ph,ia,instr_q,a_q,exec_q,mdr_q,mr,we,rd,wb 70000:190000 $S $M &
bash $W CH13 tb_mc_isa $c/gtkwave_store.png clk,ph,ia,exec_q,ma,md,strb,mw,st 590000:710000 $S $M &
bash $W CH13 tb_mc_isa $c/gtkwave_branch.png clk,ph,ia,instr_q,exec_q,cond_q,cv,st 715000:845000 $S $M &
bash $W CH13 tb_two_cores $c/gtkwave_two_cores.png clk,rst_n,sc_pc,sc_commit,sc_x3,mc_pc,mc_phase,mc_commit,mc_x3 0:75000 $S CH11/rtl/edurv32_singlecycle_core.sv CH13/tb/tb_two_cores.sv &
dot -Tpng -Gdpi=110 CH13/logic_diagram.dot -o $c/logic_diagram.png; dot -Tpng -Gdpi=110 CH13/fsm.dot -o $c/fsm.png; wait
