# record.py — ハブの出力(print)を取得して CSV に保存する（PC側で実行）
#
# measure_*.py を pybricksdev で実行し、出力を取り出して保存する:
#   ・「記録用CSV」見出しの次の1行 → data/trials.csv（まとめ・20列）
#   ・「@TS,...」で始まる各行       → data/timeseries.csv（時系列・あれば）
# どちらにも日付(今日)と試行番号(同じ条件IDの連番)を自動で付ける。
# n=10 取るには ↑キーで同じコマンドを呼び直すだけ（試行番号は 1→10 と自動で増える）。
#
# 使い方（code/ フォルダで、venv の python で実行）:
#   python record.py                       # 既定では measure_straight.py を実行
#   python record.py measure_turn.py       # 回転を計測
#   python record.py measure_straight.py --name 'MyHub'   # ハブ名を指定

import sys
import os
import csv
import argparse
import subprocess
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(HERE, "data", "trials.csv")
DEFAULT_TS = os.path.join(HERE, "data", "timeseries.csv")

MARKER = "記録用CSV"   # この見出しの次の行が まとめCSVデータ行
TS_PREFIX = "@TS,"     # この接頭辞で始まる行が 時系列データ

# trials.csv（20列）の列位置（付録の定義に合わせる）
DATE_COL = 0
COND_ID_COL = 2
TRIAL_COL = 13         # ★V2 は 12。baseline_id 列が増えて 13 になった

CSV_HEADER = ("日付,回,条件ID,baseline_id,n,トレッド,重さ,駆動輪,速度,Pゲイン,"
              "DRIFT_BIAS,重心,アタッチメント,試行番号,走行時間,走行距離,角度ズレ,"
              "停止ズレ,左右速度差,メモ")
TS_HEADER = "日付,条件ID,試行,経過ms,走行距離,角度,左モーター角度,右モーター角度"


def extract_row(output_text):
    lines = output_text.splitlines()
    for i, line in enumerate(lines):
        if MARKER in line:
            for nxt in lines[i + 1:]:
                if nxt.strip():
                    return nxt.strip()
    return None


def extract_ts_rows(output_text):
    rows = []
    for line in output_text.splitlines():
        if line.startswith(TS_PREFIX):
            rows.append(line[len(TS_PREFIX):].strip())
    return rows


def next_trial_number(csv_path, cond_id):
    if not os.path.exists(csv_path):
        return 1
    count = 0
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for r in reader:
            if len(r) > COND_ID_COL and r[COND_ID_COL] == cond_id:
                count += 1
    return count + 1


def fill_row(row, date_str, trial_num):
    cells = row.split(",")
    if len(cells) <= TRIAL_COL:
        return row
    if not cells[DATE_COL]:
        cells[DATE_COL] = date_str
    if not cells[TRIAL_COL]:
        cells[TRIAL_COL] = str(trial_num)
    return ",".join(cells)


def ensure_header(csv_path, header):
    if not os.path.exists(csv_path) or os.path.getsize(csv_path) == 0:
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            f.write(header + "\n")


def main():
    parser = argparse.ArgumentParser(description="ハブ出力を取得して CSV に記録")
    parser.add_argument("program", nargs="?", default="measure_straight.py")
    parser.add_argument("--name", default="Pybricks Hub")
    parser.add_argument("--csv", default=DEFAULT_CSV)
    parser.add_argument("--ts", default=DEFAULT_TS)
    args = parser.parse_args()

    program = os.path.join(HERE, args.program)
    cmd = [sys.executable, "-m", "pybricksdev", "run", "ble", program,
           "--name", args.name]
    print("実行中（終わると結果が出ます）:", args.program)
    proc = subprocess.run(cmd, capture_output=True)
    out = proc.stdout.decode("utf-8", errors="replace")
    err = proc.stderr.decode("utf-8", errors="replace")

    summary = extract_row(out)
    ts_rows = extract_ts_rows(out)

    for line in out.splitlines():
        if line.startswith(TS_PREFIX):
            continue
        if summary is not None and line.strip() == summary:
            continue
        print(line)

    if summary is None:
        print("！ 記録用CSV行が見つかりませんでした。ハブに接続できたか確認してください。")
        if err.strip():
            print("--- pybricksdev メッセージ（末尾）---")
            print(err.strip()[-500:])
        sys.exit(1)

    ensure_header(args.csv, CSV_HEADER)

    date_str = date.today().isoformat()
    cells = summary.split(",")
    cond_id = cells[COND_ID_COL] if len(cells) > COND_ID_COL else "?"
    trial = next_trial_number(args.csv, cond_id)

    with open(args.csv, "a", encoding="utf-8", newline="") as f:
        f.write(fill_row(summary, date_str, trial) + "\n")

    if ts_rows:
        ensure_header(args.ts, TS_HEADER)
        with open(args.ts, "a", encoding="utf-8", newline="") as f:
            for r in ts_rows:
                f.write("{},{},{},{}\n".format(date_str, cond_id, trial, r))
        print("→ data/timeseries.csv に時系列 {} 行を保存".format(len(ts_rows)))

    print("→ data/trials.csv に保存しました（条件ID={}, 試行={}）".format(cond_id, trial))


if __name__ == "__main__":
    main()
