import simpy

def kitchen(env, ready):
    yield env.timeout(7)
    print(f"時刻 {env.now}: 料理ができた")
    ready.succeed("ハンバーグ")       # 知らせを出す

def robot(env, ready):
    print(f"時刻 {env.now}: 料理を待つ")
    dish = yield ready                # 知らせが来るまで止まる
    print(f"時刻 {env.now}: {dish} を受け取って出発")

env = simpy.Environment()
ready = env.event()                   # まだ起きていない知らせ
env.process(robot(env, ready))
env.process(kitchen(env, ready))
env.run()
