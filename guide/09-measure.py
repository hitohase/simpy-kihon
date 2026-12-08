import simpy

waits = []                              # 待ち時間をここにためる

def order(env, t, robot):
    yield env.timeout(t)                # 時刻 t に注文が入る
    with robot.request() as req:
        yield req
        waits.append(env.now - t)       # 運び始めた時刻 − 注文の時刻
        yield env.timeout(3)            # 運ぶのに 3 分

env = simpy.Environment()
robot = simpy.Resource(env, capacity=1)
for t in [0, 1, 2, 8]:
    env.process(order(env, t, robot))
env.run()
print("待ち時間:", waits)
print("平均:", sum(waits) / len(waits), " 最大:", max(waits))
