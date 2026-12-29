# CH01 predictions (written and committed before any CH01 run)

| Question | Prediction |
|---|---|
| Input 0.1 / 0.7 / 1.4 / 2.0 / 3.2 V with VIL = 0.8 V, VIH = 2.0 V | 0 / 0 / not guaranteed / 1 / 1 |
| 8-bit pattern of -13 | 11110011 (0xF3) |
| 15 + 1 and 7 + 1 in four bits | 0000 (unsigned wrap) and 1000 (signed reading -8) |
| Wrong signed threshold (pattern > 8 instead of >= 8) | Only pattern 1000 fails |
| XOR replaced by OR | Fails only at a=1, b=1 |
| 1111 1111 1101 (12 bits) | Unsigned 4093, signed -3, sign-extended 0xFFFFFFFD |
| Mask-width defect (upper 16 mask bits lost) | Fails only when word AND mask has a 1 in bits 31:16 |
