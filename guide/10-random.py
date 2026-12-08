import random
import simpy

# 注文がロボットの順番を待つ時間を、1 台と 2 台で比べる
def one_day(seed, robots):              # 1 日分を動かし、平均の待ち時間を返す
    rng = random.Random(seed)           # seed が同じなら同じ乱数の列
    env = simpy.Environment()
    res = simpy.Resource(env, capacity=robots)  # ロボット（robots 台）
    waits = []                          # 注文ごとの待ち時間をためる
    def order(env, t):                  # 注文 1 件の動き
        yield env.timeout(t)            # 注文が入る時刻 t まで待つ
        with res.request() as req:      # ロボットの順番に並ぶ
            yield req                   # 空くまで待つ
            waits.append(env.now - t)   # 待った時間 = 今 - 注文の時刻
            yield env.timeout(3)        # 運ぶのに 3 分
    t = 0                               # 次の注文の時刻を作っていく
    while True:
        t += rng.expovariate(1 / 4)     # 平均 4 分おきに注文
        if t > 60:                      # 注文の受付は 60 分まで
            break
        env.process(order(env, t))      # 注文を登録（まだ動かない）
    env.run()                           # ここで 1 日分が動く
    return sum(waits) / len(waits)

for seed in range(1, 6):                # 5 日分。同じ日を 1 台と 2 台で動かす
    print(f"seed {seed}: 1 台 {one_day(seed, 1):5.2f} 分 / 2 台 {one_day(seed, 2):5.2f} 分")
print("seed 1 をもう一度:", f"{one_day(1, 1):.2f} 分")
