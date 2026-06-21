# analyze_baseline.py — 基準キー(baseline.json)を作る／更新する（PC側で実行）
#
# 第3回「ノイズを測る」で、基準機を n=10 走らせた後に実行する。
# trials.csv から指定した条件ID(ふつう BASELINE)の行を集め、各指標の
# 平均・SD・有意差ライン(2×SD)を計算して baseline.json に書き出す（原則1「唯一の真実」）。
#
# 使い方（code/ フォルダで venv の python で）:
#   python analyze_baseline.py --id BL-2026-04-13
#   python analyze_baseline.py --id BL-2026-04-13 --cond BASELINE --kind straight
#     --kind straight … 直進（走行時間/走行距離/角度ズレ/停止ズレ）
#     --kind turn     … 回転（角度ズレ＝回転誤差 を平均で見る）
#
# 機体を作り直したら、新しい --id で作り直す（第10回）。古い baseline.json は消さない。

import os
import csv
import json
import argparse
import statistics
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(HERE, "data", "trials.csv")

COND_ID_COL = 2

# (出力キー, CSV列名, 列インデックス)
STRAIGHT_METRICS = [
    ("走行時間_秒", "走行時間", 14),
    ("走行距離_mm", "走行距離", 15),
    ("角度ズレ_度", "角度ズレ", 16),
    ("停止ズレ_cm", "停止ズレ", 17),
]
TURN_METRICS = [
    ("回転誤差_度", "角度ズレ", 16),   # 回転は角度ズレ列＝回転誤差。平均(クセ)で見る
    ("回転時間_秒", "走行時間", 14),
]


def read_rows(csv_path, cond_id):
    if not os.path.exists(csv_path):
        raise SystemExit("！ {} がありません。先に record.py で計測してください。".format(csv_path))
    rows = []
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for r in reader:
            if len(r) > COND_ID_COL and r[COND_ID_COL] == cond_id:
                rows.append(r)
    return rows


def to_floats(rows, col):
    vals = []
    for r in rows:
        if len(r) > col and r[col].strip():
            try:
                vals.append(float(r[col]))
            except ValueError:
                pass
    return vals


def summarize(vals):
    if len(vals) < 2:
        return None
    mean = round(statistics.mean(vals), 3)
    sd = round(statistics.stdev(vals), 3)      # 標本標準偏差
    return {"平均": mean, "SD": sd, "有意差ライン_2SD": round(2 * sd, 3)}


def main():
    parser = argparse.ArgumentParser(description="基準キー baseline.json を作る/更新する")
    parser.add_argument("--id", required=True, help="基準キーID 例: BL-2026-04-13")
    parser.add_argument("--cond", default="BASELINE", help="集計する条件ID")
    parser.add_argument("--kind", default="straight", choices=["straight", "turn"])
    parser.add_argument("--csv", default=DEFAULT_CSV)
    parser.add_argument("--desc", default="", help="説明（任意）")
    args = parser.parse_args()

    rows = read_rows(args.csv, args.cond)
    if not rows:
        raise SystemExit("！ 条件ID '{}' の行が trials.csv にありません。".format(args.cond))

    metrics = STRAIGHT_METRICS if args.kind == "straight" else TURN_METRICS
    noise = {"n": len(rows)}
    for key, _name, col in metrics:
        s = summarize(to_floats(rows, col))
        if s is not None:
            noise[key] = s

    out_path = os.path.join(HERE, "data", "baseline.json")
    data = {
        "id": args.id,
        "created": date.today().isoformat(),
        "kind": args.kind,
        "description": args.desc or "条件 {} を n={} で測定".format(args.cond, len(rows)),
        "noise": noise,
        "判定の使い分け": {
            "直進": "SD（ばらつき）で判定。走行距離・停止ズレ・角度ズレの SD を見る",
            "回転": "平均誤差（クセ）で判定。回転誤差の平均を見る",
        },
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("→ {} を作りました（id={}, n={}）".format(out_path, args.id, len(rows)))
    print(json.dumps(noise, ensure_ascii=False, indent=2))
    print()
    print("※ config.py の BASELINE_ID を '{}' に合わせるのを忘れずに。".format(args.id))


if __name__ == "__main__":
    main()
