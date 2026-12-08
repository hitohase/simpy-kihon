"""SimPy の例をそのまま動かし、出来事を 1 つ処理するたびに状態を記録する（例のコードは変えない）。

  python tracer.py 04-many.py > 04-many.json

記録するもの: 時計、そのステップで print された文字、各プロセスの状態、Resource・Store・Container の中身。
"""
import contextlib, io, json, sys
import simpy
from simpy.core import Environment
from simpy.events import Condition, Event, Initialize, Process, Timeout
from simpy.resources.base import BaseResource
from simpy.resources.container import Container, ContainerGet, ContainerPut
from simpy.resources.resource import Request, Resource
from simpy.resources.store import Store, StoreGet, StorePut

JP = {"robot": "ロボット", "kitchen": "厨房", "customer": "お客", "orders": "注文", "order": "注文"}


def num(x):
    return int(x) if float(x).is_integer() else round(x, 3)


def trace(path):
    procs, resources, steps = [], [], []
    g = {"__name__": "__main__", "__file__": path}
    buf = io.StringIO()
    keep = {}

    def label_of(gen, env):
        loc = gen.gi_frame.f_locals if gen.gi_frame else {}
        fn = gen.__name__
        if isinstance(loc.get("name"), str):
            return loc["name"]
        if "t" in loc and isinstance(loc["t"], (int, float)):
            # 時刻 t を持つプロセス（注文）は、作った順の番号にする（注文1・注文2…）
            base = JP.get(fn, fn)
            return f"{base}{1 + sum(1 for p in procs if p.env is env and p._tr_base == base)}"
        base = JP.get(fn, fn)
        same = sum(1 for p in procs if p._tr_base == base)
        return base if not same else f"{base}{same + 1}"

    def proc_init(self, env, generator):
        self._tr_label = label_of(generator, env)
        self._tr_base = self._tr_label.rstrip("0123456789") if "t" in generator.gi_frame.f_locals else self._tr_label
        procs.append(self)
        keep["Process"](self, env, generator)

    def timeout_init(self, env, delay, value=None):
        self._tr_end = env.now + delay
        keep["Timeout"](self, env, delay, value)

    def res_init(self, env, *a, **k):
        resources.append(self)
        keep["BaseResource"](self, env, *a, **k)

    def state(p):
        if not p.is_alive:
            return ["done", "おわり"]
        t = p._target
        if isinstance(t, Initialize):
            return ["wait", "まだ始まっていない"]
        if isinstance(t, Timeout):
            return ["busy", f"timeout（{num(t._tr_end)} まで）"]
        if isinstance(t, Request):
            return ["wait", "順番待ち"]
        if isinstance(t, StoreGet):
            return ["wait", "棚に物が来るのを待つ"]
        if isinstance(t, StorePut):
            return ["wait", "棚に置く"]
        if isinstance(t, (ContainerGet, ContainerPut)):
            return ["wait", "量の出し入れ"]
        if isinstance(t, Condition):
            return ["wait", "どれか早いほうを待つ"]
        if isinstance(t, Process):
            return ["wait", "別のプロセスの終わりを待つ"]
        return ["wait", "event を待つ"]

    def name_of(r, i):
        for k, v in g.items():
            if v is r:
                return k
        for p in procs:  # 関数の中で作ったもの: プロセスが見ている変数の名前
            fr = p._generator.gi_frame
            for k, v in (fr.f_locals.items() if fr else ()):
                if v is r:
                    r._tr_name = k
        if getattr(r, "_tr_name", None):
            return r._tr_name
        return f"{type(r).__name__}{i + 1}"

    def lbl(req):
        return req.proc._tr_label if req.proc is not None else "?"

    def snap(env):
        text = buf.getvalue()
        buf.seek(0); buf.truncate()
        res = []
        for i, r in enumerate(resources):
            if r._env is not env:
                continue
            if isinstance(r, Resource):
                res.append({"kind": "resource", "name": name_of(r, i), "cap": r.capacity,
                            "users": [lbl(q) for q in r.users], "queue": [lbl(q) for q in r.queue]})
            elif isinstance(r, Store):
                res.append({"kind": "store", "name": name_of(r, i), "items": [str(x) for x in r.items]})
            elif isinstance(r, Container):
                res.append({"kind": "container", "name": name_of(r, i), "level": num(r.level), "cap": num(r.capacity)})
        s = {"env": env_ref.index(env), "t": num(env.now), "text": text,
             "procs": [[p._tr_label, *state(p)] for p in procs if p.env is env], "res": res}
        prev = steps[-1] if steps else None
        if prev and not text and all(prev[k] == s[k] for k in ("env", "t", "procs", "res")):
            return
        steps.append(s)

    def step(self):
        if not steps or buf.getvalue():
            snap(self)
        try:
            keep["step"](self)
        finally:
            snap(self)

    keep.update(Process=Process.__init__, Timeout=Timeout.__init__, BaseResource=BaseResource.__init__, step=Environment.step)
    Process.__init__, Timeout.__init__, BaseResource.__init__, Environment.step = proc_init, timeout_init, res_init, step
    env_ref = []
    env_init = Environment.__init__
    def env_init2(self, *a, **k):
        env_ref.append(self)
        env_init(self, *a, **k)
    Environment.__init__ = env_init2
    try:
        src = open(path, encoding="utf-8").read()
        with contextlib.redirect_stdout(buf):
            exec(compile(src, path, "exec"), g)
        if buf.getvalue() or not steps:
            snap(env_ref[-1])
    finally:
        Process.__init__, Timeout.__init__, BaseResource.__init__, Environment.step = (
            keep["Process"], keep["Timeout"], keep["BaseResource"], keep["step"])
        Environment.__init__ = env_init
    return {"steps": steps}


if __name__ == "__main__":
    print(json.dumps(trace(sys.argv[1]), ensure_ascii=False))
