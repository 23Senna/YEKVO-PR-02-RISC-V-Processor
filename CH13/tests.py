import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("t11", Path(__file__).resolve().parents[1] / "CH11/tests.py"); T11 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T11)
SEED = 20270101
PRE = [["python3", "CH13/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH13/model"], ["python3", "CH13/toolchain/isa_check.py"]]
POST = [("RTL13-005", "commit, schedule and coverage, python", ["python3", "CH13/toolchain/trace_check.py"]), ("RTL13-005", "hidden changes, icarus", ["python3", "CH13/toolchain/hidden.py"])]
R, B, V = "CH13/rtl/edurv32_", "CH13/tb/", "CH13/sva/"; CT, TS, CG, C = (R + x + ".sv" for x in ("mc_controller", "mc_state", "mc_commit_gate", "multicycle_core"))
INHERITED = T11.FROZEN + [T11.ST, T11.CM]; SRC = INHERITED + [CT, TS, CG, C]; MEMS = ["CH11/tb/edurv32_imem_model.sv", "CH11/tb/edurv32_dmem_model.sv"]; TB, BL, FT = MEMS + [B + "tb_multicycle.sv"], [B + "tb_mc_blocks.sv"], MEMS + [B + "tb_mc_faults.sv"]
SVA = [V + x + "_sva.sv" for x in ("controller", "state", "gate", "multicycle")] + [x for x in T11.SVA if x not in ("CH11/sva/core_sva.sv",)]
W = ["clk", "rst_n", "ph", "ia", "instr_q", "a_q", "b_q", "exec_q", "mdr_q", "we", "wb", "mr", "mw", "ma", "strb", "st"]
def m(n, a, b, f=C): return dict(file=f, name=n, old=a, new=b)
sva = lambda d: dict(d, name=d["name"] + " (assertion run)", tool="verilator")
# the twelve mandatory defects of book table 13.16
D1 = m("PC updates in FETCH", "pc_we ? next_pc : pc", "pc_we ? next_pc : ir_we ? pc + 32'd4 : pc")
D2 = m("Register write in EXECUTE", [".we_i(rf_we)", "commit_rd_we_o   = rf_we &&"], [".we_i(rf_we || (exec_we && rf_write))", "commit_rd_we_o   = (rf_we || (exec_we && rf_write)) &&"])
D3 = m("Store writes in MEMORY", "mem_write_o = store_we;", "mem_write_o = store_we || (mem_phase && accept && write_raw);")
D4 = m("Instruction register always enabled", ".ir_we_i(ir_we)", ".ir_we_i(1'b1)")
D5 = m("Operand B not captured", "b_q   <= rs2_value_i", "b_q   <= b_q", TS)
D6 = m("EXECUTE result register not enabled", ".exec_we_i(exec_we)", ".exec_we_i(1'b0)")
D7 = m("Load is not classified as memory", ".is_memory_i(mem_is_load || mem_is_store), .early", ".is_memory_i(mem_is_store), .early")
D8 = m("Memory data register captures every cycle", ".mdr_we_i(mdr_we && mem_read_o)", ".mdr_we_i(1'b1)")
D9 = m("Branch redirects in EXECUTE", "pc_we ? next_pc : pc", "pc_we ? next_pc : exec_we && is_branch && redirect_raw ? next_pc_raw : pc")
D10 = m("Deferred instruction advances the PC", "pc_we ? next_pc : pc", "pc_we || deferred_o ? next_pc : pc")
D11 = m("Controller sends memory class to COMMIT", "is_memory_i ? ST_MEMORY : ST_COMMIT", "ST_COMMIT", CT)
D12 = m("Invalid state goes to FETCH without a report", "invalid_state_o = 1'b1; state_d = ST_COMMIT;", "state_d = ST_FETCH;", CT)
D13 = m("Invalid state may still commit (book listing)", ".release_i(commit || invalid_state)", ".release_i(commit)")
live = m("Load value taken from the memory port, not from mdr_q", ".mem_rdata_i(mdr_q)", ".mem_rdata_i(mem_rdata_i)"); cond = m("Branch decision not stored", ".cond_i(redirect_raw)", ".cond_i(redirect_raw && !is_branch)")
def prog(i, top, suite, mut, **k): return dict(id=i, src=SRC, tb=TB, sva=SVA, top=top, synth="edurv32_multicycle_core", waves=W, keep=[f"trace_{suite}_rtl.csv", f"path_{suite}_rtl.csv"], mutants=mut, **k)
skip = m("Memory class skips MEMORY", "is_memory_i ? ST_MEMORY : ST_COMMIT", "ST_COMMIT", CT); wait = m("MEMORY does not wait", "if (mem_complete_i) state_d", "state_d", CT)
irall = m("Instruction register always enabled", "if (ir_we_i) begin", "if (1'b1) begin", TS); mdrall = m("Memory data register captures every cycle", "if (mdr_we_i) mdr_q", "if (1'b1) mdr_q", TS)
erf = m("Register write without the COMMIT phase", "pc_we_o && rf_write_i", "accept_i && rf_write_i", CG); est = m("Store without the COMMIT phase", "pc_we_o && store_i", "accept_i && store_i", CG)
TESTS = [
 dict(id="RTL13-001", src=[CT], tb=BL, top="tb_controller", synth="edurv32_mc_controller", waves=["clk", "i", "s", "ph", "n", "o", "e"], mutants=[skip, D12, m("Early status ignored", "early_unhandled_i ? ST_COMMIT : ST_EXECUTE", "ST_EXECUTE", CT)]),
 dict(id="RTL13-001 Waits", src=[CT], tb=BL, sva=[V + "controller_sva.sv"], top="tb_controller_run", synth="edurv32_mc_controller", nosynth=True, waves=["clk", "i", "ph", "s", "o", "e"], mutants=[wait, sva(wait), sva(skip)]),
 dict(id="RTL13-002", src=[TS], tb=BL, sva=[V + "state_sva.sv"], top="tb_state_front", synth="edurv32_mc_state", waves=["clk", "e", "instr_i", "ir", "pc", "a", "b", "imm", "v"], mutants=[irall, D5, sva(irall)]),
 dict(id="RTL13-003", src=[TS], tb=BL, sva=[V + "state_sva.sv"], top="tb_state_back", synth="edurv32_mc_state", nosynth=True, waves=["clk", "e", "ex", "c", "mdr"], mutants=[m("EXECUTE register not enabled", "if (exec_we_i) begin", "if (1'b0) begin", TS), mdrall, sva(mdrall)]),
 dict(id="RTL13-004", src=[CG], tb=BL, sva=[V + "gate_sva.sv"], top="tb_gate", synth="edurv32_mc_commit_gate", waves=["i", "o", "e"], mutants=[erf, est, m("Rejected instruction commits", "commit_i && accept_i", "commit_i", CG), sva(erf), sva(est)]),
 prog("RTL13-005", "tb_mc_smoke", "smoke", [m("Fetch ignores PC bit 12", "imem_addr_o = pc;", "imem_addr_o = {pc[31:13], 1'b0, pc[11:0]};")]),
 prog("RTL13-005 Directed", "tb_mc_directed", "directed", [live, cond], nosynth=True),
 prog("RTL13-005 Boundary", "tb_mc_boundary", "boundary", [m("Load to x0 cancels the read", "accept && read_raw;", "accept && read_raw && rd != 5'd0;")], nosynth=True),
 prog("RTL13-005 Stops", "tb_mc_stops", "stops", [m("Misaligned access not reported", ".access_misaligned_i(access_misaligned_raw)", ".access_misaligned_i(1'b0)")], nosynth=True),
 dict(prog("RTL13-005 Old values", "tb_mc_dirty", "stops", [m("DECODE looks at the old target", "st_deferred || st_illegal)", "st_deferred || st_illegal || target_misaligned_raw)")], nosynth=True), keep=[]),
 prog("RTL13-005 Seeds", "tb_mc_seeds", "seeds", [cond], nosynth=True),
 prog("RTL13-005 Random", "tb_mc_bulk", "bulk", [m("Store also requests a read", "accept && read_raw;", "accept && (read_raw || write_raw);")], nosynth=True),
 dict(id="RTL13-005 Reset", src=SRC, tb=FT, sva=[V + "gate_sva.sv", V + "multicycle_sva.sv"], top="tb_mc_reset", synth="edurv32_multicycle_core", nosynth=True, waves=W, mutants=[m("Reset enters COMMIT", "if (!rst_ni) state_q <= ST_FETCH;", "if (!rst_ni) state_q <= ST_COMMIT;", CT), m("Valid flag survives reset", "instr_valid_q <= 1'b0;\n      instr_q ", "instr_q ", TS)]),
 dict(id="RTL13-005 Invalid", src=SRC, tb=FT, sva=[V + "gate_sva.sv"], top="tb_mc_invalid", synth="edurv32_multicycle_core", nosynth=True, waves=W, mutants=[D12, D13]),
 prog("NB13-004", "tb_mc_campaign", "campaign", [D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11, *map(sva, (D1, D2, D3, D4, D8))], nosynth=True),
 dict(id="ISA13-001", src=SRC + [T11.C], tb=[B + "tb_two_cores.sv"], top="tb_two_cores", synth="edurv32_multicycle_core", nosynth=True, waves=["clk", "rst_n", "sc_pc", "sc_commit", "sc_x3", "mc_pc", "mc_phase", "mc_commit", "mc_x3"], mutants=[m("Commit in EXECUTE", ".commit_i(commit),", ".commit_i(exec_we),")]),
 prog("ISA13 Programs", "tb_mc_isa", "isa", [D3, D9, D10, m("Register write in MEMORY", [".we_i(rf_we)", "commit_rd_we_o   = rf_we &&"], [".we_i(rf_we || (mem_phase && rf_write))", "commit_rd_we_o   = (rf_we || (mem_phase && rf_write)) &&"])], nosynth=True),
]
