SEED = 20270101
PRE = [["python3", "CH11/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH11/model"], ["python3", "CH11/toolchain/crosscheck.py"]]
POST = [("RTL11-003", "frozen sources, sha256", ["python3", "CH11/toolchain/freeze.py"]), ("RTL11-004", "trace comparison, python", ["python3", "CH11/toolchain/trace_check.py"]), ("RTL11-005", "double guards, icarus", ["python3", "CH11/toolchain/guards.py"])]
R, B, V = "CH11/rtl/edurv32_", "CH11/tb/", "CH11/sva/"; ST, CM, C = (R + x + ".sv" for x in ("status_compose", "commit_compose", "singlecycle_core")); PATH = "CH10/rtl/edurv32_mem_path.sv"
FROZEN = ["CH04/rtl/edurv32_alu.sv", "CH05/rtl/edurv32_regfile.sv", *("CH06/rtl/edurv32_" + x + ".sv" for x in ("instruction_fields", "imm_gen", "alu_decode")), *("CH07/rtl/edurv32_" + x + ".sv" for x in ("pc", "branch_compare", "control_flow")),
          *("CH08/rtl/edurv32_" + x + ".sv" for x in ("alu_a_select", "alu_b_select", "wb_select", "datapath_select")), "CH09/rtl/edurv32_control_unit.sv", *("CH10/rtl/edurv32_" + x + ".sv" for x in ("mem_decode", "load_unit", "store_unit")), PATH]
SRC = FROZEN + [ST, CM, C]; SVA = [V + "core_sva.sv", V + "compose_sva.sv", *("CH10/sva/" + x + "_sva.sv" for x in ("mem_decode", "load_unit", "store_unit", "mem_path")), "CH09/sva/control_sva.sv", "CH08/sva/select_sva.sv", "CH07/sva/control_flow_sva.sv", "CH07/sva/pc_sva.sv", "CH06/sva/fields_sva.sv", "CH06/sva/imm_sva.sv", "CH05/sva/regfile_sva.sv"]
TB = [B + "edurv32_imem_model.sv", B + "edurv32_dmem_model.sv", B + "tb_core.sv"]; W = ["clk", "rst_n", "ia", "insn", "st", "cv", "we", "rd", "wb", "mr", "mw", "ma", "md", "strb"]
def m(n, a, b, f=C): return dict(file=f, name=n, old=a, new=b)
sva = lambda d: dict(d, name=d["name"] + " (assertion run)", tool="verilator")
pc4 = m("Next PC is always PC + 4", "accept ? next_pc_raw : pc", "accept ? pc + 32'd4 : pc"); rfg = m("Register write without the accept gate", "rf_we_o    = accept_o && (load_i", "rf_we_o    = (load_i", CM)
stg = m("Store write without any gate", "= accept && write_raw", "= mem_supported && mem_is_store"); c3 = m("Load uses write-back code 3", ".wb_sel_i(ctl_wb_sel)", ".wb_sel_i(mem_is_load ? 2'd3 : ctl_wb_sel)"); opb = m("Operand B not changed for a load or store", "ctl_b_sel || mem_supported", "ctl_b_sel")
x0 = m("Load to x0 cancels the read", "accept && read_raw", "accept && read_raw && rd != 5'd0"); srd = m("Store writes a register", ".legacy_rf_we_i(ctl_rf_we)", ".legacy_rf_we_i(ctl_rf_we || mem_is_store)"); tgt = m("Misaligned target ignored", "target_misaligned_i && ch9_supported_i && !illegal_o", "1'b0", ST)
mwr = m("Misaligned store is accepted", ["supported_i && is_store_i && aligned", "request && !aligned"], ["supported_i && is_store_i", "request && is_load_i && !aligned"], PATH); sysn = m("Deferred instruction advances the PC", "accept ? next_pc_raw : pc", "accept ? next_pc_raw : deferred_o ? pc + 32'd4 : pc")
unk = m("Unknown opcode executes as ADD", [".ch9_supported_i(ch9_supported)", ".ch9_illegal_i(ch9_illegal)", ".legacy_rf_we_i(ctl_rf_we)"], [".ch9_supported_i(ch9_supported || opcode == 7'h7F)", ".ch9_illegal_i(ch9_illegal && opcode != 7'h7F)", ".legacy_rf_we_i(ctl_rf_we || opcode == 7'h7F)"])
post = m("Trace reports the PC after the update", "commit_pc_o      = pc", "commit_pc_o      = next_pc_commit"); rst = m("Commit while reset is active", "raw_supported && rst_ni", "raw_supported")
def prog(i, top, suite, mut, **k): return dict(id=i, src=SRC, tb=TB, sva=SVA, top=top, synth="edurv32_singlecycle_core", waves=W, keep=[f"trace_{suite}_rtl.csv"], mutants=mut, **k)
TESTS = [
 dict(id="RTL11-001", src=[ST], tb=[B + "tb_status_compose.sv"], sva=[V + "compose_sva.sv", CM], top="tb_status_compose", synth="edurv32_status_compose", waves=["clk", "i", "s", "e"],
      mutants=[m("Load or store stays deferred", "ch9_deferred_i && !is_memory_i && !illegal_o", "ch9_deferred_i && !illegal_o", ST), m("Internal fault not reported", " || internal_illegal_i", "", ST), m("Misaligned access counted as supported", "illegal_o || deferred_o || access_misaligned_o || target_misaligned_o", "illegal_o || deferred_o || target_misaligned_o", ST)]),
 dict(id="RTL11-002", src=[CM], tb=[B + "tb_commit_compose.sv"], sva=[V + "compose_sva.sv", ST], top="tb_commit_compose", synth="edurv32_commit_compose", waves=["clk", "i", "lw", "ld", "acc", "we", "y", "ew", "ey"],
      mutants=[rfg, m("Target misalignment not checked", " && !target_misaligned_i", "", CM), m("Load value not selected", "load_i ? load_data_i : legacy_wb_i", "legacy_wb_i", CM), sva(rfg)]),
 prog("RTL11-003", "tb_smoke", "smoke", [m("Fetch ignores PC bit 12", "imem_addr_o = pc;", "imem_addr_o = {pc[31:13], 1'b0, pc[11:0]};")]),
 prog("RTL11-004", "tb_directed", "directed", [pc4, post], nosynth=True),
 prog("RTL11-004 Boundary", "tb_boundary", "boundary", [m("x0 reported as written", "rf_we && (rd != 5'd0)", "rf_we"), rst], nosynth=True),
 prog("RTL11-004 Stops", "tb_stops", "stops", [sysn, rfg], nosynth=True),
 prog("RTL11-004 Seeds", "tb_seeds", "seeds", [m("Load value not selected", "load_i ? load_data_i : legacy_wb_i", "legacy_wb_i", CM)], nosynth=True),
 prog("RTL11-004 Random", "tb_bulk", "bulk", [m("Strobes without a write", "mem_write_o ? strobes : 4'b0000", "strobes"), opb], nosynth=True),
 prog("RTL11-005", "tb_campaign", "campaign", [pc4, rfg, stg, c3, opb, x0, srd, tgt, mwr, sysn, unk, post, rst, *map(sva, (pc4, rfg, stg, c3, x0, rst))], nosynth=True),
]
