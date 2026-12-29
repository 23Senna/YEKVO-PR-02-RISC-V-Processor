# Open environment limitations

- Icarus Verilog is a development build (14.0 devel, marked dirty). It is pinned by the container image digest.
- Concurrent assertions run in Verilator only. Icarus runs the procedural checks.
- Verilator simulates two states, so unknown (X) behaviour is checked with Icarus.
- Reproduction was done in a second clean container on the same PC, not by a second person.
- Vivado implementation, timing, bitstream and a physical board are not tested yet.
