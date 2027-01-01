"""The predicted waveform (written by hand) in the format of the testbench."""
import csv
from pathlib import Path
R = Path(__file__).resolve().parents[2]; rows = list(csv.DictReader(open(R / "CH12/expected/predicted_waveform.csv"))); v = R / "evidence/CH12/vectors"; v.mkdir(parents=True, exist_ok=True)
(v / "predicted.txt").write_text("".join(" ".join(r[k] for k in ("rst_n", "imem_addr", "commit_valid", "rd_we", "mem_write", "mem_wstrb", "word_40")) + "\n" for r in rows)); print(len(rows), "predicted cycles")
