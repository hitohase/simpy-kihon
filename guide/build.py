"""guide.html を組み立てる。例のコードと出力は out/*.txt からそのまま埋め込む。

  python build.py          # 例を全部実行して out/ を作り直し、../guide.html を書く
  python build.py --check  # 例を実行し直し、out/・再生データ・guide.html が一致するか確かめる

再生データ（out/*.trace.json）は tracer.py で例をそのまま動かして記録する。
記録中に print された文字をつなぐと、ふつうに実行した出力と同じになることも確かめる。
3D 再生の記録（out/*.json）は、例を --json 付きで動かして取る。--check では、3D ページと同じ
「時刻 → 位置」の決まり（replay3d-core.js）を node で動かし、例が Python で出した位置と一致するかも見る。
"""
import html, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PAGE = HERE.parent / "guide.html"


def run(name):
    r = subprocess.run([sys.executable, str(HERE / f"{name}.py")], capture_output=True, text=True, cwd=HERE, timeout=120)
    if r.returncode:
        raise SystemExit(f"{name}.py failed:\n{r.stderr}")
    return r.stdout


def run_trace(name):
    r = subprocess.run([sys.executable, str(HERE / "tracer.py"), f"{name}.py"], capture_output=True, text=True, cwd=HERE, timeout=120)
    if r.returncode:
        raise SystemExit(f"tracer {name}.py failed:\n{r.stderr}")
    return r.stdout


def run_json(name):
    r = subprocess.run([sys.executable, str(HERE / f"{name}.py"), "--json"], capture_output=True, text=True, cwd=HERE, timeout=120)
    if r.returncode:
        raise SystemExit(f"{name}.py --json failed:\n{r.stderr}")
    return r.stdout


def node_check(name):
    """3D ページの決まりで計算した位置が、例の出力（Python の計算）と同じか。node がなければ None。"""
    try:
        r = subprocess.run(["node", str(HERE / "check3d.js"), str(OUT / f"{name}.json")], capture_output=True, text=True, timeout=60)
    except FileNotFoundError:
        return None
    want = [l for l in (OUT / f"{name}.txt").read_text(encoding="utf-8").splitlines() if l.startswith("  ")]
    return r.returncode == 0 and r.stdout.splitlines() == want


def three_block(name):
    js = (OUT / f"{name}.json").read_text(encoding="utf-8").strip().replace("</", "<\\/")
    return (f'<div class="r3d" data-src="{name}.py"><script type="application/json">{js}</script>'
            f'<noscript><p class="note">3D 再生には JavaScript が要ります。</p></noscript></div>')


def player_block(data, caption):
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<div class="player" data-caption="{html.escape(caption)}">'
            f'<script type="application/json">{js}</script>'
            f'<noscript><p class="note">再生には JavaScript が要ります。</p></noscript></div>')


def play(spec):
    name, _, env = spec.partition(":")
    steps = json.loads((OUT / f"{name}.trace.json").read_text(encoding="utf-8"))["steps"]
    if env:
        steps = [x for x in steps if x["env"] == int(env)]
    return player_block({"steps": steps}, f"一歩ずつ再生（{name}.py）")


def log_player(name):
    last = (OUT / f"{name}.txt").read_text(encoding="utf-8").strip().splitlines()[-1]
    return player_block(json.loads(last), f"一歩ずつ再生（{name}.py）")


def code_block(name):
    src = (HERE / f"{name}.py").read_text(encoding="utf-8").rstrip("\n")
    lines = []
    for line in src.split("\n"):
        e = html.escape(line)
        m = re.search(r"(\s#\s.*|^#.*)$", e)
        if m:
            e = e[:m.start()] + f'<span class="cm">{e[m.start():]}</span>'
        lines.append(e)
    return (f'<div class="code"><div class="code-h"><span>{name}.py</span></div>'
            f'<pre><code>{chr(10).join(lines)}</code></pre></div>')


def out_block(name):
    txt = (OUT / f"{name}.txt").read_text(encoding="utf-8").rstrip("\n")
    return (f'<div class="out"><div class="code-h"><span>実行した出力</span></div>'
            f'<pre><samp>{html.escape(txt)}</samp></pre></div>')


# ---------------------------------------------------------------- timeline figures
def timeline(lanes, tmax, step, caption, width=640, unit="分", marks=()):
    # marks: 時刻を示す縦の点線。(時刻, 上の説明) か (時刻, 左の説明, 右の説明)
    right, laneh, top = 24, 36, 34 if marks else 14
    # 左の名前が長いときは、棒の始まりを右へずらす（全角 13px・半角 8px の見積もり）
    left = max(92, 20 + max(sum(13 if ord(c) > 255 else 8 for c in label) for label, _ in lanes))
    span = width - left - right
    x = lambda t: left + span * t / tmax
    h = top + laneh * len(lanes) + 48
    name, caption = caption.split("。", 1)   # 先頭の「例のファイル名。」はタイトルに回す
    title = f"全体（{name}）"
    s = [f'<svg viewBox="0 0 {width} {h}" role="img" aria-label="{html.escape(title + "。" + caption)}">']
    for i, (label, segs) in enumerate(lanes):
        y = top + i * laneh
        s.append(f'<line class="lane" x1="{left}" x2="{width-right}" y1="{y+18}" y2="{y+18}"/>')
        s.append(f'<text class="lbl" x="8" y="{y+22}">{html.escape(label)}</text>')
        for a, b, kind, text in segs:
            w = max(x(b) - x(a), 2)
            s.append(f'<rect class="seg-{kind}" x="{x(a):.1f}" y="{y+7}" width="{w:.1f}" height="22" rx="3"/>')
            if text:
                mid = x(a) + w / 2
                half = sum(13 if ord(c) > 255 else 7 for c in text) / 2 + 4
                for t, *_ in marks:   # 点線が棒の文字に重なるときは、広いほうの側へ寄せる
                    if abs(x(t) - mid) < half:
                        mid = (x(a) + x(t)) / 2 if x(t) - x(a) >= x(b) - x(t) else (x(t) + x(b)) / 2
                s.append(f'<text class="in-{kind}" x="{mid:.1f}" y="{y+22}" text-anchor="middle">{html.escape(text)}</text>')
    for t, *texts in marks:
        two = len(texts) == 2
        s.append(f'<line class="split" x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{6 if two else 24}" y2="{top + laneh * len(lanes) + 6}"/>')
        places = [(-8, "end"), (8, "start")] if two else [(0, "middle")]
        for text, (dx, anchor) in zip(texts, places):
            s.append(f'<text class="small" x="{x(t)+dx:.1f}" y="18" text-anchor="{anchor}">{html.escape(text)}</text>')
    ay = top + laneh * len(lanes) + 6
    s.append(f'<line class="axis" x1="{left}" x2="{width-right}" y1="{ay}" y2="{ay}"/>')
    t = 0
    while t <= tmax + 1e-9:
        s.append(f'<line class="axis" x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{ay}" y2="{ay+5}"/>')
        s.append(f'<text class="small" x="{x(t):.1f}" y="{ay+18}" text-anchor="middle">{t:g}</text>')
        t += step
    s.append(f'<text class="small muted" x="{width-right}" y="{ay+35}" text-anchor="end">時計（{unit}）</text>')
    s.append("</svg>")
    return f'<figure class="fig"><div class="fig-t">{title}</div><div class="scroll">{"".join(s)}</div><figcaption>{caption}</figcaption></figure>'


def seeds_chart():
    rows = []
    for line in (OUT / "10-random.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"seed (\d+): 1 台\s+([\d.]+) 分 / 2 台\s+([\d.]+) 分", line)
        if m:
            rows.append((int(m[1]), float(m[2]), float(m[3])))
    width, left, right, top, barh, gap, grouph = 640, 110, 100, 34, 15, 2, 44
    vmax = 4.5
    x = lambda v: left + (width - left - right) * v / vmax
    ay = top + grouph * len(rows)
    s = [f'<svg viewBox="0 0 {width} {ay + 40}" role="img" aria-label="seed ごとの平均の待ち時間。1 台と 2 台の比較">']
    s.append(f'<rect class="bar1" x="{left}" y="8" width="12" height="12" rx="2"/><text class="small" x="{left+18}" y="18">ロボット 1 台</text>')
    s.append(f'<rect class="bar2" x="{left+120}" y="8" width="12" height="12" rx="2"/><text class="small" x="{left+138}" y="18">ロボット 2 台</text>')
    for i, (seed, one, two) in enumerate(rows):
        y = top + i * grouph + 6
        s.append(f'<text class="lbl" x="8" y="{y + barh + 5}">seed {seed} の日</text>')
        for k, (robots, v, cls) in enumerate(((1, one, "bar1"), (2, two, "bar2"))):
            by, w = y + k * (barh + gap), x(v) - left
            r = min(4, w)
            s.append(f'<path class="{cls}" d="M{left},{by} h{w - r:.1f} q{r:.1f},0 {r:.1f},{r:.1f} v{barh - 2 * r:.1f} '
                     f'q0,{r:.1f} {-r:.1f},{r:.1f} h{-(w - r):.1f} z"><title>seed {seed}・{robots} 台: {v:.2f} 分</title></path>')
            s.append(f'<text class="small" x="{x(v) + 6:.1f}" y="{by + 12}">{robots} 台 {v:.2f} 分</text>')
    s.append(f'<line class="axis" x1="{left}" x2="{left}" y1="{top}" y2="{ay}"/>')
    s.append(f'<line class="axis" x1="{left}" x2="{width-right}" y1="{ay}" y2="{ay}"/>')
    for v in range(0, 5):
        s.append(f'<line class="axis" x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{ay}" y2="{ay+5}"/>')
        s.append(f'<text class="small" x="{x(v):.1f}" y="{ay+18}" text-anchor="middle">{v}</text>')
    s.append(f'<text class="small muted" x="{width-right}" y="{ay+34}" text-anchor="end">平均の待ち時間（分）</text></svg>')
    return ('<figure class="fig"><div class="fig-t">5 日分を比べる棒グラフ（10-random.py）</div><div class="scroll">' + "".join(s) +
            '</div><figcaption>2 台にすると、どの日も待ち時間が大きく減る。1 台のときの待ちは、日（seed）によって大きく違う。</figcaption></figure>')

def floor_map():
    """店の平面図。3D と同じ記録（out/13-record-charge-sim.json の floor）の座標と名前で描く。"""
    floor = json.loads((OUT / "13-record-charge-sim.json").read_text(encoding="utf-8"))["floor"]
    W, H, k, left, top = floor["size"]["w"], floor["size"]["h"], 1.6, 32, 26
    X, Y = lambda v: left + v * k, lambda v: top + v * k
    nodes = {n["id"]: n for n in floor["nodes"]}
    s = [f'<svg viewBox="0 0 640 {top + H * k + 16:g}" role="img" aria-label="店を上から見た平面図。場所と、交差点を通る道">',
         f'<rect class="box" x="{X(0)}" y="{Y(0)}" width="{W * k:g}" height="{H * k:g}" rx="4"/>',
         f'<text class="small muted" x="{X(0)}" y="{Y(0) - 8}">(0, 0)</text>',
         f'<text class="small muted" x="{X(W)}" y="{Y(0) - 8}" text-anchor="end">x = {W} →</text>',
         f'<text class="small muted" x="{X(0) - 6}" y="{Y(H)}" text-anchor="end">{H}</text>',
         f'<text class="small muted" x="{X(0) - 6}" y="{Y(H) - 16}" text-anchor="end">y↓</text>']
    for a in floor["areas"]:
        cls = "map-dock" if a.get("kind") == "dock" else "box-soft"
        s.append(f'<rect class="{cls}" x="{X(a["x"]):g}" y="{Y(a["y"]):g}" width="{a["w"] * k:g}" height="{a["h"] * k:g}" rx="3"/>')
    kitchen = next(a for a in floor["areas"] if a["name"] == "厨房")
    s.append(f'<text class="small muted" x="{X(kitchen["x"] + kitchen["w"] / 2):g}" y="{Y(kitchen["y"] + kitchen["h"] / 2) + 4:g}" text-anchor="middle">厨房</text>')
    for p in floor["paths"]:
        a, c = (nodes[i] for i in p)
        s.append(f'<line class="axis" x1="{X(a["x"]):g}" y1="{Y(a["y"]):g}" x2="{X(c["x"]):g}" y2="{Y(c["y"]):g}"/>')
    # 名前を置く向き（点からのずれと、文字のそろえ方）
    side = {"SHELF": (0, -10, "middle"), "DRINK": (0, -10, "middle"), "SEAT_A": (0, -10, "middle"),
            "KITCHEN": (-9, -7, "end"), "SEAT_B": (9, -7, "start"), "RETURN": (0, -11, "middle"),
            "DISH": (0, 21, "middle"), "HOME": (0, 22, "middle"), "CHG_W": (11, 4, "start"), "CHG_E": (0, 22, "middle")}
    for n in floor["nodes"]:
        x, y = X(n["x"]), Y(n["y"])
        if n["kind"] == "junction":
            s.append(f'<circle class="map-junction" cx="{x:g}" cy="{y:g}" r="3"/>')
            s.append(f'<text class="small muted halo" x="{x + 5:g}" y="{y - 5:g}">{n["id"]}</text>')
            continue
        if n["kind"] == "charger":
            s.append(f'<rect class="map-charger" x="{x - 6:g}" y="{y - 6:g}" width="12" height="12" rx="2"/>')
        else:
            s.append(f'<circle class="map-spot" cx="{x:g}" cy="{y:g}" r="6"/>')
        dx, dy, anchor = side[n["id"]]
        s.append(f'<text class="small halo" x="{x + dx:g}" y="{y + dy:g}" text-anchor="{anchor}">{html.escape(n["name"])}</text>')
    s.append("</svg>")
    cap = f"店を上から見た図（{W} m × {H} m）。丸は配膳の場所と待機場所、四角い印は充電ステーション、N1〜S4 の小さい点は交差点、線は通れる道。"
    return f'<figure class="fig"><div class="fig-t">店の平面図（sample_restaurant.json）</div><div class="scroll">{"".join(s)}</div><figcaption>{cap}</figcaption></figure>'


FIGS = {
    "until": timeline(
        [("ロボット", [(0, 3, "busy", "行き 3"), (3, 7, "busy", "帰り 4")])], 8, 1,
        "01b-until.py。縦の点線が時刻 5。run(until=5) はここで止まる（帰りの途中）。もう一度 run() すると、残りの 5 → 7 が進む。",
        marks=[(5, "① run(until=5) で進む分", "② 次の run()")]),
    "many": timeline(
        [("ロボA", [(0, 3, "busy", "3"), (3, 6, "busy", "3")]),
         ("ロボB", [(0, 5, "alt", "5"), (5, 10, "alt", "5")])], 10, 1,
        "04-many.py。2 台が同じ時計の上で動く。縦の点線は、ロボットが戻った時刻（ロボA は 3 と 6、ロボB は 5 と 10）。棒の中の数字は 1 往復の分数。",
        marks=[(3, "A 戻る"), (5, "B 戻る"), (6, "A 戻る"), (10, "B 戻る")]),
    "event": timeline(
        [("厨房", [(0, 7, "alt", "調理 7 分")]), ("ロボット", [(0, 7, "wait", "yield ready（待つ）")])], 8, 1,
        "05-event.py。ロボットは知らせ（event）を待って止まる。厨房が succeed() した時刻 7 に動き出す。",
        marks=[(7, "時刻 7 で succeed()")]),
    "anyof": timeline(
        [("満タン", [(0, 30, "wait", "timeout(30)")]), ("お客の呼び出し", [(0, 12, "alt", "12 分後")]),
         ("ロボット", [(0, 12, "busy", "充電")])], 30, 5,
        "06-anyof.py。2 つの出来事のうち早いほう（12 分の呼び出し）でロボットが動く。",
        marks=[(12, "12 分でロボットが再開")]),
    "resource": timeline(
        [("ロボ1", [(0, 5, "busy", "充電")]),
         ("ロボ2", [(1, 5, "wait", "待つ"), (5, 10, "busy", "充電")]),
         ("ロボ3", [(2, 10, "wait", "待つ"), (10, 15, "busy", "充電")])], 15, 1,
        "07-resource.py。充電器は 1 台なので、着いた順に並んで待つ（点線の枠 = 順番待ち）。"),
    "store": timeline(
        [("棚（Store）", [(4, 5, "wait", ""), (6, 8, "wait", "卓3")]),
         ("ロボット", [(2, 5, "busy", "卓1"), (5, 8, "busy", "卓2"), (8, 11, "busy", "卓3")])], 11, 1,
        "08-store.py。料理は 2・4・6 分にでき、棚に置かれる。縦の点線は料理ができた時刻。ロボットが運んでいる間は棚で待つ（点線の枠）。",
        marks=[(2, "卓1 ができる"), (4, "卓2 ができる"), (6, "卓3 ができる")]),
    "measure": timeline(
        [("注文1（時刻0）", [(0, 3, "busy", "")]),
         ("注文2（時刻1）", [(1, 3, "wait", "2"), (3, 6, "busy", "")]),
         ("注文3（時刻2）", [(2, 6, "wait", "4"), (6, 9, "busy", "")]),
         ("注文4（時刻8）", [(8, 9, "wait", "1"), (9, 12, "busy", "")])], 12, 1,
        "09-measure.py。点線の枠が待ち時間（中の数字）。これを waits に 1 つずつためる。"),
}


def build():
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    page = re.sub(r"\[\[code:([\w-]+)\]\]", lambda m: code_block(m[1]), tpl)
    page = re.sub(r"\[\[out:([\w-]+)\]\]", lambda m: out_block(m[1]), page)
    page = re.sub(r"\[\[play:([\w:-]+)\]\]", lambda m: play(m[1]), page)
    page = re.sub(r"\[\[log:([\w-]+)\]\]", lambda m: log_player(m[1]), page)
    page = re.sub(r"\[\[three:([\w-]+)\]\]", lambda m: three_block(m[1]), page)
    page = page.replace("/*[[corejs]]*/", (HERE / "replay3d-core.js").read_text(encoding="utf-8"))
    page = re.sub(r"\[\[fig:(\w+)\]\]", lambda m: seeds_chart() if m[1] == "seeds" else floor_map() if m[1] == "floor" else FIGS[m[1]], page)
    left = re.findall(r"\[\[(?:code|out|fig|play|log|three):[^\]]*\]\]", page)
    if left:
        raise SystemExit(f"unfilled: {left}")
    return page


NAMES = sorted(p.stem for p in HERE.glob("[01]*.py")) + ["quiz-check"]
THREED = sorted(set(re.findall(r"\[\[three:([\w-]+)", (HERE / "template.html").read_text(encoding="utf-8"))))
TRACED = sorted(set(re.findall(r"\[\[play:([\w-]+)", (HERE / "template.html").read_text(encoding="utf-8"))))

if __name__ == "__main__":
    if "--check" in sys.argv:
        bad = [n for n in NAMES if run(n) != (OUT / f"{n}.txt").read_text(encoding="utf-8")]
        bad_tr = []
        for n in TRACED:
            tr = run_trace(n)
            text = "".join(x["text"] for x in json.loads(tr)["steps"])
            if tr != (OUT / f"{n}.trace.json").read_text(encoding="utf-8") or text != (OUT / f"{n}.txt").read_text(encoding="utf-8"):
                bad_tr.append(n)
        bad_3d = [n for n in THREED if run_json(n) != (OUT / f"{n}.json").read_text(encoding="utf-8")]
        pos = {n: node_check(n) for n in THREED}
        bad_pos = [n for n, ok in pos.items() if ok is False]
        page_ok = PAGE.read_text(encoding="utf-8") == build()
        print(f"例 {len(NAMES)} 本を実行し直した。out/ と違う: {bad or 'なし'}。"
              f"再生データ {len(TRACED)} 本を記録し直した。違う: {bad_tr or 'なし'}。"
              f"3D の記録 {len(THREED)} 本を取り直した。違う: {bad_3d or 'なし'}。"
              f"3D ページの位置が Python と一致: {'node がなく未確認' if None in pos.values() else not bad_pos}。"
              f"guide.html が今の結果と一致: {page_ok}")
        sys.exit(1 if bad or bad_tr or bad_3d or bad_pos or not page_ok else 0)
    OUT.mkdir(exist_ok=True)
    for n in NAMES:
        (OUT / f"{n}.txt").write_text(run(n), encoding="utf-8")
    for n in TRACED:
        tr = run_trace(n)
        if "".join(x["text"] for x in json.loads(tr)["steps"]) != (OUT / f"{n}.txt").read_text(encoding="utf-8"):
            raise SystemExit(f"{n}: 記録中の出力が、ふつうに実行した出力と違う")
        (OUT / f"{n}.trace.json").write_text(tr, encoding="utf-8")
    for n in THREED:
        (OUT / f"{n}.json").write_text(run_json(n), encoding="utf-8")
        if node_check(n) is False:
            raise SystemExit(f"{n}: 3D ページの位置が、Python で計算した位置と違う")
    PAGE.write_text(build(), encoding="utf-8")
    print("wrote", PAGE)
