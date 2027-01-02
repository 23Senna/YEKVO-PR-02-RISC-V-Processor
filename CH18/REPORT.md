# Chapter 18: From Processor Core to FPGA-Executable SoC (PR-D4.18)

## 18.1 Opening Engineering Question: When Does a Processor Become a Usable Machine?

The core of Chapter 17 runs programs, but it has no memory, no output and no clock source of its own. Alone it is not a usable machine.

## 18.2 Read the Processor Boundary Before Adding Peripherals

| Boundary | Kept meaning | Consequence |
|---|---|---|
| Instruction | Answer in the same cycle | Boot ROM made of LUTs |
| Data | Address, write, byte enable, answer in the same cycle | Decoder, RAM made of LUTs |
| Reset | Active low, acts at once | Board button through a synchronizer |
| Commit | Order of effects | Only used by the tests and the stop LED |
| Wait, interrupt | Does not exist | No block may need it |

The files of Chapter 17 are used without a change.

## 18.3 Derive the Smallest Useful SoC

{{csv CH18/docs/responsibility.csv|request,owner,why this block is needed}}

![Architecture of the SoC](evidence/CH18/captures/architecture.png)

## 18.4 Turn Addresses into Ownership

{{csv CH18/config/memory_map.csv}}

This file is the only source. The RTL package, the assembler file and the linker script are generated from it.

| Record | Decision | Status |
|---|---|---|
| ADR-CH18-001 | Full address decoding. A request without owner has no effect, reads 0 and sets a flag. | Accepted |
| ADR-CH18-002 | Two board tops, 25 MHz, memories made of LUTs. | Accepted |

## 18.5 Reset, Boot ROM, and the First Instruction

{{csv evidence/CH18/fpga18_001_boot.csv}}

Boot program: CH18/sw/boot.s. It tests the RAM with a word, a byte and a half word, then sends the text.

## 18.6 Writable State and Byte-Accurate Memory Effects

![GTKWave: each store changes only the bytes of its byte enable (be)](evidence/CH18/captures/gtkwave_ram.png)

## 18.7 MMIO and UART: Turn an Internal Store into an Observable Effect

{{csv evidence/CH18/fail18_001_path.csv}}

![GTKWave: store of 55 to the UART, then the frame on tx](evidence/CH18/captures/gtkwave_char.png)

115200 baud: 217 clock cycles of 25 MHz for one bit, error 0.006 %.

## 18.8 Clock, Reset, FPGA Top, and Board Constraints

| | Arty A7-100T | ULX3S |
|---|---|---|
| FPGA | XC7A100T | LFE5U-25F |
| Clock | 100 MHz, divided by 4 | 25 MHz |
| Reset | ck_rst | btn0_n |
| UART | uart_rxd_out | ftdi_rxd |
| Constraint | CH18/fpga/arty_a7_100t.xdc | CH18/fpga/ulx3s.lpf |
| Build | Vivado 2025.2.1 | Yosys and nextpnr |

The Arty A7-100T is the board of the WBS. The ULX3S was added because the free tools can build it completely.

## 18.9 From Model to Physical Board: Build an Evidence Ladder

{{csv CH18/docs/maturity.csv}}

## 18.10 Intentional Failure, First Divergence, and Student Exercise Tracks

{{csv evidence/CH18/fail18_001.csv}}

The store is right. The first difference is the ownership. So the decoder is wrong, not the UART.

### 18.10.1 Exercise Tracks - Predict Before You Run

#### ARCH18-001: Minimum-SoC Responsibility Map

Table and own drawing: 18.3. Every request has an owner, and every block has a reason.

#### MODEL18-001: Address-Ownership Oracle

Predicted and committed before the run. 100003FF is RAM, 10000400 has no owner, 2000000F is UART, 20000010 has no owner.

![Screenshot: MODEL18-001](evidence/CH18/captures/model18_001.png)

**Result: PASS.** 4,756 cases are equal. Cases and owners: evidence/CH18/address_cases.csv.

#### RTL18-001: Byte-Enable Memory Effect

Predicted and committed before the run. RAM word 80FF7F01, data 11223344.

{{csv evidence/CH18/rtl18_001_words.csv}}

**Result: PASS.** All 16 byte enables and 3,036 operations. Programs of Chapters 11 to 17 run on the SoC again.

![Defect: the whole word is written](evidence/CH18/waves/RTL18-001_defect1.png)

The first run found a weak test: a load without owner that returned the RAM word was not detected, because these RAM words were 0. The RAM now starts with other values there, and the defect is detected.

{{csv evidence/CH18/soc_coverage.csv}}

#### FAIL18-001: Wrong UART Decode

Predicted and committed before the run. The decoder sends the UART address to the RAM. First difference in cycle 5 at the ownership.

![Screenshot: FAIL18-001](evidence/CH18/captures/fail18_001.png)

![Defect: sram is 1 instead of suart, tx stays 1](evidence/CH18/waves/FAIL18-001_defect1.png)

Root-cause note: CH18/docs/root_cause.md. All defects:

{{csv evidence/CH18/checker_matrix.csv|no,defect,first_difference,prediction}}

{{csv evidence/CH18/defects.csv|exercise,defect,with_defect,repaired,verdict}}

#### FPGA18-001: Evidence Promotion

{{csv evidence/CH18/fpga/resources.csv}}

ULX3S, nextpnr:

{{csv evidence/CH18/fpga/timing.csv}}

Arty A7-100T, Vivado:

{{csv evidence/CH18/fpga/arty_vivado.csv}}

![Screenshot: FPGA18-001](evidence/CH18/captures/fpga.png)

Reports and hashes: evidence/CH18/fpga. Two ULX3S builds give the same bitstream. The routed Arty netlist also sends the text (21 of 21 checks).

The number of flip-flops was predicted too high (1,694 to 1,726, found 453 and 451). The tools put the register file into LUT memory and remove pipeline fields that only the tests read.

## 18.11 P1 FPGA SoC Integration Gate and Release Package

{{csv CH18/docs/p1_package.csv}}

P1 is OPEN, because no board was used. Claims that are not made:

{{csv CH18/docs/open_claims.csv}}

## 18.12 What Is Now Proven - and Why Chapter 19 Is Necessary

Proven: the SoC runs its boot program in simulation, also as a synthesized netlist, and bitstreams can be built for both boards at 25 MHz. Not proven: anything on a real board. Next: events from outside the program (Chapter 19).

Confidence check: OPEN, 4 of 11 Yes, 7 Not yet (CH18/confidence_check.md).
