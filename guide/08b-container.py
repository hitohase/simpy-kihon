import simpy

def robot(env, battery):
    for _ in range(3):
        yield env.timeout(2)
        yield battery.get(3)            # 3 kWh 使う
        print(f"時刻 {env.now}: 走った。残り {battery.level} kWh")
    yield battery.put(battery.capacity - battery.level)   # 満タンまで足す
    print(f"時刻 {env.now}: 充電した。残り {battery.level} kWh")

env = simpy.Environment()
battery = simpy.Container(env, capacity=10, init=10)   # 量の置き場
env.process(robot(env, battery))
env.run()
