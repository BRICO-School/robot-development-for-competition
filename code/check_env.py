# check_env.py — 第1回: 環境を合わせて検算する（前進・回転・距離の確認）
#
# config.py を自分の実機に合わせて直したら、これを動かして確かめる。
# 下の MODE を書き換えて、1回に1つずつ確認する。
#   MODE = "forward"   … 前に進むか（後ろなら config の LEFT/RIGHT_REVERSED を両方反転）
#   MODE = "turn"      … 命令どおり回るか（逆なら REVERSED を片方だけ反転）
#   MODE = "distance"  … 1000mm 命令して、ものさしの実測と突き合わせる（径の検算）
#
# ※IMU(ジャイロ)は起動直後に数秒じっと静止させる。各計測の最初に、記録しない
#   「捨て試行(ウォームアップ)」を1回やってから本番にすること。

from pybricks.tools import StopWatch, wait
from setup import build_robot
import config

# ===== ★ここを書き換えて、1つずつ確認する =====
MODE = "forward"     # "forward" / "turn" / "distance"
# ===============================================

hub, robot, left_motor, right_motor = build_robot()
robot.settings(straight_speed=config.DEFAULT_STRAIGHT_SPEED,
               turn_rate=config.DEFAULT_TURN_RATE)
watch = StopWatch()

# IMU を 0 にする前に少し静止
wait(2000)
hub.imu.reset_heading(0)

if MODE == "forward":
    print("--- 前進チェック: 200mm 進みます ---")
    robot.straight(200)
    print("前に進んだ？")
    print("  前に進んだ      → OK。次は MODE='turn' を試す")
    print("  後ろに進んだ    → config.py の LEFT_REVERSED と RIGHT_REVERSED を“両方”反転")

elif MODE == "turn":
    print("--- 回転チェック: その場で 90 度回ります ---")
    robot.turn(90)
    print("命令どおりの向きに回った？")
    print("  正しい向き  → OK。次は MODE='distance' を試す")
    print("  逆向き      → config.py の REVERSED を“片方だけ”反転")

elif MODE == "distance":
    print("--- 距離の検算: 1000mm 進みます ---")
    print("スタート位置に印（テープ）をつけてから実行すること。")
    watch.reset()
    robot.straight(1000)
    elapsed = watch.time()
    print("ロボットが進んだと思っている距離:", robot.distance(), "mm")
    print("走行時間:", elapsed / 1000, "秒")
    print()
    print("→ 止まった位置までを“ものさし”で実測し、1000mm と比べる:")
    print("   だいたい1000mm(±10mm)  → 径は合っている。完成！")
    print("   明らかに長い/短い        → config.py の WHEEL_DIAMETER を直す")
    print("   直し方: 新しい径 = 今の径 × (1000 ÷ ものさし実測) → 直したら再検算")

else:
    print("MODE は 'forward' / 'turn' / 'distance' のどれかにしてください。")
