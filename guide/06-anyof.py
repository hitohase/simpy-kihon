import simpy

def robot(env, call):
    print(f"時刻 {env.now}: 充電を始める（満タンまで 30 分）")
    full = env.timeout(30)
    done = yield env.any_of([full, call])   # 早いほうを待つ
    if call in done:
        print(f"時刻 {env.now}: 呼ばれたので充電をやめる")
    else:
        print(f"時刻 {env.now}: 満タンになった")

def customer(env, call):
    yield env.timeout(12)
    call.succeed()                          # 「ロボット来て」

env = simpy.Environment()
call = env.event()
env.process(robot(env, call))
env.process(customer(env, call))
env.run()
