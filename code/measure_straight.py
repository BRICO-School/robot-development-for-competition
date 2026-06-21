# measure_straight.py — 直進を1回計測して記録用CSVを1行出すサンプル（ひな形）
#
# これは「サンプル（ひな形）」。下の【条件パラメータ】を書き換えて1つの条件を作り、
# record.py 経由で n 回まわす（基準キー作りは n=10、ズームは n=5、スカウトは n=1）。
#
# 第2回の基準機ノイズ測定でも、第7回の速度比較でも、これ1つで足りる
# （V2 のように 03_drive_250 / 300 / 350 …とファイルを量産しない）。
#
# 機体の値（ポート/径/トレッド）は config.py を見る。
# 変えるのは下の【条件パラメータ】と config.py の★だけ。

from pybricks.tools import StopWatch, wait
from setup import build_robot, make_row
import config

# ===== 【条件パラメータ】ここを書き換えて条件を作る =====
COND_ID = "BASELINE"   # 条件の名前（記録のキー）。基準機は "BASELINE"
KAI     = "2"          # 第何回か
N       = "10"         # この条件で走らせる予定の回数（記録メモ用）
SPEED   = config.DEFAULT_STRAIGHT_SPEED   # mm/s ← 速度を比べるならここを変える
DIST    = config.COURSE_DISTANCE          # mm   コース長（基準と同じに保つ）

# 記録メタデータ（凍結している設計変数。フリーズシートと合わせる）
MASS  = "398"      # 重さ(g)
DRIVE = "後"       # 駆動輪（前/後）
CG    = "中央"     # 重心
ATT   = "なし"     # アタッチメント
MEMO  = "基準機ノイズ測定"
# =======================================================

hub, robot, left_motor, right_motor = build_robot()
robot.settings(straight_speed=SPEED)
watch = StopWatch()

wait(2000)               # IMU 安定待ち
hub.imu.reset_heading(0)

watch.reset()
robot.straight(DIST)
elapsed = watch.time()

t    = round(elapsed / 1000, 3)      # 走行時間(秒)
dist = robot.distance()              # 走行距離(mm)
ang  = round(hub.imu.heading(), 2)   # 角度ズレ(度)

# ① 文脈に必要な値だけ表示
print("--- 直進計測:", COND_ID, "(速度", SPEED, "mm/s) ---")
print("走行時間:", t, "秒")
print("走行距離:", dist, "mm")
print("角度ズレ:", ang, "度")
print("（停止ズレは ものさしで測って記録シートに書く）")
print()

# ② 記録用CSV（record.py が data/trials.csv に保存する）
row = make_row(KAI, COND_ID, N, SPEED, t, dist, ang,
               mass=MASS, drive=DRIVE, cg=CG, att=ATT, memo=MEMO)
print("記録用CSV")
print(row)
