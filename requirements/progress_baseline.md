# Progress baseline

| Chapter | Inherited | New | Still missing |
|---|---|---|---|
| 0 | - | Tools, repository, one tested gate | Every processor function |
| 1 | Tools and PASS-FAIL-PASS method | Logic unit, mask unit, bit mask | Selection, decode, storage |
| 2 | Gates and bit fields | Mux, decoder, priority encoder, comparator, field router | Storage, arithmetic |
| 3 | Combinational blocks | Flip-flop, register, counters, state machines, synchronizer | Arithmetic, register file |
| 4 | Combinational and sequential design rules | 32-bit ALU with ten operations and status flags | Register file, decode |
| 5 | ALU, unchanged | 32 registers with two read ports, connected to the ALU | Instruction decode, write-back |
| 6 | Register file and ALU, unchanged | Field extractor, immediate generator, arithmetic decoder | Program counter, operand B selector, write-back, memory, control unit |
| 7 | Immediates and fields, unchanged | Program counter, branch comparison, targets, next PC | Datapath selection, control unit, memory |
| 8 | ALU, register file, control flow, unchanged | Operand and write-back selectors, connected datapath | Full decode, memory |
| 9 | Datapath, unchanged | Control unit, core without memory | Load, store |
| 10 | Chapter 9 core, unchanged | Memory decode, load unit, store unit, misalignment checks | Complete core |
| 11 | All blocks of Chapters 4 to 10, unchanged | Status and commit logic, complete single-cycle core | Other organizations |
| 12 | Single-cycle core, unchanged | Requirement, document and waveform links | - |
| 13 | All blocks, unchanged | Phase controller, temporary registers, multi-cycle core | Overlap |
| 14 | All blocks, unchanged | Four pipeline registers, commit gate, five-stage core for independent instructions | Forwarding, stall, flush |
| 15 | Five-stage core of Chapter 14 | Hazard detection, forwarding, load-use stall | Removal of wrong-path instructions |
| 16 | Hazard core, unchanged blocks | Redirect, kill, final permission for effects | One complete core with its own fetch |
| 17 | All blocks, unchanged | Integrated core with a checked connection matrix, one memory port (P0) | Memories, output, board |
| 18 | Chapter 17 core, unchanged | Boot ROM, RAM, UART, address decoder, two board tops (P1 OPEN) | Board evidence, traps, interrupts |
