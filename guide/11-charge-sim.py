import json, os, sys
from pathlib import Path

# charge-sim の場所: 環境変数 CHARGE_SIM_DIR、なければこのリポジトリと並べて clone した ../charge-sim（読むだけ）
APP = Path(os.environ.get("CHARGE_SIM_DIR") or Path(__file__).resolve().parents[2] / "charge-sim")
sys.path.insert(0, str(APP))
from charge_sim import api, model

sc = json.loads((APP / "scenarios/sample_restaurant.json").read_text())
sc = api.apply_overrides(sc, {"robots": 5, "chargers": 1, "rule": "opportunity"})
for seed in [1, 2, 3]:
    m, _ = model.simulate(sc, seed)
    print(f"seed {seed}: 仕事 {m['jobs']} 件, 待ち P90 {m['wait_p90_min']} 分, "
          f"充電 {m['charges']} 回, 最低残量 {m['min_soc']:.0%}, 電池切れ {m['depleted']} 台")
