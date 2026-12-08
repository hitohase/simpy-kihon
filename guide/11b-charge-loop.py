import simpy

LOW_SOC, RELEASE_SOC, TARGET_SOC = 20, 45, 90          # 電池の残り（%）の線引き

def robot_loop(env, battery, charger, jobs, job_signal):
    while True:
        soc = battery.level                            # 電池の残り（%）
        if soc < LOW_SOC:                              # 1. 少なすぎる
            yield from charge(env, "low", battery, charger, jobs, job_signal)
        elif soc < TARGET_SOC and not jobs.items:      # 2. 空いたら継ぎ足し
            yield from charge(env, "opportunity", battery, charger, jobs, job_signal)
        else:                                          # 3. 仕事
            job = yield jobs.get()
            print(f"時刻 {env.now}: {job} を運ぶ")
            yield env.timeout(10)
            yield battery.get(35)
            print(f"時刻 {env.now}: 運び終わった。残り {battery.level}%")

def charge(env, why, battery, charger, jobs, job_signal):
    req = charger.request()                            # 充電器の列に並ぶ
    print(f"時刻 {env.now}: 充電の列に並ぶ（{why}、残り {battery.level}%）")
    while not req.triggered:                           # 順番がまだの間
        wake = [req]
        if why == "opportunity" and not job_signal.triggered:
            wake.append(job_signal)                    # 注文の知らせも待つ
        yield env.any_of(wake)
        if not req.triggered and jobs.items and battery.level >= RELEASE_SOC:
            req.cancel()                               # 列を抜ける
            print(f"時刻 {env.now}: 注文が来たので列を抜ける")
            return                                     # robot_loop に戻る
    print(f"時刻 {env.now}: 充電を始める")
    yield env.timeout(20)
    yield battery.put(TARGET_SOC - battery.level)
    charger.release(req)                               # 充電器を返す
    print(f"時刻 {env.now}: 充電おわり。残り {battery.level}%")

def other_robot(env, charger):                         # 先に充電器を使っている別の 1 台
    with charger.request() as req:
        yield req
        yield env.timeout(30)

def order(env, jobs, job_signal):
    yield env.timeout(5)
    print(f"時刻 {env.now}: 注文が来た")
    yield jobs.put("卓1 の料理")
    job_signal.succeed()

env = simpy.Environment()
battery = simpy.Container(env, capacity=100, init=50)
charger = simpy.Resource(env, capacity=1)
jobs = simpy.Store(env)
job_signal = env.event()
env.process(other_robot(env, charger))
env.process(robot_loop(env, battery, charger, jobs, job_signal))
env.process(order(env, jobs, job_signal))
env.run()
