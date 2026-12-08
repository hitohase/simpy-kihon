import simpy

def orders(env, jobs):
    for table in ["卓1", "卓2", "卓3"]:
        yield env.timeout(2)
        print(f"時刻 {env.now}: {table} の料理ができた（棚に置く）")
        yield jobs.put(table)

def robot(env, jobs):
    while True:
        table = yield jobs.get()        # 棚が空なら待つ
        print(f"時刻 {env.now}: {table} へ運ぶ")
        yield env.timeout(3)

env = simpy.Environment()
jobs = simpy.Store(env)                 # 物の置き場（先に入れた順）
env.process(orders(env, jobs))
env.process(robot(env, jobs))
env.run()
