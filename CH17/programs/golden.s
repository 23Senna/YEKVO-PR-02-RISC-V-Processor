# Golden program of Chapter 17. Registers and data memory start with 0.
.globl _start
_start:
    addi x2, x0, 10
    addi x3, x0, 7
    add  x5, x2, x3
    sub  x6, x5, x3
    beq  x6, x2, target
    addi x7, x0, 99      # wrong path
    addi x8, x0, 88      # wrong path
target:
    addi x7, x0, 12
    sw   x7, 0(x0)
