# HP LD220-HP ファームウェア修正スクリプト
<img src="test.jpg" alt="image" width="300">

[英語](https://github.com/honehonekun/hp-ld220-firmware-patch/blob/main/README.md)

HP LD220-HPは、20文字×2行のVFDディスプレイです。このスクリプトは、公式ファームウェア15.00.6にパッチを当て、一部表示機能を開放します。

**注意事項**
このスクリプトはHP製のLD220のみに対応しています。
動作確認は行っておりますが、自己責任で使用してください。


## 修正版でのみ点灯可能な記号

| 機能 | 表示する場所 |
| --- | --- |
| 下線カーソル | 上段の文字のすぐ下の横棒 |
| 小数点とコンマ | 上下段の各文字の右下。両方を同時に点灯させることも可能 |
| 三角形 | 下段の各列|
| ユーザー定義文字 | 上下段。5×7ドットの字形を指定した文字コードで表示 |


## 公式版で一部記号が点灯しなかった理由

LD220はシリアル通信で命令を受け取り、それに応じて点灯します

**下線・小数点・コンマ・三角形** 

公式ファームウェアにも各記号に対応する命令は存在しています。
しかし、点灯データを送る段階において、出力が常に「消灯」となるようにプログラムされていました。修正版では命令で指定した状態を出力するように変更されています。

**ユーザー定義文字** 

公式ファームウェアは登録を受け付け、EEPROMに字形を保存していました。ところが、文字を描く処理は登録済みの字形を調べず、内蔵フォントを使っていました。修正版ではユーザ定義文字を有効化した後にその文字コードを送ると、登録済みの字形を参照します。

## 1. 必要なもの

- 本体ラベルが **LD220-HP** の表示器と、USB接続できるWindows PC。
- Python 3
- [パッチ用スクリプト](https://github.com/honehonekun/hp-ld220-firmware-patch/blob/main/patch_ld220_15006.py)
- **SP74211(アップデータ＆公式ファームウェア)** [ダウンロード](https://ftp.hp.com/pub/softpaq/sp74001-74500/sp74211.exe)

SP74211を実行し、`HP_LD220_15.00.6.bin`、`HP Line Display Firmware Update.exe`、`Firmware Update.pdf` があるフォルダーを確認します。

例：`C:\SWSetup\sp74211`

## 2. 公式BINにパッチを当てる
スクリプトを保存した書き込み可能なフォルダーでPowerShellを開き、次を実行します。

```powershell
python .\patch_ld220_15006.py "C:\SWSetup\sp74211\HP_LD220_15.00.6.bin"
```

成功すると、フォルダーに `HP_LD220_15.00.6-user-glyphs-tagged-only.bin` が作成されます。出力先を変えるにはコマンド末尾に `--output ".\LD220-patched.bin"` を付けます。出力先に同名のファイルがある場合は別の名前を指定します.

| ファイル | SHA-256 |
| --- | --- |
| 公式15.00.6 | `5693cffd42fda0fea247554767d34121b417c82874324a7873fd1380a3f59b6e` |
| 修正版ファームウェア | `15e7e2c30dead90360a521a2c95592c659e4014def3e48c1df0498ce6d9a91de` |

SHA256を確認するには、PowerShellで次を実行します。

```powershell
Get-FileHash -Algorithm SHA256 .\HP_LD220_15.00.6-user-glyphs-tagged-only.bin
```

## 3. HPの更新ツールで適用する

1. USBでLD220を接続します。Windowsのデバイスマネージャーで「ポート（COMとLPT）」を開き、表示器が正常に認識されていることとCOM番号を確認します。シリアル通信ソフトが開いている場合は閉じます。
2. `HP Line Display Firmware Update.exe` を起動し、自動検出された表示器とCOM番号を確認します。
3. **Open** を押して生成したBINを選びます。修正版のバージョン表示も **15.00.6** です。
4. **Update VFD firmware** を押し、完了ダイアログが出るまでUSBを接続したまま待ちます。
5. 完了ダイアログで **OK** を押してからUSBを抜き差しし、通常表示に戻ることを確認します。更新の操作は同梱の `Firmware Update.pdf` でも確認できます。[HPの配布情報](https://ftp.hp.com/pub/softpaq/sp74001-74500/sp74211.html)

修正版はLD220-HP 1台で動作を確認しています。更新が途中で失敗した場合の復旧は未検証です。

## 4. 表示テスト

実行前にシリアルポートの番号を確認し、スクリプトを適宜変更してください。

```pip install pyserial```
LD220を接続し、適切なシリアルポート番号に変更した状態で、[vfdtest.py](https://github.com/honehonekun/hp-ld220-firmware-patch/blob/main/vfdtest.py)を実行してください。

各種テストが行えます。
明るさ調整はほとんど違いが無いと思います。



