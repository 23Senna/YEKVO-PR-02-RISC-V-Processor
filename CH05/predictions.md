# CH05 predictions (written and committed before any CH05 run)

| Question | Prediction |
|---|---|
| Write DEADBEEF to x0, then read x0 | 0 on both ports |
| x5 = 7, write 9 to x5 while reading x5 | 7 before the edge, 9 after |
| we_i = 0 with new data on x5 | x5 keeps its value |
| Port 2 wired to address 1 | Fails when the two source addresses differ |
| Unknown read address | Read data is unknown, not zero |
| x5 = 7, x12 = 11, ADD | 18 |
| x3 = FFFFFFFF, x1 = 5: SLT and SLTU | 1 and 0 |
| x4 = 80000000 shifted right by x11 = 4 | SRL 08000000, SRA F8000000 |
