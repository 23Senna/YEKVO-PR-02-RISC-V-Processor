"""Which chapters belong to which WBS day. Shared by the report scripts. Command line: days.py CHxx prints the day number."""
import sys
DAYS = {1: range(0, 7), 2: range(7, 11), 3: range(11, 15), 4: range(15, 19)}
def day_of(ch): n = int(ch[2:]); return next(d for d, r in DAYS.items() if n in r)
def closing(day): return "closing" if day == 1 else f"closing{day}"
if __name__ == "__main__": print(day_of(sys.argv[1]), closing(day_of(sys.argv[1])))
