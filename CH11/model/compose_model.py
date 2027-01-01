"""Expected whole-core status (book Table 11.6) and the commit truth table. Plain rules, no RTL names."""
def final_status(ch9, memory, misaligned_access, misaligned_target, internal_fault):
    """ch9: supported, deferred or illegal. memory: None, legal or bad."""
    if internal_fault or ch9 == "illegal" or memory == "bad": return "illegal"
    if memory == "legal": return "access_misaligned" if misaligned_access else "supported"
    if ch9 == "deferred": return "deferred"
    return "target_misaligned" if misaligned_target else "supported"
def commit(raw_supported, faults, rf_we, load, legacy, load_data):
    """accept, register write, value."""
    ok = raw_supported and not any(faults); return int(ok), int(ok and (load or rf_we)), load_data if load else legacy
