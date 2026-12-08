# SimPy のきほん

Python のシミュレーション用ライブラリ [SimPy](https://simpy.readthedocs.io/en/4.1.2/) を、ゼロから順に学ぶ教科書です。SimPy も Python のジェネレーターも知らなくて大丈夫です。最後の章で、サンプルアプリ charge-sim（配膳ロボットの充電計画）が中で何をしているかを読み解きます。

- 教科書（HTML）: <ブログの教科書のページの URL>（このリポジトリの `guide.html` と同じもの）
- 例のコード: `guide/*.py`（章ごとに 1〜3 本）。出力は `guide/out/`
- 出てくるお店・人数・時間・ロボット・充電器の数値はすべて架空です。

## 章と連載

ブログの連載（全 8 回）へのリンクは、公開したら下の表に足します。

| 回 | 題 | 章 | 例のコード | 記事 |
|---|---|---|---|---|
| 1 | SimPy の時計はどう進む？ | はじめに・1・2 | `01-clock.py` `01b-until.py` `02-record.py` | （公開後） |
| 2 | yield で止めて再開する | 3・4 | `03-generator.py` `03b-simpy-yield.py` `04-many.py` | （公開後） |
| 3 | 待ち合わせと「早いほう」 | 5・6 | `05-event.py` `06-anyof.py` `06b-allof.py` | （公開後） |
| 4 | 順番待ちと置き場 | 7・8 | `07-resource.py` `08-store.py` `08b-container.py` | （公開後） |
| 5 | 平均だけでは足りない | 9・10 | `09-measure.py` `10-random.py` | （公開後） |
| 6 | 配膳ロボットのシミュレーターを読む | 11 | `11-charge-sim.py` `11b-charge-loop.py` `11c-charge-loop-40.py` | （公開後） |
| 7 | 記録を three.js で 3D にする | 12 | `12-export.py` | （公開後） |
| 8 | LLM でアニメーションを作る | 13・用語集 | `13-record-charge-sim.py` | （公開後） |

## 動かし方

Python 3.12 と SimPy 4.1.2 で確かめています（macOS）。

```sh
git clone https://github.com/hitohase/simpy-kihon.git
git clone https://github.com/hitohase/charge-sim.git     # 11・13 章だけで使う。simpy-kihon と同じフォルダに置く
cd simpy-kihon
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python guide/01-clock.py         # 例を 1 本動かす
.venv/bin/python guide/build.py --check    # 全部の例を動かし、出力・再生データ・guide.html が一致するか確かめる
.venv/bin/python guide/build.py            # out/ と guide.html を作り直す
```

### 11・13 章（charge-sim を読む例）

`11-charge-sim.py` と `13-record-charge-sim.py` は、別のリポジトリ [charge-sim](https://github.com/hitohase/charge-sim) のコードを読みます（書き換えません）。場所は次の順で決めます。

1. 環境変数 `CHARGE_SIM_DIR` があれば、そこ（例: `CHARGE_SIM_DIR=/path/to/charge-sim .venv/bin/python guide/11-charge-sim.py`）
2. なければ、このリポジトリと同じフォルダに並べた `charge-sim/`（上の clone の形）

### メモ

- `build.py --check` は、node があれば 3D 再生の位置（`check3d.js`）も確かめます。なければその確認だけ飛ばします。
- `guide.html` は 1 つのファイルで完結しています。開くと three.js r128（cdnjs、MIT License）と Google Fonts（Zen Kaku Gothic New・JetBrains Mono）をネットから読み込みます。

## ファイル

```
guide.html              教科書（build.py が作る）
guide/
  01-clock.py …         例（章の番号順）
  build.py              例を動かして out/ と guide.html を作る・確かめる
  template.html         教科書の本文（例のコードと出力は build.py が埋め込む）
  tracer.py             一歩ずつ再生の記録を取る
  quiz-check.py         確かめ問題の答えを動かして確かめる
  replay3d-core.js      3D 再生の「時刻 → 位置」の決まり（check3d.js と guide.html が使う）
  check3d.js            3D 再生の位置を node で確かめる
  out/                  例の出力（*.txt）・再生データ（*.trace.json）・3D の記録（*.json）
```

## ライセンス

- コード（`guide/` の `*.py`・`*.js`、`build.py` など）: MIT License（[LICENSE](LICENSE)）
- 教科書の文章と図（`guide.html`、`guide/template.html` の本文）: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)。出典として「SimPy のきほん（hitohase）」とリンクを書けば、改変・再配布できます。
