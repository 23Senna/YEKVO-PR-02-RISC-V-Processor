# CH02 written answers

## Mux predictions

| Situation | Output |
|---|---|
| Register 0, immediate 1, selection 0 | 0 |
| Register 0, immediate 1, selection 1 | 1 |
| Both values equal | The shared value; the selection cannot be seen at the output |
| Selection changes while the values differ | The output moves to the other value after the propagation delay and may glitch on the way |

The third case is why equal inputs are a poor test: a stuck selector would pass.

## Logic diagram of the field router

```
word[19:15] rs1 --|0
word[24:20] rs2 --|1  3-input mux ---- field_o ---- 5-to-32 decoder ---- onehot_o
word[11:7]  rd  --|2       |                              |
sel_i ---------------------+---- sel = 3 ---- illegal_o --+ (disables decoder)
```

## ISA02-001 opcode patterns

| Word | Bits [6:0] | Category |
|---|---|---|
| 0x003100B3 | 0110011 | A |
| 0x00012083 | 0000011 | B |
| 0x00112223 | 0100011 | C |
| 0x00000013 | 0010011 | D |

All four are different, so none is equal to another. A decoder compares the seven bits with each known pattern and raises one line per category.

## ISA02-002 register-field routing

The selector copies one field to the output. It only reads the word, so the 32 bits stay the same for every selection.

## ISA02-003 zero or sign extension

0xFFD becomes 0x00000FFD or 0xFFFFFFFD. The 12 stored bits are the same for both. The instruction type decides which one is needed, so the control logic must drive the selection.
