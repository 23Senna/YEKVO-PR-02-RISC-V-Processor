# HDS CH05 Register file

| ID | Requirement (summary of the book's HDS-RF table) | Test | Assertion |
|---|---|---|---|
| HDS-RF-001 | 32 register addresses, 0 to 31 | Every index written and read | - |
| HDS-RF-002 | 32-bit values | Random data | - |
| HDS-RF-003 | x0 reads as 0 | x0 on both ports | a_x0_port1, a_x0_port2 |
| HDS-RF-004 | Writing x0 has no effect | Write DEADBEEF to x0 | a_x0_port1, a_x0_port2 |
| HDS-RF-005 | Two independent combinational read ports | x5 and x12 together | - |
| HDS-RF-006 | Both ports may read the same register | Same address on both ports | a_same |
| HDS-RF-007 | One write port on the rising edge | Check before and after the edge | a_write |
| HDS-RF-008 | Update only when we_i = 1 | Disabled write | a_hold |
| HDS-RF-009 | Same address: old before, new after the edge | Collision test on both ports | a_write |
| HDS-RF-010 | No functional reset | Interface review | - |
| HDS-RF-011 | No vendor or foundry memory primitive | RTL review, generic synthesis | - |
| HDS-RF-012 | Unknown controls are detected, not masked | Unknown address and unknown enable (Icarus) | a_known (four-state tools only) |
