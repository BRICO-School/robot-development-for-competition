# measure_straight_gyro.py — 第7回: ジャイロ補正つき直進（Pコントローラ）のサンプル
#
# まっすぐ走らせながら、ジャイロ(IMU)の角度ズレを見て、左右の速さを少しずつ直す。
#   補正 = 角度ズレ × P_GAIN + DRIFT_BIAS
# P_GAIN（補正の強さ）と DRIFT_BIAS（直進のクセ補正）は config.py で決める。
#
# 直進は「ばらつき(SD)」で判定する（第7回）。P_GAIN を変えて、角度ズレの SD が
# いちばん小さくなる値をさがす。下の【条件パラメータ】を書き換えて条件を作る。

from pybricks.tools import StopWatch, wait
from setup import build_robot, make_row
import config

# ===== 【条件パラメータ】ここを書き換えて条件を作る =====
COND_ID = "P20"        # 条件の名前（例: Pゲイン2.0 → "P20"）
KAI     = "7"
N       = "5"
SPEED   = config.DEFAULT_STRAIGHT_SPEED   # mm/s
DIST    = config.COURSE_DISTANCE          # mm
P_GAIN     = config.P_GAIN                # ← まっすぐ補正の強さ。ここを変えて比べる
DRIFT_BIAS = config.DRIFT_BIAS            # ← 直進のクセ補正（第8回で決めた値）

MASS, DRIVE, CG, ATT = "398", "後", "中央", "なし"
MEMO = "ジャイロ補正 直進"
# =======================================================

hub, robot, left_motor, right_motor = build_robot()
watch = StopWatch()

wait(2000)
hub.imu.reset_heading(0)

watch.reset()
robot.drive(SPEED, 0)                 # まっすぐ走り出す（非ブロッキング）
while robot.distance() < DIST:
    error = hub.imu.heading()         # 目標0度からのズレ
    turn_rate = error * P_GAIN + DRIFT_BIAS
    robot.drive(SPEED, -turn_rate)    # ズレを打ち消す向きに少し曲げる
    wait(10)
robot.stop()

elapsed = watch.time()
t    = round(elapsed / 1000, 3)
dist = robot.distance()
ang  = round(hub.imu.heading(), 2)

print("--- ジャイロ補正 直進:", COND_ID, "(速度", SPEED, "/ Pゲイン", P_GAIN, ") ---")
print("走行時間:", t, "秒")
print("走行距離:", dist, "mm")
print("角度ズレ:", ang, "度")
print()

row = make_row(KAI, COND_ID, N, SPEED, t, dist, ang,
               mass=MASS, drive=DRIVE, pgain=P_GAIN, drift=DRIFT_BIAS,
               cg=CG, att=ATT, memo=MEMO)
print("記録用CSV")
print(row)
