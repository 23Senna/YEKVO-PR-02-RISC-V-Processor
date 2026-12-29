SEED = 20261229
PRE = [["python3", "CH03/model/gen_vectors.py"], ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "CH03/model"]]
def T(id, mod, tb, sva, waves, mutants, **k):
    f = f"CH03/rtl/{mod}.sv"
    return dict(id=id, src=[f], tb=[f"CH03/tb/{tb}.sv"], sva=[f"CH03/sva/{sva}.sv"], top=tb, synth=mod, waves=waves, mutants=[dict(file=f, name=n, old=a, new=b, **(x[0] if x else {})) for n, a, b, *x in mutants], **k)
V = dict(tool="verilator")
TESTS = [
 T("RTL3-001", "edurv32_dff", "tb_dff", "dff_sva", ["clk", "d", "q"], [("Wrong active edge", "posedge", "negedge"), ("Transparent latch", "always_ff @(posedge clk_i) q_o <= d_i;", "always @* if (clk_i) q_o = d_i;")]),
 T("RTL3-002", "edurv32_register", "tb_register", "register_sva", ["clk", "reset", "enable", "d", "q32", "q8", "q1"], [("Enable missing", "else if (enable_i)", "else"), ("Reset polarity reversed", "if (reset_i)", "if (!reset_i)")]),
 T("RTL3-003", "edurv32_counter", "tb_counter", "counter_sva", ["clk", "reset", "enable", "count4"], [("Stops at maximum instead of wrapping", "count_o + WIDTH'(1)", "count_o + WIDTH'(!(&count_o))"), ("Enable missing (assertion run)", "else if (enable_i)", "else", V)]),
 T("RTL3-004", "edurv32_updown_counter", "tb_updown", "updown_sva", ["clk", "reset", "enable", "up", "count"], [("Down count stops at zero", "count_o - WIDTH'(1)", "count_o - WIDTH'(|count_o)"), ("Enable has priority over reset", "if (reset_i)", "if (reset_i && !enable_i)")]),
 T("RTL3-005", "edurv32_fsm3", "tb_fsm3", "fsm3_sva", ["clk", "reset", "start", "complete", "ack", "state", "busy", "done"], [("Illegal-state recovery removed", "default: state_d = IDLE", "default: state_d = state_q"), ("Missing transition WORK to DONE", "if (complete_i) state_d = DONE", "if (complete_i) state_d = WORK")]),
 T("RTL3-006", "edurv32_sync2", "tb_sync2", "sync2_sva", ["clk", "reset", "async", "meta_q", "sync"], [("Blocking assignments, one stage lost", "meta_q <= async_i;\n      sync_o <= meta_q;", "meta_q = async_i;\n      sync_o = meta_q;"), ("One stage only", "sync_o <= meta_q", "sync_o <= async_i")]),
 T("Control Sequencer", "edurv32_sequencer", "tb_sequencer", "sequencer_sva", ["clk", "reset", "start", "load_complete", "execute_complete", "state", "load_enable", "execute_enable", "done"],
   [("Transition LOAD to EXECUTE removed", "if (load_complete_i)    state_d = EXECUTE", "if (load_complete_i)    state_d = LOAD"), ("Output condition of done reversed", "(state_q == DONE)", "(state_q != DONE)"),
    ("Wrong active edge", "posedge", "negedge"), ("Illegal-state recovery removed (assertion run)", "default: state_d = IDLE", "default: state_d = state_q", V)], keep=["sequencer_trace.csv"]),
]
