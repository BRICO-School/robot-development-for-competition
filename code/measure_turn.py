# measure_turn.py — 回転を1回計測して記録用CSVを1行出すサンプル（ひな形）
#
# その場で目標角度まわして、ジャイロ(IMU)で「実際に何度回ったか」を測り、誤差を出す。
# 回転は「平均誤差(クセ)」で判定する（第8回）。回転の速さ(TURN_RATE)を変えて、
# 平均誤差がいちばん 0 に近くなる速さをさがす（系統誤差はソフトで消せる）。
#
# 記録は trials.csv の標準20列に流用する:
#   速度列      = 回転の速さ(deg/s)
#   走行距離列  = 実際に回った角度(度)
#   角度ズレ列  = 回転誤差(度)  ＋=回りすぎ / −=回り足りない

from pybricks.tools import StopWatch, wait
from setup import build_robot, make_row
import config

# ===== 【条件パラメータ】ここを書き換えて条件を作る =====
COND_ID      = "R200"     # 条件の名前（R=回転, 例: 回転速度200 → "R200"）
KAI          = "8"
N            = "10"
TURN_RATE    = config.DEFAULT_TURN_RATE   # deg/s ← ここを変えて条件を作る
TARGET_ANGLE = 360                        # 回す角度(度)

MASS, DRIVE, CG, ATT = "398", "後", "中央", "なし"
MEMO = "その場回転 目標360度"
# =======================================================

hub, robot, left_motor, right_motor = build_robot()
robot.settings(turn_rate=TURN_RATE)
watch = StopWatch()

wait(2000)
hub.imu.reset_heading(0)

watch.reset()
robot.turn(TARGET_ANGLE)
elapsed = watch.time()

actual = round(hub.imu.heading(), 2)        # 実際に向いた角度
error  = round(actual - TARGET_ANGLE, 2)    # 回転誤差
t      = round(elapsed / 1000, 3)

print("--- 回転計測:", COND_ID, "(回転速度", TURN_RATE, "deg/s) ---")
print("目標:", TARGET_ANGLE, "度  / 実際:", actual, "度")
print("回転誤差:", error, "度  (＋=回りすぎ / −=回り足りない)")
print("回転時間:", t, "秒")
print()

# 速度列=TURN_RATE, 走行距離列=actual, 角度ズレ列=error
row = make_row(KAI, COND_ID, N, TURN_RATE, t, actual, error,
               mass=MASS, drive=DRIVE, cg=CG, att=ATT, memo=MEMO)
print("記録用CSV")
print(row)
