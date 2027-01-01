"""The predicted waveform (written by hand) in the format of the testbench."""
import csv
from pathlib import Path
R = Path(__file__).resolve().parents[2]; rows = list(csv.DictReader(open(R / "CH12/expected/predicted_waveform.csv"))); v = R / "evidence/CH12/vectors"; v.mkdir(parents=True, exist_ok=True)
(v / "predicted.txt").write_text("".join(" ".join(r[k] for k in ("rst_n", "imem_addr", "commit_valid", "rd_we", "mem_write", "mem_wstrb", "word_40")) + "\n" for r in rows)); 
# the same prediction as a waveform file, to look at it in GTKWave before the run
S = [("clk", 1, None), ("rst_n", 1, "rst_n"), ("ia", 32, "imem_addr"), ("cv", 1, "commit_valid"), ("we", 1, "rd_we"), ("mw", 1, "mem_write"), ("strb", 4, "mem_wstrb"), ("word40", 32, "word_40")]
L = ["$timescale 1ns $end", "$scope module predicted $end"] + [f"$var wire {w} {chr(33 + i)} {n}{f' [{w - 1}:0]' if w > 1 else ''} $end" for i, (n, w, _) in enumerate(S)] + ["$upscope $end", "$enddefinitions $end"]
for c, r in enumerate(rows):
    L += [f"#{10 * c}", "0!"] + [(f"b{int(r[k], 16):b} " if w == 32 else f"b{r[k]} " if w > 1 else r[k]) + chr(33 + i) for i, (n, w, k) in enumerate(S) if k] + [f"#{10 * c + 5}", "1!"]
(v.parent / "waves").mkdir(exist_ok=True); (v.parent / "waves/predicted.vcd").write_text("\n".join(L + [f"#{10 * len(rows)}", "0!", f"#{10 * len(rows) + 40}"]) + "\n"); print(len(rows), "predicted cycles")
