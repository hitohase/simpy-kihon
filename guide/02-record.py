import json
import simpy

log = []                                    # 記録: [時刻, 誰が, 何をした]

def rec(env, who, what):
    log.append([env.now, who, what])

def robot(env):
    rec(env, "ロボット", "厨房を出発")
    yield env.timeout(3)
    rec(env, "ロボット", "テーブルに着いた")
    yield env.timeout(4)
    rec(env, "ロボット", "厨房に戻った")

env = simpy.Environment()
env.process(robot(env))
env.run()
for t, who, what in log:
    print(f"時刻 {t}: {who} {what}")
print(json.dumps(log, ensure_ascii=False))  # これを再生画面に貼る
