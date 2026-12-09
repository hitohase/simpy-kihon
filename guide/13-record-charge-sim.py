"""charge-sim を実際に動かし、3D 再生用の記録（JSON）を作る。charge-sim のファイルは読むだけ。

  python 13-record-charge-sim.py          # 記録のあらましと、確かめ用の位置を表示
  python 13-record-charge-sim.py --json   # 記録そのもの（JSON）を出す
"""
import json, os, sys
from pathlib import Path

# charge-sim の場所: 環境変数 CHARGE_SIM_DIR、なければこのリポジトリと並べて clone した ../charge-sim（読むだけ）
APP = Path(os.environ.get("CHARGE_SIM_DIR") or Path(__file__).resolve().parents[2] / "charge-sim")
sys.path.insert(0, str(APP))
from charge_sim import api, model

SEED, START, END = 1, 2 * 3600, 3 * 3600             # 開店 10:00 = 0 秒。12:00〜13:00 を切り出す
sc = json.loads((APP / "scenarios/sample_restaurant.json").read_text())
sc = api.apply_overrides(sc, {"robots": 5, "chargers": 1, "rule": "opportunity"})
metrics, log = model.simulate(sc, SEED, log=True)    # SimPy の計算はここだけ
floor = model.Floor(sc)
names = {n["id"]: n.get("name") or n["id"] for n in sc["floor"]["nodes"]}
who = lambda i: f"ロボ{i + 1}"

# charge-sim の短い記録 → 「時刻・誰・何をした・場所」の形
events, first = [], {}
for e in log:
    t, kind = e[0], e[1]
    if kind == "s":
        ev = {"t": t, "who": who(e[2]), "what": e[3], "soc": e[4], "job": e[5]}
    elif kind == "m":
        ev = {"t": t, "who": who(e[2]), "what": "move", "until": e[3], "path": e[4]}
    elif kind == "j":
        ev = {"t": t, "who": "注文", "what": "order", "job": e[2], "place": names[e[3]], "xy": floor.xy(e[3]), "to": names[e[4]]}
    else:
        ev = {"t": t, "who": "注文", "what": "done", "job": e[2]}
    events.append(ev)

# 12:00 の時点の様子（それより前の記録から）と、12:00〜13:00 の出来事
robots = []
homes = [n["id"] for n in sc["floor"]["nodes"] if n["kind"] == "home"]
for i in range(sc["robot"]["count"]):
    mine = [e for e in events if e["who"] == who(i) and e["t"] < START]
    st = [e for e in mine if e["what"] != "move"][-1]
    mv = [e for e in mine if e["what"] == "move"]
    xy = mv[-1]["path"][-1] if mv else floor.xy(homes[i % len(homes)])
    robots.append({"who": who(i), "state": st["what"], "soc": st["soc"], "job": st["job"], "xy": xy,
                   "move": mv[-1] if mv and mv[-1]["until"] > START else None})
taken = {e["job"] for e in events if e["t"] < START and e["what"] == "pickup"}   # 受け取り済み
waiting = [e for e in events if e["t"] < START and e["what"] == "order" and e["job"] not in taken]
inside = [e for e in events if START <= e["t"] < END]
rec = {"unit": "秒（10:00 開店 = 0）", "start": START, "end": END, "seed": SEED,
       "plan": "5 台・充電器 1・空いたら継ぎ足し",
       "floor": {"size": sc["floor"]["size"], "areas": sc["floor"]["areas"],
                 "nodes": [{k: n[k] for k in ("id", "kind", "x", "y")} | {"name": names[n["id"]]} for n in sc["floor"]["nodes"]],
                 "paths": [[p["from"], p["to"]] for p in sc["floor"]["paths"]]},
       "chargers": api.model.place_chargers(sc, sc["charging"]["chargers"]),
       "robots": robots, "waiting": waiting, "events": inside}

def pose(r, t):
    """時刻 t の位置（移動の間はまっすぐ補間）と状態。3D ページの poseAt と同じ決まり。"""
    xy, state, soc, mv = r["xy"], r["state"], r["soc"], r["move"]
    for e in [x for x in inside if x["who"] == r["who"] and x["t"] <= t]:
        if e["what"] == "move":
            mv = e
        else:
            state, soc = e["what"], e["soc"]
    if mv and mv["t"] <= t:
        xy = along(mv["path"], (t - mv["t"]) / (mv["until"] - mv["t"]) if mv["until"] > mv["t"] else 1)
    return xy, state, soc

def along(path, f):
    f = min(max(f, 0), 1)
    segs = [((a, b), ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5) for a, b in zip(path, path[1:])]
    total, d = sum(l for _, l in segs), 0
    goal = f * total
    for (a, b), l in segs:
        if d + l >= goal and l > 0:
            k = (goal - d) / l
            return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]
        d += l
    return path[-1]

if "--json" in sys.argv:
    print(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
else:
    kinds = {}
    for e in inside:
        k = "移動" if e["what"] == "move" else "注文" if e["what"] == "order" else "完了" if e["what"] == "done" else "状態"
        kinds[k] = kinds.get(k, 0) + 1
    print(f"seed {SEED}・{rec['plan']}。1 日の仕事 {metrics['jobs']} 件、待ち P90 {metrics['wait_p90_min']} 分")
    print("切り出し: 12:00〜13:00 の出来事", len(inside), "件", kinds)
    print("12:00 に受け取り前の注文:", len(waiting), "件")
    print("確かめ用の位置（なめらかに補間）:")
    for t in (START + 600, START + 1800, START + 3000):
        for r in robots:
            xy, state, soc = pose(r, t)
            print(f"  {10 + t // 3600}:{t % 3600 // 60:02d} {r['who']} ({xy[0]:.1f}, {xy[1]:.1f}) {state} {soc:.0%}")
