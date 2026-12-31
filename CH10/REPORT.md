# Chapter 10: Loads, Stores, and Memory Interface (PR-D2.10)

## 10.2 Architecture Inherited from Chapters 1-9

### 10.2.2 Architecture View: Discover the Components Before Coding

![Logic diagram: address, request, store lanes, memory, load value and second write-back selector](evidence/CH10/captures/logic_diagram.png)

### 10.2.4 Project Memory-Port Decision: Simple Enough to Learn, Precise Enough to Test

| Rule | Value |
|---|---|
| Address | Effective address with bits [1:0] = 0 |
| Read | 32-bit word, same cycle |
| Write | At the rising clock edge, one enable bit (strobe) per byte |

## 10.3 Little-Endian Is a Controlled EduRV-32 Baseline

The lowest address holds the lowest byte. The word 11223344 is stored as 44, 33, 22, 11.

### 10.3.1 Alignment Policy: Separate ISA Freedom from Project Choice

| Access | Accepted address bits [1:0] |
|---|---|
| Byte | 00, 01, 10, 11 |
| Halfword | 00, 10 |
| Word | 00 |

Any other address is reported as misaligned. There is no request, no write, and the PC stays. RISC-V allows other choices; this is the choice of this project.

## 10.4 Store Alignment and Byte Enables

### 10.4.4 Compact Hardware Design Specification

| Block | Rule | HDS-MEM |
|---|---|---|
| Memory decoder | Accepts LB, LH, LW, LBU, LHU, SB, SH and SW; other funct3 values are illegal | 004 to 006 |
| Load unit | Selects the byte or halfword; LB and LH extend the sign, LBU and LHU add zeros | 008 to 013 |
| Store unit | Moves the data to its lanes; 1, 2 or 4 strobes | 014 to 016 |
| Memory path | Aligned port address; a misaligned access makes no request | 007, 017 to 021 |
| Core | A load to x0 still reads; a store never writes rd; Chapters 8 and 9 stay unchanged | 022 to 027 |

All 30 requirements with their tests and assertions: requirements/hds/HDS-CH10.md.

## 10.5 Architecture-to-HDS Traceability

### 10.5.1 Independent Executable Memory Oracle

CH10/model/memory_model.py stores single bytes, so the expected bytes do not depend on the lane logic of the RTL. Its 18 unit tests pass. A random program with 1,050 loads and 1,205 stores gives the same registers, addresses and store data as Spike.

## 10.6 Alignment and Memory-Port Composer RTL

### 10.6.3 Directed Load Tests

Predicted and committed before the run. 

| Case | Prediction | Observed |
|---|---|---|
| Byte 80, LB and LBU | FFFFFF80 and 00000080 | Same |
| Halfword 8000, LH and LHU | FFFF8000 and 00008000 | Same |
| LW at offset 1, 2 or 3 | Misaligned, no request | Same |
| LW to x0 | Memory is read, x0 stays 0 | Same |

### 10.6.4 Directed Store Tests

rs2 = A1B2C3D4. Every row was predicted and observed.

| Instruction | Offset | Write data | Strobe |
|---|---|---|---|
| SB | 0 | 000000D4 | 0001 |
| SB | 1 | 0000D400 | 0010 |
| SB | 2 | 00D40000 | 0100 |
| SB | 3 | D4000000 | 1000 |
| SH | 0 | 0000C3D4 | 0011 |
| SH | 2 | C3D40000 | 1100 |
| SW | 0 | A1B2C3D4 | 1111 |

## 10.7 Boundary and Random Tests

### 10.7.1 Assertions: Make Memory Safety Executable

| Assertion | Rule |
|---|---|
| a_port_aligned | The port address ends with 00 |
| a_half_aligned, a_word_aligned | A request exists only for an aligned access |
| a_blocked | A misaligned access has no read, write or register commit |
| a_signed, a_unsigned | The upper bits are the sign or zero |
| a_byte, a_half, a_word | Exactly the correct strobes |
| a_x0_read | A load to x0 still reads |
| a_store_no_rd | A store never writes a register |
| a_code3, a_ch9 | Chapter 8 code 3 stays reserved and the Chapter 9 outputs are unchanged |
| a_status | Exactly one of supported, deferred, illegal and misaligned |

### 10.7.2 Functional Coverage

{{csv evidence/CH10/memory_coverage.csv}}

Also reached: 114 illegal loads and stores, and 92 deferred FENCE and SYSTEM instructions.

### 10.7.3 Mandatory Defect Injection

All eleven defects required by the book were injected and detected.

| Required defect | Detected in |
|---|---|
| LB zero-extends; LBU sign-extends; LH uses the wrong address bit | RTL10-002 |
| SB strobe never shifts; SH only low lanes; SW strobes 0011 | RTL10-003 |
| Misaligned LW still reads | RTL10-004, RTL10-005 |
| Zero-extended offset; load to x0 cancels the read; memory uses write-back code 3; store writes a register | RTL10-005 |

### 10.7.4 Root Cause Must Name the Broken Responsibility

| Field | LBU gives a negative value |
|---|---|
| Observed | FFFFFF80 |
| Expected | 00000080 |
| Trigger | lbu x7, 1(x5), byte 80 |
| Root cause | The load unit ignored the unsigned control. Address, memory and byte selection were correct. |
| Violated requirement | HDS-MEM-010 |
| Repair | Fill with zeros when the load is unsigned |
| Regression | PASS |

## 10.8 Single-Cycle Timing Becomes Much More Difficult

A load now passes the register file, ALU, memory, load unit and write-back in one cycle. No timing was measured.

### 10.8.3 Notebook Exercise Track

#### NB10-001: Architecture-to-HDS Matrix

**Result: PASS.** Interfaces are in evidence/CH10/nb10_001_architecture_matrix.csv.

{{csv evidence/CH10/nb10_001_architecture_matrix.csv|responsibility,component,hds,test}}

Every RTL file has a responsibility. Requirement 028 applies to every block and 030 is the scope. At first the final status had no owner: Chapter 9 calls a load deferred, and Chapter 9 may not change. The new block edurv32_mem_compose now owns it.

#### NB10-002: Load/Store Oracle

**Result: PASS.** All eight instructions at all four offsets: 20 accepted, 12 misaligned (evidence/CH10/nb10_002_access_matrix.csv). A big-endian mapping gives 11, 22, 33, 44 and FAIL. The repaired mapping gives 44, 33, 22, 11 and PASS.

#### NB10-003: Byte-Lane Explorer

**Result: PASS.** Loads from the word A1B2C3D4. Offset 0 is the lowest byte.

| Offset | Byte | LB | LBU | LH | LHU |
|---|---|---|---|---|---|
| 0 | D4 | FFFFFFD4 | 000000D4 | FFFFC3D4 | 0000C3D4 |
| 1 | C3 | FFFFFFC3 | 000000C3 | Rejected | Rejected |
| 2 | B2 | FFFFFFB2 | 000000B2 | FFFFA1B2 | 0000A1B2 |
| 3 | A1 | FFFFFFA1 | 000000A1 | Rejected | Rejected |

Stores of rs2 = 11223344 into the same word:

{{csv evidence/CH10/nb10_003_lanes.csv}}

#### NB10-004: Mutation Signature Search

**Result: PASS.** The smallest case for each required defect:

{{csv evidence/CH10/nb10_004_mutations.csv}}

### 10.8.4 RTL Exercise Track

Command: `python3 common/scripts/run.py CH10`. Seed: 20261231.

![Chapter 10 regression](evidence/CH10/captures/regression.png)

#### RTL10-001: Memory Instruction Decoder

**Result: PASS.** All 1,024 combinations of opcode and funct3.

Deliberate defects, then repair:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-001}}

![Store with funct3 100 accepted](evidence/CH10/waves/RTL10-001_defect1.png)

#### RTL10-002: Load Extraction and Extension Unit

**Result: PASS.** 5,304 cases against the oracle.

Deliberate defects, then repair:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-002}}

![Negative LB: y is 000000FF instead of FFFFFFFF (e)](evidence/CH10/waves/RTL10-002_defect1.png)

#### RTL10-003: Store Alignment and Strobe Unit

**Result: PASS.** 2,821 stores into the teaching memory. Data, strobes and the complete memory word are compared, so the untouched bytes are checked too.

Deliberate defects, then repair:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-003}}

![SB strobe never shifts](evidence/CH10/waves/RTL10-003_defect1.png)

#### RTL10-004: Alignment and Local Memory-Port Composer

**Result: PASS.** 1,224 requests, all sizes at all four low address values.

Deliberate defects, then repair:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-004}}

![A misaligned load still requests a read](evidence/CH10/waves/RTL10-004_defect1.png)

#### RTL10-005: Integrated Zero-Wait-State Memory Slice

**Result: PASS.** PC, registers, memory, requests, strobes and status are compared after every instruction, and the whole memory at the end.

| Run | Instructions | Checks | Result |
|---|---|---|---|
| Random loads, stores and other instructions | 5,862 | 82,736 | PASS |
| Every load and store at every offset | 48 | 2,392 | PASS |
| The Chapter 9 random program, again | 3,062 | 37,245 | PASS |
| The program of 10.9.1 | 15 | 1,261 | PASS |

Deliberate defects, then repair:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-005}}

Defects in the other three runs:

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-005 Matrix}}

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-005 Chapter 9}}

{{csv evidence/CH10/defects.csv|defect,before,with_defect,repaired|exercise=RTL10-005 Program}}

![LBU sign-extends in the core](evidence/CH10/waves/RTL10-005 Program_defect1.png)

## 10.9 ISA Exercise Track

![Assembler and Spike cross-check](evidence/CH10/captures/assembler_spike.png)

#### ISA10-001: LB vs LBU

**Result: PASS.** The byte 80 is loaded from 0(x5).

| Instruction | Word | funct3 | Result | As a number |
|---|---|---|---|---|
| lb x10, 0(x5) | 00028503 | 000 | FFFFFF80 | -128 |
| lbu x11, 0(x5) | 0002C583 | 100 | 00000080 | 128 |

#### ISA10-002: LH vs LHU

**Result: PASS.** The halfword 8000 is loaded from 2(x5).

| Instruction | Word | funct3 | Result | As a number |
|---|---|---|---|---|
| lh x10, 2(x5) | 00229503 | 001 | FFFF8000 | -32,768 |
| lhu x11, 2(x5) | 0022D583 | 101 | 00008000 | 32,768 |

#### ISA10-003: SB Byte-Lane Sweep

**Result: PASS.** sb x6, n(x5) with x6 = A1B2C3D4 and an empty memory word. Only D4 is stored.

| n | Strobe | Memory word |
|---|---|---|
| 0 | 0001 | 000000D4 |
| 1 | 0010 | 0000D400 |
| 2 | 0100 | 00D40000 |
| 3 | 1000 | D4000000 |

#### ISA10-004: Alignment Boundary

**Result: PASS.** All words are valid instructions. Only the address decides.

| Offset | LH | LW | SW |
|---|---|---|---|
| 0 | Accepted | Accepted | Accepted |
| 1 | Misaligned | Misaligned | Misaligned |
| 2 | Accepted | Misaligned | Misaligned |
| 3 | Misaligned | Misaligned | Misaligned |

#### ISA10-005: Load to x0 Still Reads Memory

**Result: PASS.** lw x0, 0(x5), word 0002A003: the read request is 1 and the memory gives A1B2C3D4, but x0 stays 0. A real device may react to a read, so the read may not disappear.

### 10.9.1 Integrated Mini Project: HDS-Driven Memory Execution

**Result: PASS.** Load and store trace. x5 = 100, x6 = FFFFFF80, x9 = 34, x3 = A1B2C3D4. Memory word 100 starts as 11223344. Every value was predicted before the run and matched.

| PC | Instruction | Address | Port address, request | Write data, strobe | Final state | HDS-MEM |
|---|---|---|---|---|---|---|
| 10 | sb x6, 1(x5) | 101 | 100, write | 00008000, 0010 | word 100 = 11228044 | 001, 007, 014 |
| 14 | lbu x7, 1(x5) | 101 | 100, read | - | x7 = 00000080 | 008, 010, 024 |
| 18 | lb x8, 1(x5) | 101 | 100, read | - | x8 = FFFFFF80 | 008, 009, 024 |
| 20 | sh x9, 2(x5) | 102 | 100, write | 00340000, 1100 | word 100 = 00348044 | 015, 018, 023 |
| 24 | lhu x10, 2(x5) | 102 | 100, read | - | x10 = 00000034 | 012, 018 |
| 28 | sw x3, 4(x5) | 104 | 104, write | A1B2C3D4, 1111 | word 104 = A1B2C3D4 | 016, 019 |
| 2C | lw x11, 4(x5) | 104 | 104, read | - | x11 = A1B2C3D4 | 013, 019 |
| 30 | lh x12, 4(x5) | 104 | 104, read | - | x12 = FFFFC3D4 | 011, 018 |
| 34 | lw x0, 4(x5) | 104 | 104, read | - | x0 = 0 | 022 |
| 38 | lw x14, 2(x5) | 102 | None, misaligned | - | x14 not written, PC stays 38 | 019, 020, 021 |

funct3, register numbers, immediates and read data for every step: evidence/CH10/memory_program_trace.csv.

![GTKWave: loads and stores, and amis = 1 at the misaligned load](evidence/CH10/captures/gtkwave_memory.png)

### 10.9.3 Engineering Decisions for the Chapter 10 Baseline

| Record | Decision | Status |
|---|---|---|
| ADR-CH10-001 | A second selector brings the load value to rd. Write-back code 3 stays reserved, and the Chapter 8 and 9 files do not change. | Accepted |
| ADR-CH10-002 | A misaligned access makes no request, writes nothing and keeps the PC | Accepted |

## 10.10 Functional Evidence Package

### 10.10.1 EduRV-32 Processor Progress

| Inherited | New | Still missing |
|---|---|---|
| 29 instructions of Chapter 9, tested again | Eight loads and stores, so all 37 instructions of the profile run | Complete core with instruction memory (Chapter 11), FENCE, traps |

### 10.10.2 Engineering Confidence Check

OPEN. Answered by the participant: 9 of 19 Yes, 10 Not yet (CH10/confidence_check.md).
