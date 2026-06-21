# code — V3 サンプルコード（ひな形）

このフォルダは教材 V3 の**サンプルコード（ひな形）**です。完成品ではありません。
**自分の実機に合わせて `config.py` を直してから**使います（原則2）。

## 設計の考え方（V2 からの変更点）

V2 を中学生とコーチが実際に試して見つかった問題を、ここで直しています。

| V2 の問題 | V3 での直し方 |
|---|---|
| ホイール径を `56` と決めつけ、全データが 11% ズレた | **第1回で実測**。`config.py` の `WHEEL_DIAMETER` 1か所に集約し、`check_env.py` で距離検算 |
| 同じ値を各ファイルに直書き（径が 56 のまま残る等の不整合） | **`config.py` が唯一の真実**。各スクリプトは `setup.build_robot()` で読む |
| `03_drive_250/300/350…` とファイルを量産 | **1本の `measure_straight.py` の【条件パラメータ】を書き換える**だけ |
| 基準（ベースライン）が章ごとに揺れ、口頭でしか持っていない | **`baseline.json`（基準キー）に固定**。`analyze_baseline.py` が平均・SD・有意差ラインを自動計算 |
| どの基準と比べたか後から不明 | `trials.csv` に **`baseline_id` 列**を追加（全20列） |
| `DRIFT_BIAS` の決め方が無いのに「再確認しろ」とだけ書いてあった | `config.py` に置き、`measure_straight_gyro.py`／第8回で測って決める |

## ファイル一覧

### 設定（まずここ）
- **`config.py`** … このロボット1台の設定（唯一の真実）。`★`マーカーの値だけ直す。
- **`setup.py`** … `config.py` を読んで DriveBase を組み立てる＋記録用CSV行を作る共有部品。

### ハブで動かす（計測）
- **`check_env.py`** … 第1回。前進/回転の向き・距離の検算。`MODE` を切り替えて1つずつ。
- **`measure_straight.py`** … 直進1回計測（基準機ノイズ・速度比較などに使う万能ひな形）。
- **`measure_straight_gyro.py`** … 第7回。ジャイロ補正（Pコントローラ）つき直進。
- **`measure_turn.py`** … 回転1回計測（回転速度ごとの誤差）。

### PC で動かす（記録・分析）
- **`record.py`** … ハブの出力を取得して `data/trials.csv`（＋時系列）に自動保存。
- **`analyze_baseline.py`** … 第3回。`trials.csv` から基準キー `data/baseline.json` を作る。
- **`plot.py`** … 第5回。基準SDバンドつきグラフ `data/plot.png` を描く。

### データ
- `data/baseline.template.json` … 基準キーのひな形（中身を見て構造を理解する用）。
- `data/trials.csv` … 実行すると自動生成（git 管理外）。

## 使い方（基本の流れ）

> **初回のインストール（Pybricks ファームウェア・Python・接続確認）は `../SETUP.md` を参照。** ここはそれが済んでいる前提の日々の操作です。

```bash
# 0) 準備（PC側・最初に1回）
python -m venv .venv
.venv\Scripts\activate          # Windows（macOS/Linux は source .venv/bin/activate）
pip install -r requirements.txt

# 1) 第1回: config.py を実機に合わせて直す → 検算（MODE を順に変えて実行）
python record.py check_env.py --name 'MyHub'

# 2) 第3回: 基準機を 10 回（↑キーで同じコマンドを呼び直すだけ。試行番号は自動）
python record.py measure_straight.py --name 'MyHub'    # ×10

# 3) 基準キーを作る（平均・SD・有意差ラインを自動計算）
python analyze_baseline.py --id BL-2026-04-13
#   → config.py の BASELINE_ID を BL-2026-04-13 に合わせる

# 4) 第4回以降: 1変数だけ変えて比較（measure_straight.py の【条件パラメータ】を編集）
python record.py measure_straight.py --name 'MyHub'    # スカウト1→ズーム5→確定10

# 5) 第5回: 見える化
python plot.py --x 速度 --y 角度ズレ
```

> **▷（実行）ボタンは使わない**。`launch.json` を無視して別のやり方で動いてしまう。
> 必ず `record.py` 経由（または F5）で動かすこと。

## 実機で import が通らないとき（重要・要確認）

`measure_*.py` は `config.py` / `setup.py` を `import` します。`pybricksdev` で
ハブに送るとき、これらの追加ファイルがハブ側で見つからないと動かないことがあります。
**まず `check_env.py` が動くかで import の可否を確かめてください。**

- 動く → そのまま `config.py` 集約方式で進める（推奨）。
- 動かない（config が見つからない等）→ 各 `measure_*.py` の先頭に、`config.py` の値と
  `build_robot()` / `make_row()` の中身を**直接コピー**した「自己完結版」に切り替える。
  その場合も**数値の出どころは config.py に一本化**し、コピーであることをコメントで明記する。

## 記録フォーマット（`trials.csv` 20列）

```
日付,回,条件ID,baseline_id,n,トレッド,重さ,駆動輪,速度,Pゲイン,DRIFT_BIAS,
重心,アタッチメント,試行番号,走行時間,走行距離,角度ズレ,停止ズレ,左右速度差,メモ
```

- 回転テストでは「速度=回転の速さ / 走行距離=実際の回転角 / 角度ズレ=回転誤差」に流用。
- 列の意味は `../付録-記録シート.md` を参照。
