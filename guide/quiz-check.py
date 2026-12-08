"""各章の「確かめ」の答えを実際に動かして確かめる。"""
import time
import simpy

print("== 1 章 Q1: timeout(3000) でも本当の時間は短い")
def r1(env):
    yield env.timeout(3000)
env = simpy.Environment(); env.process(r1(env))
s = time.perf_counter(); env.run(); print("時計", env.now, " 1 秒未満:", time.perf_counter() - s < 1)

print("== 1 章 Q2: run(until=3) で「着いた」は出る？")
def r2(env):
    print(f"  時刻 {env.now}: 厨房を出発")
    yield env.timeout(3)
    print(f"  時刻 {env.now}: テーブルに着いた")
    yield env.timeout(4)
    print(f"  時刻 {env.now}: 厨房に戻った")
env = simpy.Environment(); env.process(r2(env))
env.run(until=3); print(f"  いったん止まった。時計は {env.now}")
env.run(); print(f"  全部おわった。時計は {env.now}")

print("== 3 章 Q2: yield を書き忘れると")
def r2b(env):
    print(f"  時刻 {env.now}: 出発")
    env.timeout(3)
    print(f"  時刻 {env.now}: 到着")
env = simpy.Environment()
try:
    env.process(r2b(env))
except ValueError as e:
    print("  ValueError:", e)

print("== 4 章 Q: B も 3 分なら時刻 3 の順番")
def r3(env, name, trip):
    for _ in range(2):
        print(f"  時刻 {env.now}: {name} 出発")
        yield env.timeout(trip)
        print(f"  時刻 {env.now}: {name} 戻った")
env = simpy.Environment(); env.process(r3(env, "ロボA", 3)); env.process(r3(env, "ロボB", 3)); env.run(until=4)

print("== 5 章 Q: succeed を 2 回")
env = simpy.Environment(); ev = env.event(); ev.succeed()
try:
    ev.succeed()
except RuntimeError as e:
    print("  RuntimeError:", str(e).split(" has ")[-1])

print("== 6 章 Q: 呼ばれるのが 40 分なら")
def robot5(env, call):
    done = yield env.any_of([env.timeout(30), call])
    print(f"  時刻 {env.now}:", "呼ばれた" if call in done else "満タンになった")
def cust5(env, call):
    yield env.timeout(40); call.succeed()
env = simpy.Environment(); call = env.event(); env.process(robot5(env, call)); env.process(cust5(env, call)); env.run()

print("== 7 章 Q: capacity=2 ならロボ3 の開始")
def r6(env, name, arrive, ch):
    yield env.timeout(arrive)
    with ch.request() as req:
        yield req
        print(f"  時刻 {env.now}: {name} 充電を始める")
        yield env.timeout(5)
env = simpy.Environment(); ch = simpy.Resource(env, capacity=2)
for i, t in enumerate([0, 1, 2], start=1):
    env.process(r6(env, f"ロボ{i}", t, ch))
env.run()

print("== 8 章 Q: 運ぶのが 1 分なら")
def o7(env, jobs):
    for table in ["卓1", "卓2", "卓3"]:
        yield env.timeout(2); yield jobs.put(table)
def r7(env, jobs):
    while True:
        table = yield jobs.get(); print(f"  時刻 {env.now}: {table} へ運ぶ"); yield env.timeout(1)
env = simpy.Environment(); jobs = simpy.Store(env); env.process(o7(env, jobs)); env.process(r7(env, jobs)); env.run()

print("== 9 章 Q: 注文が全部 0 なら")
waits = []
def o8(env, t, robot):
    yield env.timeout(t)
    with robot.request() as req:
        yield req; waits.append(env.now - t); yield env.timeout(3)
env = simpy.Environment(); robot = simpy.Resource(env, capacity=1)
for t in [0, 0, 0, 0]:
    env.process(o8(env, t, robot))
env.run(); print("  待ち時間:", waits, "平均:", sum(waits) / len(waits))

print("== 2 章 Q: rec を timeout(3) の下に動かすと")
import json
log = []
def r2(env):
    yield env.timeout(3)
    log.append([env.now, "ロボット", "厨房を出発"])
env = simpy.Environment(); env.process(r2(env)); env.run()
print("  ", json.dumps(log, ensure_ascii=False))
