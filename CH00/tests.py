TESTS = [dict(id="CH00 AND gate", src=["CH00/rtl/and_gate.sv"], tb=["CH00/tb/and_gate_tb.sv"], top="and_gate_tb", synth="and_gate",
              waves=["a", "b", "y"],
              mutants=[dict(name="AND replaced by OR", file="CH00/rtl/and_gate.sv", old="a_i & b_i", new="a_i | b_i")])]
