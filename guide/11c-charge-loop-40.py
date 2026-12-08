# 11b-charge-loop.py を、電池の最初の残りだけ 40% にして動かす
from pathlib import Path

src = Path(__file__).with_name("11b-charge-loop.py").read_text(encoding="utf-8")
assert "init=50" in src
exec(src.replace("init=50", "init=40"), {"__name__": "__main__"})
