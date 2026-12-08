import simpy

def robot(env, name, trip):
    for _ in range(2):
        print(f"時刻 {env.now}: {name} 出発")
        yield env.timeout(trip)
        print(f"時刻 {env.now}: {name} 戻った")

env = simpy.Environment()
env.process(robot(env, "ロボA", 3))   # 1 往復 3 分
env.process(robot(env, "ロボB", 5))   # 1 往復 5 分
env.run()
