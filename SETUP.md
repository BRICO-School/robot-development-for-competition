# 環境構築ガイド（最初に1回だけ）

このページは、教材を始める前に **1回だけ** やる準備です。第1回（`01-環境を合わせて検算する.md`）は「ソフトが入っている」前提で始まります。その「入れる」部分がここです。

> 大人（コーチ・保護者）が一緒にやると安心です。とくにステップ1（ファームウェア書き込み）は最初の山場です。

## やることの全体像（5ステップ）

1. **ブラウザを確認**（Chrome か Edge）
2. **ハブに Pybricks ファームウェアを書き込む**（← これが一番大事。やらないと一切動かない）
3. **PC に Python を入れる**
4. **VSCode / Cursor を入れる**（任意だが推奨）
5. **プロジェクトを準備して疎通確認**（`check_env.py` が動けば完成）

---

## 必要なもの

| 種類 | もの |
|---|---|
| ハードウェア | LEGO® SPIKE™ Prime ハブ＋組み立てたロボット、USBケーブル、Bluetooth 内蔵（または USBドングル）のノートPC |
| ソフトウェア | Chrome または Edge、Python 3.10 以上、VSCode または Cursor（任意） |

> SPIKE™ Prime と Pybricks の関係: ハブは買ったままだと LEGO 公式ソフトで動きます。Pybricks（Pythonで動かす無料ソフト）を使うには、ハブの中身（ファームウェア）を**一度だけ入れ替え**ます。**元に戻すこともできます**（このページの最後を参照）。

---

## ステップ0: ブラウザを確認する

ファームウェアの書き込みは **ブラウザの Web Bluetooth 機能**を使います。対応ブラウザでないとボタンが出ません。

- ✅ 使える: **Google Chrome / Microsoft Edge**（PC版）
- ❌ 使えない: **Firefox / Safari / Opera / Brave / Vivaldi**、**iPad・iPhone（すべて不可）**

> Linux の場合のみ、Chrome のアドレスバーに `chrome://flags/#enable-experimental-web-platform-features` を入れて Enabled にし、再起動が必要です。

---

## ステップ1: Pybricks ファームウェアをハブに書き込む（山場）

1. Chrome / Edge で **https://code.pybricks.com** を開く。
2. 右上の歯車（ツール）メニュー →「**Install Pybricks firmware**」を選ぶ。
3. ハブの種類で「**SPIKE Prime**」を選んで次へ。
4. ライセンスに同意して次へ。
5. **ハブの名前を決める**（例: `my-rover-01`）。
   - ★この名前は後で何度も使う（`--name` に入れる）。**紙にメモしておく**。
6. ハブを「アップデートモード」に入れる:
   - **Bluetooth ボタンを押したまま、USB ケーブルを PC につなぐ**。
   - ハブのランプが **赤 → 緑 → 青（点滅）** に変わるまで、ボタンを押し続ける。
   - 点滅が始まったらボタンを離してよい。
7. 画面のポップアップで自分のハブを選んで接続。
8. プログレスバーが最後まで進んだら完成。

> ⚠️ うまくいかないとき
> - ボタンを押すタイミングが早い/遅い。USB を抜いて、もう一度「押しながら挿す」をやり直す。
> - ドライバが必要な場合は画面の案内に従う。詳しくは公式の DFU 案内 https://dfu.pybricks.com/ 。

#### チェック
- [ ] ファームウェア書き込みが「完了」した
- [ ] ハブの名前を決めてメモした（`__________`）

---

## ステップ2: PC に Python を入れる（3.10 以上）

教材は PC 側のツール **pybricksdev** でプログラムを実機に送ります。これに **Python 3.10 以上**が必要です。

### Windows

1. https://www.python.org/downloads/ から最新の Python をダウンロード。
2. インストーラ最初の画面で **「Add python.exe to PATH」にチェック**。
3. 「Customize / オプション」で **「py launcher」も有効**にしておく。
4. インストール後、PowerShell を開いて確認:
   ```powershell
   py -3 --version
   ```
   `Python 3.10`（以上）と出れば OK。

### macOS

1. https://www.python.org/downloads/ の公式インストーラ、または Homebrew:
   ```bash
   brew install python
   ```
2. 確認:
   ```bash
   python3 --version
   ```
   `Python 3.10`（以上）と出れば OK。

#### チェック
- [ ] `Python 3.10` 以上が表示された

---

## ステップ3: VSCode / Cursor を入れる（任意・推奨）

ファームの導入と簡単な実行だけなら **code.pybricks.com だけ**でも完結します。
ただし本教材は「自分のエディタ＋ pybricksdev」で進めるので、**VSCode** か **Cursor** があると便利です。

1. VSCode: https://code.visualstudio.com/ / Cursor: https://cursor.com/ からインストール。
2. 拡張機能 **「Python」（ms-python.python）** を入れる（コード補完が効く）。

> Pybricks 専用の拡張は不要です。実機への転送は `pybricksdev`（次のステップ）が担当します。

---

## ステップ4: プロジェクトを準備する

1. この教材一式を PC に置く（GitHub から取得した場合は clone したフォルダ、配布物ならそのフォルダ）。
2. `code/` フォルダをターミナルで開く。
3. 仮想環境（venv）を作って有効化する。

### Windows（PowerShell）

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> ⚠️ `Activate.ps1` が「スクリプトの実行が無効」で止まるとき
> 次を **1回だけ**実行する（ユーザー単位だけに効く安全な設定）:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```
> そのあともう一度 `.\.venv\Scripts\Activate.ps1`。

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

4. 必要なパッケージを入れる（プロンプトの先頭に `(.venv)` が出ている状態で）:

```bash
pip install -r requirements.txt
```

> ⚠️ `pybricksdev` がうまく入らないときは、先に最新版を入れる:
> ```bash
> pip install pybricksdev --pre
> ```

#### チェック
- [ ] プロンプトの先頭に `(.venv)` が出ている
- [ ] `pip install` がエラーなく終わった

---

## ステップ5: 疎通確認（ここまで来たら最後の確認）

ハブの電源を入れ、**起動直後は数秒じっと静止**させてから（IMU の都合）、ステップ1で決めたハブ名を使って実行する:

```bash
python record.py check_env.py --name 'あなたのハブ名'
```

- `check_env.py` が動いてロボットが少し前進すれば、環境構築は完成です。
- うまく動いたら、**第1回（`01-環境を合わせて検算する.md`）**へ進みましょう。

> ❗ 動かないときの最初の確認: 「ステップ1のファームウェア書き込みは完了している？」
> 買ったままの LEGO 公式ファームのままだと pybricksdev では動きません。

---

## 元の LEGO 公式ファームウェアに戻すには

Pybricks をやめたくなったら、いつでも純正に戻せます。

1. https://code.pybricks.com → 歯車メニュー →「**Restore official LEGO firmware**」。
2. ハブを選んで画面の指示に従う。

> 仕組みは通常の LEGO ファーム更新と同じです（可逆）。

---

## トラブルシューティング

| 症状 | 対策 |
|---|---|
| code.pybricks.com に「Install firmware」が出ない | ブラウザを **Chrome / Edge** にする（Firefox/Safari は不可） |
| ファームのアップデートモードに入らない | **Bluetooth ボタンを押しながら** USB を挿し、ランプが赤→緑→青に点滅するまで保持 |
| `py -3` / `python3` が「見つからない」 | Python 再インストール時に **PATH 追加**を忘れている。入れ直す |
| `Activate.ps1` が実行できない（Windows） | `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` を1回実行 |
| `pybricksdev` が入らない | `pip install pybricksdev --pre` を試す |
| ハブにつながらない（Mac） | Mac では**アドレス指定は使えない**。必ず `--name 'ハブ名'` で接続 |
| ハブにつながらない（Win） | Bluetooth を一度オフ→オン。ハブの名前が `--name` と一致しているか確認 |
| `check_env.py` が動かない | ファーム書き込み（ステップ1）が完了しているか最優先で確認 |
| 1走行目だけ挙動が変 | 起動直後に数秒静止 → 記録しない「ウォームアップ走行」を1回入れる |

---

## 参考リンク（公式）

- Pybricks インストール案内: https://pybricks.com/learn/getting-started/install-pybricks/
- 必要な環境・対応ブラウザ: https://pybricks.com/learn/getting-started/what-do-you-need/
- pybricksdev（PC側ツール）: https://github.com/pybricks/pybricksdev
- ファーム書き込みのトラブル（DFU）: https://dfu.pybricks.com/

> LEGO® および SPIKE™ は LEGO Group の商標です。本教材は LEGO Group の後援・承認を受けたものではありません。Pybricks は MIT ライセンスのオープンソースです。
</content>
