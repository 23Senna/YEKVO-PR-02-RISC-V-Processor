PRE = [["python3", "CH00/model/and_model.py"]]
M = dict(name="AND replaced by OR", file="CH00/rtl/and_gate.sv", old="a_i & b_i", new="a_i | b_i")
TESTS = [dict(id="CH00 AND gate", src=["CH00/rtl/and_gate.sv"], tb=["CH00/tb/and_gate_tb.sv"], top="and_gate_tb", synth="and_gate",
              waves=["a", "b", "y"],
              mutants=[M]),
         dict(id="CH00 model check", src=["CH00/rtl/and_gate.sv"], tb=["CH00/tb/and_gate_model_tb.sv"], top="and_gate_model_tb", synth="and_gate", waves=["a", "b", "y", "e"], mutants=[M])]
