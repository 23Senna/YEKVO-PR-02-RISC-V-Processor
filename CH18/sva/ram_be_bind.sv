// For the test of the RAM block alone. In the SoC the assertion is bound in soc_sva.sv with the reset, because the testbench loads the RAM during reset.
bind edurv32_ram_be edurv32_ram_be_sva #(.WORD_BITS(WORD_BITS)) u_ram_be_sva (.rst_ni(1'b1), .*);
