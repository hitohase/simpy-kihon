import simpy

def robot(env):
    print(f"時刻 {env.now}: 出発")
    yield env.timeout(3)
    print(f"時刻 {env.now}: 到着")

env = simpy.Environment()
g = robot(env)
print("robot(env) の正体:", type(g).__name__)
env.run()
print("process に渡さずに run した。時計は", env.now)
env.process(g)
env.run()
print("process に渡して run した。時計は", env.now)
