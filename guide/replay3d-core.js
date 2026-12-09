// 3D 再生の「時刻 → 様子」の決まり。描画（three.js）とは分けてある。node からも読める（build.py --check が使う）。
const Replay3DCore = (() => {
  function along(path, f) {
    f = Math.min(Math.max(f, 0), 1);
    const segs = [];
    let total = 0;
    for (let i = 0; i + 1 < path.length; i++) {
      const a = path[i], b = path[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      segs.push([a, b, l]); total += l;
    }
    const goal = f * total;
    let d = 0;
    for (const [a, b, l] of segs) {
      if (d + l >= goal && l > 0) { const k = (goal - d) / l; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; }
      d += l;
    }
    return path[path.length - 1];
  }
  // なめらか: 移動の間を、道に沿ってまっすぐ補間する
  function smoothPose(rec, who, t) {
    const r = rec.robots.find(x => x.who === who);
    let xy = r.xy, state = r.state, soc = r.soc, job = r.job, mv = r.move;
    for (const e of rec.events) {
      if (e.t > t) break;
      if (e.who !== who) continue;
      if (e.what === "move") mv = e; else { state = e.what; soc = e.soc; job = e.job; }
    }
    if (mv && mv.t <= t) xy = along(mv.path, mv.until > mv.t ? (t - mv.t) / (mv.until - mv.t) : 1);
    return {xy, state, soc, job};
  }
  // 記録にある時刻だけ
  function lastEventTime(rec, t) {
    let last = rec.start;
    for (const e of rec.events) { if (e.t > t) break; last = e.t; }
    return last;
  }
  function nextEventTime(rec, t) {
    for (const e of rec.events) if (e.t > t + 1e-9) return e.t;
    return rec.end;
  }
  function poseAt(rec, who, t, smooth = true) {
    return smoothPose(rec, who, smooth ? t : lastEventTime(rec, t));
  }
  // 受け取り前の注文: 注文が来て、まだどのロボットも受け取っていない（pickup になっていない）もの。
  // 取りに向かっている間（to_pickup）は残る
  function waitingAt(rec, t) {
    const taken = new Set(), list = [...rec.waiting];
    for (const e of rec.events) {
      if (e.t > t) break;
      if (e.what === "order") list.push(e);
      if (e.what === "pickup" && e.job != null) taken.add(e.job);
    }
    return list.filter(o => !taken.has(o.job));
  }
  return {along, poseAt, lastEventTime, nextEventTime, waitingAt};
})();
if (typeof module !== "undefined") module.exports = Replay3DCore;
