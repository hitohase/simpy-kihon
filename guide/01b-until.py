import simpy

def robot(env):
    print(f"時刻 {env.now}: 厨房を出発")
    yield env.timeout(3)
    print(f"時刻 {env.now}: テーブルに着いた")
    yield env.timeout(4)
    print(f"時刻 {env.now}: 厨房に戻った")

env = simpy.Environment()
env.process(robot(env))
env.run(until=5)                   # 時刻 5 で止める
print(f"いったん止まった。時計は {env.now}")
env.run()                          # 続きを最後まで
print(f"全部おわった。時計は {env.now}")
