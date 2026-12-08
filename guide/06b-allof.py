import simpy

def robot(env):
    food = env.timeout(7)               # 料理は 7 分後にできる
    drink = env.timeout(3)              # 飲み物は 3 分後にできる
    yield env.all_of([food, drink])     # 両方そろうまで待つ
    print(f"時刻 {env.now}: 料理と飲み物がそろったので出発")

env = simpy.Environment()
env.process(robot(env))
env.run()
