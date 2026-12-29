# CH01 written answers

## Logic levels (VIL = 0.8 V, VIH = 2.0 V)

| Input | Interpretation | Reason |
|---|---|---|
| 0.1 V | 0 | At or below VIL |
| 0.7 V | 0 | At or below VIL |
| 1.4 V | Not guaranteed | Between VIL and VIH |
| 2.0 V | 1 | At VIH |
| 3.2 V | 1 | Above VIH |

## Delay reasoning

Each output of the logic unit is one gate function, so its delay is one gate delay (NAND, NOR, XNOR may map to one or two cells). In the mask unit the slowest path is the operation gate plus the selector: tpd = tgate + tselect. All 32 bits work in parallel, so width does not add to the logic depth. This is reasoning only; no timing tool was run.

## RTL01-003 width and signedness review

| Case | Fragment | Intention | Actual contract | Risk | Correction | Boundary test |
|---|---|---|---|---|---|---|
| 1 Implicit truncation | {1'b0, a + b} | 9-bit sum | Sum is made in 8 bits, carry lost | 255 + 1 gives 0 | Extend both operands first | 1 + 255 = 256 |
| 2 Unintended extension | 32'(a) | Signed byte to 32 bits | Upper bits become 0 | -128 becomes 128 | Copy the sign bit | 0x80 gives 0xFFFFFF80 |
| 3 Mixed signedness | $signed(a) < b | Signed compare | One unsigned operand makes it unsigned | 0 < -128 becomes true | Make both signed | 0 against -128 |
| 4 Unsized constant | (a + 1) == 0 | Detect wrap to 0 | 1 is 32 bits, so 255 + 1 = 256 | Wrap never seen | Use 8'd1 and 8'd0 | a = 255 |
| 5 Narrow destination | (a + b) >> 1 into 8 bits | Average | Sum is limited to 8 bits first | (1 + 255) / 2 gives 0 | Use a 9-bit intermediate | 1 and 255 |

## ISA01-001 word expansion

| Word | Bits 31-24 | Bits 23-16 | Bits 15-8 | Bits 7-0 |
|---|---|---|---|---|
| 0x003100B3 | 00000000 | 00110001 | 00000000 | 10110011 |
| 0xFFF28293 | 11111111 | 11110010 | 10000010 | 10010011 |
| 0x00000013 | 00000000 | 00000000 | 00000000 | 00010011 |

Every bit with its own label is in evidence/CH01/isa01_001_bits.csv.

## ISA01-002 field extraction

| Word | [6:0] | [11:7] | [19:15] | [24:20] | [31:25] |
|---|---|---|---|---|---|
| 0x003100B3 | 0110011 | 00001 | 00010 | 00011 | 0000000 |
| 0xFFF28293 | 0010011 | 00101 | 00101 | 11111 | 1111111 |
| 0x00000013 | 0010011 | 00000 | 00000 | 00000 | 0000000 |

These five fields leave out bits [14:12]. The word can be rebuilt exactly only when [14:12] is added.

## ISA01-003 sign extension of 1111 1111 1101

| Reading | Value |
|---|---|
| Unsigned 12-bit | 4093 |
| Signed 12-bit | -3 |
| Sign-extended to 32 bits | 0xFFFFFFFD, still -3 |
