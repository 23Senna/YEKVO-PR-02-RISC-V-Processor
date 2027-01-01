"""Cycle-schedule model: which phases an instruction visits, and what the controller does in each state.
Written from HDS-MC-011 to 020 and 043 to 045. It is not an oracle for values."""
F, D, X, MEM, C = range(5); LETTER = "FDXMC"
def expected_phases(instr_class, early_unhandled=False):
    if early_unhandled: return "FDC"
    return "FDXMC" if instr_class in ("LOAD", "STORE") else "FDXC"
def controller(state, is_memory, early, complete):
    """next state, then ir_we, operand_we, exec_we, mem_phase, mdr_we, commit, invalid"""
    if state == F: return D, (1, 0, 0, 0, 0, 0, 0)
    if state == D: return (C if early else X), (0, 1, 0, 0, 0, 0, 0)
    if state == X: return (MEM if is_memory else C), (0, 0, 1, 0, 0, 0, 0)
    if state == MEM: return (C if complete else MEM), (0, 0, 0, 1, int(complete), 0, 0)
    if state == C: return F, (0, 0, 0, 0, 0, 1, 0)
    return C, (0, 0, 0, 0, 0, 0, 1)
def gate(commit, accept, rf, store): ok = int(commit and accept); return ok and rf, ok and store, ok
