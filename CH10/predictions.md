# CH10 predictions (written and committed before any CH10 run)

## Loads

| Case | Prediction |
|---|---|
| LB and LBU, byte 0x7F | Both 0000007F |
| LB and LBU, byte 0x80 | FFFFFF80 and 00000080 |
| LH and LHU, halfword 0x8000 | FFFF8000 and 00008000 |
| LW, word 89ABCDEF | 89ABCDEF |
| LW at offset 1, 2 or 3 | Misaligned, no request, rd unchanged |
| LW to x0 | Memory is read, x0 stays 0 |

## Stores, rs2 = A1B2C3D4

| Instruction | Offset | Write data | Strobes |
|---|---|---|---|
| SB | 0 | 000000D4 | 0001 |
| SB | 1 | 0000D400 | 0010 |
| SB | 2 | 00D40000 | 0100 |
| SB | 3 | D4000000 | 1000 |
| SH | 0 | 0000C3D4 | 0011 |
| SH | 2 | C3D40000 | 1100 |
| SW | 0 | A1B2C3D4 | 1111 |

## Encodings predicted by hand

| Instruction | Word |
|---|---|
| lb x10, 0(x5) | 0x00028503 |
| lbu x11, 0(x5) | 0x0002C583 |
| lh x10, 2(x5) | 0x00229503 |
| lhu x11, 2(x5) | 0x0022D583 |
| lw x0, 0(x5) | 0x0002A003 |
| sb x6, 1(x5) | 0x006280A3 |
| sh x9, 2(x5) | 0x00929123 |
| sw x3, 4(x5) | 0x0032A223 |

## Mini-project program

Memory word 0x100 starts as 11223344 and word 0x104 as 0.

| PC | Instruction | Prediction |
|---|---|---|
| 0x00 | addi x5, x0, 0x100 | x5 = 100 |
| 0x04 | addi x6, x0, -128 | x6 = FFFFFF80 |
| 0x08, 0x0C | lui x3, 0xA1B2C and addi x3, x3, 0x3D4 | x3 = A1B2C3D4 |
| 0x10 | sb x6, 1(x5) | Address 101, data 00008000, strobes 0010; word 0x100 = 11228044 |
| 0x14 | lbu x7, 1(x5) | x7 = 00000080 |
| 0x18 | lb x8, 1(x5) | x8 = FFFFFF80 |
| 0x1C | addi x9, x0, 0x34 | x9 = 34 |
| 0x20 | sh x9, 2(x5) | Address 102, data 00340000, strobes 1100; word 0x100 = 00348044 |
| 0x24 | lhu x10, 2(x5) | x10 = 00000034 |
| 0x28 | sw x3, 4(x5) | Address 104, data A1B2C3D4, strobes 1111 |
| 0x2C | lw x11, 4(x5) | x11 = A1B2C3D4 |
| 0x30 | lh x12, 4(x5) | x12 = FFFFC3D4 |
| 0x34 | lw x0, 4(x5) | Memory is read, x0 = 0 |
| 0x38 | lw x14, 2(x5) | Misaligned: no request, x14 not written, PC stays 0x38 |
