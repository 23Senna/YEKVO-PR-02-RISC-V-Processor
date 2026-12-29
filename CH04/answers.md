# CH04 written answers

## ISA4-001 operation mapping

| Instruction | ALU function | Operand B | Signedness matters | Useful status for verification |
|---|---|---|---|---|
| ADD / ADDI | ADD | Register / immediate | Not for the result bits | Carry and overflow |
| SUB | SUB | Register | Not for the result bits | Zero, carry (no borrow), overflow |
| AND / ANDI | AND | Register / immediate | No | Zero |
| OR / ORI | OR | Register / immediate | No | Zero |
| XOR / XORI | XOR | Register / immediate | No | Zero (operands equal) |
| SLL / SLLI | SLL | Register / 5-bit immediate | No | Negative (bit 31) |
| SRL / SRLI | SRL | Register / 5-bit immediate | No, zero fill | Negative must be 0 for shifts of 1 or more |
| SRA / SRAI | SRA | Register / 5-bit immediate | Yes, sign fill | Negative equals the sign of a |
| SLT / SLTI | SLT | Register / immediate | Yes | Zero (result 0 means not less) |
| SLTU / SLTIU | SLTU | Register / immediate | Unsigned | Zero |

RV32I has no SUBI: ADDI with a negative immediate does the same work.

## ISA4-002 SLT and SLTU

For a = FFFFFFFF and b = 1, SLT gives 1 because a is read as -1. SLTU gives 0 because a is read as 4294967295. The bits are the same; only the comparison rule changes.

## ISA4-003 shift amount

0x12345621 ends in 00001 (bits [4:0]), so the shift amount is 1. The upper 27 bits are ignored.

| A | SLL | SRL | SRA |
|---|---|---|---|
| 80000001 | 00000002 | 40000000 | C0000000 |
| 0000000F | 0000001E | 00000007 | 00000007 |

## ISA4-004 ALU trace

| Step | A | B | Result | Zero | Negative | Carry | Overflow |
|---|---|---|---|---|---|---|---|
| ADD | 00000005 | 00000007 | 0000000C | 0 | 0 | 0 | 0 |
| SUB | 0000000C | 00000002 | 0000000A | 0 | 0 | 1 | 0 |
| XOR | 0000000A | FFFFFFFF | FFFFFFF5 | 0 | 1 | 0 | 0 |
| SLTU | FFFFFFF5 | 00000010 | 00000000 | 1 | 0 | 0 | 0 |

This is a computation trace, not an instruction-retirement trace.
