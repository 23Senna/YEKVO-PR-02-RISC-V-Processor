import importlib.util
from pathlib import Path
_s = importlib.util.spec_from_file_location("t17", Path(__file__).resolve().parents[1] / "CH17/tests.py"); T17 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T17); m, sva = T17.m, T17.sva
SEED = 20270101
PRE = [["python3", "CH18/toolchain/make_config.py", "--check"], ["python3", "CH18/toolchain/build_sw.py", "--check"], ["python3", "CH18/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH18/model"]]
POST = [("FAIL18-001 Defects", "first difference of each defect, icarus", ["python3", "CH18/toolchain/checkers.py"]), ("RTL18-001 SoC suites", "commits, requests and coverage, python", ["python3", "CH18/toolchain/soc_check.py"])]
R, B, V, F = "CH18/rtl/edurv32_", "CH18/tb/", "CH18/sva/soc_sva.sv", "CH18/fpga/"; PK, AD, RO, RA, UA, S = (R + x + ".sv" for x in ("soc_pkg", "addr_decode", "boot_rom", "ram_be", "uart_tx", "soc"))
SOC = T17.SRC + [PK, AD, RO, RA, UA, S]; TOP = {"arty": [R + "reset_sync.sv", F + "arty_a7_100t_top.sv"], "ulx3s": [R + "reset_sync.sv", F + "ulx3s_top.sv"]}; SVA = ["CH18/sva/ram_be_sva.sv", V] + T17.SVA
W = ["clk", "rst_n", "ia", "cpc", "st", "req", "we", "addr", "be", "wd", "rdat", "sram", "suart", "none", "take", "busy", "tx"]
# decoder defects (FAIL18-001) and other SoC defects, same order as CH18/expected/mutations.csv
HU = "addr_i[31:UART_BITS] == UART_BASE[31:UART_BITS]"
E1 = m("UART address selects the RAM", ["assign hit_ram  = addr_i[31:RAM_BITS]  == RAM_BASE[31:RAM_BITS];", f"assign hit_uart = {HU};"], [f"assign hit_ram  = addr_i[31:RAM_BITS]  == RAM_BASE[31:RAM_BITS] || {HU};", "assign hit_uart = 1'b0;"], AD)
E2 = m("UART range moved to 30000000", f"assign hit_uart = {HU};", "assign hit_uart = addr_i[31:UART_BITS] == 28'h300_0000;", AD)
E3 = m("UART address selects RAM and UART", "assign sel_ram_o  = req_i && hit_ram;", "assign sel_ram_o  = req_i && (hit_ram || hit_uart);", AD)
E4 = m("RAM range twice as large", "addr_i[31:RAM_BITS]  == RAM_BASE[31:RAM_BITS]", "addr_i[31:RAM_BITS+1]  == RAM_BASE[31:RAM_BITS+1]", AD)
E5 = m("Address bit 31 not decoded", ["addr_i[31:RAM_BITS]  == RAM_BASE[31:RAM_BITS]", HU], ["addr_i[30:RAM_BITS]  == RAM_BASE[30:RAM_BITS]", "addr_i[30:UART_BITS] == UART_BASE[30:UART_BITS]"], AD)
E6 = m("RAM writes the whole word", [f"if (be_i[{i}])" for i in range(4)], ["if (1'b1)"] * 4, RA)
E7 = m("UART takes byte 1 of the word", ".wdata_i(dmem_wdata[7:0])", ".wdata_i(dmem_wdata[15:8])", S)
E8 = m("UART ignores the byte enable", "sel_i && we_i && be0_i && offset_i", "sel_i && we_i && offset_i", UA)
E9 = m("UART sends bit 7 first", "shift_q <= {1'b1, wdata_i};", "shift_q <= {1'b1, wdata_i[0], wdata_i[1], wdata_i[2], wdata_i[3], wdata_i[4], wdata_i[5], wdata_i[6], wdata_i[7]};", UA)
E10 = m("Instruction address shifted by one word", "words[addr_i[ROM_BITS-1:2]]", "words[addr_i[ROM_BITS-1:2] + 8'd1]", RO)
CAMPAIGN = [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10]
lane = m("Byte enables 0 and 3 exchanged", ["if (be_i[0]) words[index_i][7:0]", "if (be_i[3]) words[index_i][31:24]"], ["if (be_i[3]) words[index_i][7:0]", "if (be_i[0]) words[index_i][31:24]"], RA); nosel = m("RAM write without select", "if (sel_i && we_i)", "if (we_i)", RA); rd1 = m("RAM write ignores the write signal", "if (sel_i && we_i)", "if (sel_i)", RA)
div1 = m("Bit one clock cycle too long", "CW'(DIV - 1)", "CW'(DIV)", UA); stop = m("Stop bit missing", "bits_q <= 4'd10;", "bits_q <= 4'd9;", UA); over = m("Write while busy is accepted", " && !busy_o;", ";", UA); rstx = m("Reset does not release the line", "shift_q <= 9'h1FF; tx_o <= 1'b1;", "shift_q <= 9'h1FF; tx_o <= 1'b0;", UA)
stb = m("STATUS shows free instead of busy", "{31'd0, busy_o}", "{31'd0, !busy_o}", UA); um = m("Unmapped load returns the RAM word", "sel_uart ? uart_rdata : 32'd0;", "sel_uart ? uart_rdata : ram_rdata;", S); ncore = m("Request signal not decoded", "assign sel_uart_o = req_i && hit_uart;", "assign sel_uart_o = hit_uart;", AD)
AT, UT = F + "arty_a7_100t_top.sv", F + "ulx3s_top.sv"; pol = m("Reset button polarity wrong", ".ext_rst_ni(ck_rst)", ".ext_rst_ni(!ck_rst)", AT); fast = m("Clock divided by 2 instead of 4", ".I(div_q[1])", ".I(div_q[0])", AT); ledx = m("LED 0 and 1 exchanged", [".stopped_o(led[1])", "assign led[0] = rst_n;"], [".stopped_o(led[0])", "assign led[1] = rst_n;"], AT); upol = m("Reset button polarity wrong", ".ext_rst_ni(btn0_n)", ".ext_rst_ni(!btn0_n)", UT)
ORA, GEN = "CH18/model/address_oracle.py", "CH18/config/memory_map.csv"
def soc(i, suite, mut, **k): return dict(dict(id=i, src=SOC, tb=[B + "tb_soc.sv"], sva=SVA, top="tb_soc", plus=["+SUITE=" + suite], synth="edurv32_soc", waves=W, keep=[f"trace_{suite}_rtl.csv", f"requests_{suite}_rtl.csv"], mutants=mut, nosynth=True), **k)
def blk(i, src, tb, top, synth, mut, s=()): return dict(id=i, src=src, tb=[B + tb], sva=list(s), top=top, synth=synth, waves=["clk"], mutants=mut)
TESTS = [
 dict(id="MODEL18-001", py=["python3", "CH18/toolchain/map_check.py"], src=[GEN, ORA, "CH18/toolchain/map_check.py"], tb=[], tools=["python"], mutants=[m("RAM overlaps the UART", "RAM,10000000,00000400", "RAM,10000000,10000400", GEN), m("RAM address changed in one file only", "RAM,10000000", "RAM,18000000", GEN)]),
 dict(blk("MODEL18-001 Decoder", [PK, AD], "tb_addr_decode.sv", "tb_addr_decode", "edurv32_addr_decode", [E1, E2, E3, E4, E5, ncore]), waves=["addr", "req", "ram", "uart", "none", "er", "eu", "en"]),
 dict(blk("RTL18-001", [RA], "tb_ram_be.sv", "tb_ram_be", "edurv32_ram_be", [E6, lane, nosel, rd1, sva(E6), sva(lane)], ["CH18/sva/ram_be_sva.sv", "CH18/sva/ram_be_bind.sv"]), waves=["clk", "sel", "we", "i", "be", "d", "q", "old_word", "new_word"]),
 soc("RTL18-001 Core and RAM", "mem", [E6, lane, sva(E6)]),
 dict(blk("FAIL18-001 UART", [PK, UA], "tb_uart_tx.sv", "tb_uart_tx", "edurv32_uart_tx", [E9, div1, stop, over, E8, rstx]), waves=["clk", "done", "tx", "busy", "acc", "d"]),
 soc("FAIL18-001", "char", [E1, E2, E3, sva(E1), sva(E3)], nosynth=False),
 soc("FAIL18-001 UART programs", "uart", [E7, E8, over, stb, sva(E8)]), soc("FAIL18-001 Address regions", "map", [E4, E5, um, sva(E4)]), soc("FAIL18-001 Defects", "campaign", CAMPAIGN),
 soc("RTL18-001 Chapter 17 programs", "core", [nosel]), soc("RTL18-001 Random programs", "random", [lane]),
 soc("FPGA18-001 Boot program", "boot", [E10, E2]), soc("FPGA18-001 Boot program, board divisor", "boot_real", [div1], top="tb_soc_real", keep=[]),
 dict(blk("FPGA18-001 Arty A7-100T top", SOC + TOP["arty"] + [B + "bufg_model.sv"], "tb_board.sv", "tb_arty", "arty_a7_100t_top", [fast, pol, ledx, E1]), lintonly=True, tb=[B + "tb_board.sv", UT], waves=["osc", "button_n", "tx", "led", "n"]),
 dict(blk("FPGA18-001 ULX3S top", SOC + TOP["ulx3s"], "tb_board.sv", "tb_ulx3s", "ulx3s_top", [upol]), lintonly=True, tb=[B + "tb_board.sv", AT, B + "bufg_model.sv"], waves=["osc", "button_n", "tx", "led", "n"]),
]
