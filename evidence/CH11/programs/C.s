addi x1,x0,3
loop: addi x1,x1,-1
bne x1,x0,loop
jal x5,done
addi x6,x0,99   # must be skipped
done: addi x7,x0,7
