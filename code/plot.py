# plot.py — 第5回: データを見える化する（基準SDバンドつきグラフ）（PC側で実行）
#
# trials.csv の条件ごとに、ある指標の平均±SD を点で描き、背景に基準キーの
# 「有意差バンド（基準平均 ± 2×SD）」を薄く敷く。バンドからはみ出した点だけが
# 「本物の差（有意差あり）」。中に収まる差は「ノイズ範囲内」。
#
# 使い方（code/ フォルダで venv の python で）:
#   python plot.py --x 速度 --y 角度ズレ
#   python plot.py --x 速度 --y 角度ズレ --conds C01,C02,C03 --baseline-metric 角度ズレ_度
#
# 直進は SD で、回転は平均で判断する（--y を使い分ける）。

import os
import csv
import json
import argparse
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager


def _use_japanese_font():
    """日本語が出る（文字化け＝豆腐にならない）フォントを探して設定する。
    Windows/macOS によくあるフォントを順に試し、無ければ既定のまま。
    """
    candidates = ["Yu Gothic", "Meiryo", "MS Gothic", "Hiragino Sans",
                  "Hiragino Kaku Gothic Pro", "Noto Sans CJK JP",
                  "Noto Sans JP", "IPAexGothic", "TakaoGothic"]
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in available:
            plt.rcParams["font.family"] = name
            plt.rcParams["axes.unicode_minus"] = False
            return name
    return None


_use_japanese_font()

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(HERE, "data", "trials.csv")
BASELINE_JSON = os.path.join(HERE, "data", "baseline.json")

# CSV列名 → 列インデックス（付録の20列定義）
COL = {
    "条件ID": 2, "速度": 8, "Pゲイン": 9, "重さ": 6,
    "走行時間": 14, "走行距離": 15, "角度ズレ": 16, "停止ズレ": 17,
}


def load_rows(csv_path):
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        return [r for r in reader if len(r) >= 20]


def fnum(r, col):
    try:
        return float(r[col])
    except (ValueError, IndexError):
        return None


def main():
    parser = argparse.ArgumentParser(description="基準SDバンドつきグラフを描く")
    parser.add_argument("--x", default="速度", help="横軸にする列名（速度/Pゲイン/重さ など）")
    parser.add_argument("--y", default="角度ズレ", help="縦軸にする指標（角度ズレ/走行時間 など）")
    parser.add_argument("--conds", default="", help="対象の条件ID（カンマ区切り）。空なら全部")
    parser.add_argument("--baseline-metric", default="", help="バンドに使う baseline.json の指標キー（例: 角度ズレ_度）")
    parser.add_argument("--csv", default=DEFAULT_CSV)
    parser.add_argument("--out", default=os.path.join(HERE, "data", "plot.png"))
    args = parser.parse_args()

    if args.x not in COL or args.y not in COL:
        raise SystemExit("！ --x / --y は {} のどれかにしてください。".format(list(COL)))

    rows = load_rows(args.csv)
    if args.conds:
        wanted = set(args.conds.split(","))
        rows = [r for r in rows if r[COL["条件ID"]] in wanted]
    if not rows:
        raise SystemExit("！ 対象データがありません。")

    # 条件IDごとに (x, yの平均, yのSD) を作る
    groups = {}
    for r in rows:
        cid = r[COL["条件ID"]]
        groups.setdefault(cid, []).append(r)

    xs, ys, es, labels = [], [], [], []
    for cid, grp in groups.items():
        xv = fnum(grp[0], COL[args.x])
        yvals = [fnum(r, COL[args.y]) for r in grp]
        yvals = [v for v in yvals if v is not None]
        if xv is None or not yvals:
            continue
        xs.append(xv)
        ys.append(statistics.mean(yvals))
        es.append(statistics.stdev(yvals) if len(yvals) >= 2 else 0.0)
        labels.append("{} (n={})".format(cid, len(yvals)))

    order = sorted(range(len(xs)), key=lambda i: xs[i])
    xs = [xs[i] for i in order]
    ys = [ys[i] for i in order]
    es = [es[i] for i in order]

    fig, ax = plt.subplots(figsize=(8, 5))

    # 基準SDバンド（基準平均 ± 2SD）を背景に敷く
    if os.path.exists(BASELINE_JSON):
        with open(BASELINE_JSON, encoding="utf-8") as f:
            bl = json.load(f)
        key = args.baseline_metric
        if not key:  # --y からそれっぽいキーを推定
            for k in bl.get("noise", {}):
                if isinstance(bl["noise"][k], dict) and args.y in k:
                    key = k
                    break
        node = bl.get("noise", {}).get(key) if key else None
        if isinstance(node, dict):
            m, line = node["平均"], node["有意差ライン_2SD"]
            ax.axhspan(m - line, m + line, alpha=0.15, color="gray",
                       label="基準 ±2SD（この中はノイズ範囲内）")
            ax.axhline(m, color="gray", linestyle="--", linewidth=1, label="基準の平均")

    ax.errorbar(xs, ys, yerr=es, fmt="o-", capsize=5, label="各条件 平均±SD")
    ax.set_xlabel(args.x)
    ax.set_ylabel(args.y)
    ax.set_title("{} と {} の関係".format(args.x, args.y))
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(args.out, dpi=120)
    print("→ グラフを保存しました:", args.out)
    print("  バンドの外に出た点 = 有意差あり（本物の差） / 中の点 = ノイズ範囲内")


if __name__ == "__main__":
    main()
