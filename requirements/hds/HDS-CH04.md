# HDS CH04 32-bit ALU

| Field | Content |
|---|---|
| Purpose | Arithmetic, Boolean, shift and comparison operations for EduRV-32 |
| Boundary | Two 32-bit operands, 4-bit operation, result and five status outputs |
| Function | Operation table in CH04_interfaces.md |
| Arithmetic | One shared 33-bit adder; SUB uses inverted b plus 1 |
| Status | Zero and negative come from the result; carry and overflow are separate facts |
| Illegal behaviour | Codes A to F give result 0, carry 0, overflow 0, illegal 1; zero is 1 because the result is 0 |
| Timing | Combinational, no clock, no reset, no state |
| Safety | Defaults assigned first, so no latch |
| Verification | Boundary pairs, 200 seeded random pairs per code, all illegal codes, assertions, eight required defects |
| Constraints | Synthesizable, no latch |
| Definition of done | Clean PASS, all eight defects FAIL, repaired PASS, lint and synthesis clean, clean checkout reproduces the result |
