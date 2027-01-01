# CH11 predictions (written and committed before any CH11 run)

## Program A, arithmetic

| PC | Instruction | Word | Commit | Next PC |
|---|---|---|---|---|
| 00 | addi x1, x0, 5 | 00500093 | x1 = 5 | 04 |
| 04 | addi x2, x0, 7 | 00700113 | x2 = 7 | 08 |
| 08 | add x3, x1, x2 | 002081B3 | x3 = C | 0C |
| 0C | sub x4, x3, x1 | 40118233 | x4 = 7 | 10 |
| 10 | xor x5, x4, x2 | 002242B3 | x5 = 0 | 14 |

## Program B, memory round trip

| PC | Instruction | Word | Prediction |
|---|---|---|---|
| 00 | addi x1, x0, 0x40 | 04000093 | x1 = 40 |
| 04 | lui x2, 0x11223 | 11223137 | x2 = 11223000 |
| 08 | addi x2, x2, 0x344 | 34410113 | x2 = 11223344 |
| 0C | sw x2, 0(x1) | 0020A023 | Bytes 40 to 43 = 44, 33, 22, 11; strobes 1111 |
| 10 | lb x3, 0(x1) | 00008183 | x3 = 00000044 |
| 14 | lbu x4, 3(x1) | 0030C203 | x4 = 00000011 |
| 18 | lh x5, 2(x1) | 00209283 | x5 = 00001122 |
| 1C | lw x6, 0(x1) | 0000A303 | x6 = 11223344 |
| 20 | lw x0, 0(x1) | 0000A003 | Memory is read, no register commit |

## Program C, loop and link

| PC | Instruction | Word |
|---|---|---|
| 00 | addi x1, x0, 3 | 00300093 |
| 04 | addi x1, x1, -1 | FFF08093 |
| 08 | bne x1, x0, loop (offset -4) | FE009EE3 |
| 0C | jal x5, done (offset +8) | 008002EF |
| 10 | addi x6, x0, 99 | 06300313 |
| 14 | addi x7, x0, 7 | 00700393 |

PC history: 00, 04, 08, 04, 08, 04, 08, 0C, 14. The branch is taken twice and not taken once. x5 = 10, x6 keeps its start value 66, x7 = 7.

## Stops: the test instruction is at PC 04

| Case | Status | PC, registers, memory |
|---|---|---|
| ecall, ebreak, fence | deferred | No change |
| mul (funct7 = 1), opcode 7F, store with funct3 3 | illegal | No change |
| lw at address 42, sw at 41, sh at 41 | access_misaligned | No change, no request |
| jal to 0A, jalr to 42, beq to 0A | target_misaligned | No change, no link value |

## First divergence of each defect (RTL11-005)

Program order: A, B, C, ecall, illegal_funct7, illegal_opcode, misaligned_load, misaligned_store, misaligned_jal, reset.

| No | Defect | Program | PC | Field: expected, with defect | HDS-CORE |
|---|---|---|---|---|---|
| 1 | Next PC is always PC + 4 | C | 08 | next_pc: 04, 0C | 012, 020 |
| 2 | Register write without the accept gate | misaligned_load | 04 | rd_we: 0, 1 | 022 |
| 3 | Store write without any gate | misaligned_store | 08 | mem_write: 0, 1 | 023 |
| 4 | Load uses write-back code 3 | B | 10 | status: supported, illegal | 009, 016 |
| 5 | Operand B not changed for a load or store | B | 0C | mem_addr: 40, 11223384 | 010 |
| 6 | Load to x0 cancels the read | B | 20 | mem_read: 1, 0 | 014 |
| 7 | Store writes a register | misaligned_store | 04 | rd_we: 0, 1 | 015, 030 |
| 8 | Misaligned target ignored | misaligned_jal | 04 | status: target_misaligned, supported | 025 |
| 9 | Misaligned store is accepted | misaligned_store | 08 | status: access_misaligned, supported | 023, 024 |
| 10 | Deferred instruction advances the PC | ecall | 04 | next_pc: 04, 08 | 017, 021 |
| 11 | Unknown opcode executes as ADD | illegal_opcode | 04 | status: illegal, supported | 018 |
| 12 | Trace reports the PC after the update | A | 00 | pc: 00, 04 | 031 |
| 13 | Commit while reset is active | reset | 00 | rd_data: B, D | ADR-CH11-002 |

Notes:

- Defect 2 is not visible for deferred and illegal instructions, because Chapter 9 already gives rf_we = 0 for them. A misaligned load shows it.
- Defect 7 is not visible in Program B: sw x2, 0(x1) has immediate bits [4:0] = 0, so its rd field is x0.
- A misaligned store is blocked by two guards, the alignment check and the accept gate. Removing only one of them changes nothing at the core boundary, so defect 3 removes both.
