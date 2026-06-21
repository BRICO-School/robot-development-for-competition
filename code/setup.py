# setup.py — config.py を読んでロボットを組み立てる共有モジュール
#
# 使い方（ハブ側スクリプトの中で）:
#   from setup import build_robot, make_row
#   hub, robot, left_motor, right_motor = build_robot()
#
# ★実機での注意（import が通らない場合）:
#   pybricksdev でハブに送るとき、import するファイル（config.py / setup.py）も
#   一緒にハブへ届く必要がある。もし「config が見つからない」等で動かないときは、
#   この build_robot() の中身と config の値を、各 measure_*.py の先頭に直接コピーした
#   「自己完結版」に切り替える（手順は code/README.md「実機で import が通らないとき」）。
#   まず1回 check_env.py が動くかで import の可否を確かめること。

from pybricks.hubs import PrimeHub
from pybricks.pupdevices import Motor
from pybricks.parameters import Port, Direction
from pybricks.robotics import DriveBase

import config

_PORT = {"A": Port.A, "B": Port.B, "C": Port.C,
         "D": Port.D, "E": Port.E, "F": Port.F}


def _resolve_direction(reversed_flag):
    # reversed=False を時計回り(正)の基準にする。前進が逆なら反転させる。
    return Direction.COUNTERCLOCKWISE if reversed_flag else Direction.CLOCKWISE


def build_robot():
    """config.py の設定で hub と DriveBase を組み立てて返す。
    返り値: (hub, robot, left_motor, right_motor)
    """
    hub = PrimeHub()
    left_motor = Motor(_PORT[config.LEFT_MOTOR_PORT],
                       _resolve_direction(config.LEFT_REVERSED))
    right_motor = Motor(_PORT[config.RIGHT_MOTOR_PORT],
                        _resolve_direction(config.RIGHT_REVERSED))
    robot = DriveBase(left_motor, right_motor,
                      config.WHEEL_DIAMETER, config.AXLE_TRACK)
    return hub, robot, left_motor, right_motor


def make_row(kai, cond_id, n, speed, time_s, dist, angle,
             mass="-", drive="-", pgain="-", drift="-",
             cg="-", att="-", stop="", lr="", memo="",
             baseline_id=None):
    """付録の trials.csv（20列）の1行を作る。日付・試行番号は空欄（record.py が埋める）。

    列順: 日付,回,条件ID,baseline_id,n,トレッド,重さ,駆動輪,速度,Pゲイン,
          DRIFT_BIAS,重心,アタッチメント,試行番号,走行時間,走行距離,角度ズレ,
          停止ズレ,左右速度差,メモ
    """
    if baseline_id is None:
        baseline_id = config.BASELINE_ID
    return ",".join([
        "",                       # 日付（record.py が埋める）
        str(kai),                 # 回
        cond_id,                  # 条件ID
        baseline_id,              # baseline_id
        str(n),                   # n
        str(config.AXLE_TRACK),   # トレッド
        str(mass),                # 重さ
        drive,                    # 駆動輪
        str(speed),               # 速度（回転テストでは turn_rate を入れる）
        str(pgain),               # Pゲイン
        str(drift),               # DRIFT_BIAS
        cg,                       # 重心
        att,                      # アタッチメント
        "",                       # 試行番号（record.py が埋める）
        str(time_s),              # 走行時間
        str(dist),                # 走行距離（回転テストでは実際の回転角）
        str(angle),               # 角度ズレ（回転テストでは回転誤差）
        str(stop),                # 停止ズレ
        str(lr),                  # 左右速度差
        memo,                     # メモ
    ])
