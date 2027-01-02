# Boot program: RAM test with word, half word and byte, then a message through the UART.
.include "soc.inc"
.globl _start
_start:
    li   x10, RAM_BASE
    li   x11, UART_BASE
    li   x12, 0x11223344
    sw   x12, 0(x10)          # 11223344
    li   x13, 0xAA
    sb   x13, 1(x10)          # 1122AA44
    li   x14, 0x5566
    sh   x14, 2(x10)          # 5566AA44
    lw   x15, 0(x10)
    li   x16, 0x5566AA44
    li   x17, 0x52756445      # "EduR"
    sw   x17, 16(x10)
    li   x17, 0x32332D56      # "V-32"
    sw   x17, 20(x10)
    li   x17, 0x0A4B4F20      # " OK\n"
    beq  x15, x16, store_end
    li   x17, 0x0A4F4E20      # " NO\n"
store_end:
    sw   x17, 24(x10)
    sw   x0, 28(x10)          # end of the text
    addi x8, x10, 16
next:
    lbu  x9, 0(x8)
    beq  x9, x0, done
wait:
    lw   x5, UART_STATUS(x11) # bit 0: busy
    andi x5, x5, 1
    bne  x5, x0, wait
    sb   x9, UART_TXDATA(x11)
    addi x8, x8, 1
    jal  x0, next
done:
    jal  x0, done
