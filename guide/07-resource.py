import simpy

def robot(env, name, arrive, charger):
    yield env.timeout(arrive)
    print(f"時刻 {env.now}: {name} 充電器に着いた")
    with charger.request() as req:      # 「使わせて」と並ぶ
        yield req                       # 順番が来るまで待つ
        print(f"時刻 {env.now}: {name} 充電を始める")
        yield env.timeout(5)
        print(f"時刻 {env.now}: {name} 充電おわり")
    # with を抜けると充電器を返す

env = simpy.Environment()
charger = simpy.Resource(env, capacity=1)   # 充電器は 1 台
for i, t in enumerate([0, 1, 2], start=1):
    env.process(robot(env, f"ロボ{i}", t, charger))
env.run()
