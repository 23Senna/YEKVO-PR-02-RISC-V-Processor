#!/usr/bin/env python3
"""Add table texts to common/report/id.json. Input: build output with NOT TRANSLATED lines on stdin, and a file with 'english | indonesian' lines. Code and signal texts stay the same in both languages."""
import json, re, sys
p = "common/report/id.json"; D = json.load(open(p, encoding="utf-8")); T = {}
for l in open(sys.argv[1], encoding="utf-8"):
    if " | " in l: a, b = l.rstrip("\r\n").split(" | ", 1); T[a] = b
code = re.compile(r"^(l[bhw]u?|s[bhw]|addi?|sub|xori?|ori?|andi?|sll?i?|srl|sra|slti?u?|lui|auipc|jalr?|b(eq|ne|lt|ge)u?|ecall|nop)\b[ x0-9,.()+\-_a-zA-Z]*$|^next [0-9A-Fa-f]+$|^[\w/]+ [\w ]+ cycle \d+ [A-Z]+ \w+: \w+, \w+$|^[xX]\d+ = [0-9A-Fa-f]+$")
left = []
for l in sys.stdin:
    if not l.startswith("NOT TRANSLATED: "): continue
    k = l.rstrip("\r\n")[16:]; b = k.replace(" (assertion run)", "")
    if k in T: D[k] = T[k]
    elif b in T: D[k] = T[b] + " (run assertion)"
    elif code.match(k): D[k] = k
    elif k not in D: left.append(k)
json.dump(D, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); print("still missing:", *sorted(set(left)), sep="\n  ") if left else print("all translated")
