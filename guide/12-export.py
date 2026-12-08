import json
import simpy

PLACES = {"厨房": [110, 125], "客席A": [220, 45]}   # 場所 → 店の座標 [x, y]
events = []                                         # 記録: 時刻・誰・何をした・場所

def rec(env, who, what, place):
    events.append({"t": env.now, "who": who, "what": what, "place": place, "xy": PLACES[place]})

def robot(env):
    rec(env, "ロボ1", "出発", "厨房")
    yield env.timeout(90)                           # 90 秒かけて移動
    rec(env, "ロボ1", "到着", "客席A")

env = simpy.Environment()
env.process(robot(env))
env.run()
print(json.dumps({"unit": "秒", "events": events}, ensure_ascii=False))
