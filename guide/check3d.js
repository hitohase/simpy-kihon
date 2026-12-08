// 3D ページと同じ決まり（replay3d-core.js）で、13-record-charge-sim.py が出した確かめ用の時刻の位置を計算する。
// 使い方: node check3d.js out/13-record-charge-sim.json
const fs = require("fs");
const core = require("./replay3d-core.js");
const rec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
for (const t of [rec.start + 600, rec.start + 1800, rec.start + 3000]) {
  for (const r of rec.robots) {
    const p = core.poseAt(rec, r.who, t, true);
    const hh = 10 + Math.floor(t / 3600), mm = String(Math.floor((t % 3600) / 60)).padStart(2, "0");
    console.log(`  ${hh}:${mm} ${r.who} (${p.xy[0].toFixed(1)}, ${p.xy[1].toFixed(1)}) ${p.state} ${Math.round(p.soc * 100)}%`);
  }
}
