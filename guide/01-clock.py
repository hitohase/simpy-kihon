import time
import simpy

def robot(env):
    print(f"時刻 {env.now}: 厨房を出発")
    yield env.timeout(30)          # 30 分たつまで待つ
    print(f"時刻 {env.now}: テーブルに着いた")

env = simpy.Environment()          # 時計（0 から始まる）
env.process(robot(env))            # ロボットを登録する
start = time.perf_counter()
env.run()                          # 時計を進める
print("本当にかかった時間は 1 秒未満:", time.perf_counter() - start < 1)
