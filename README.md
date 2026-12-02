
# HP LD220-HP Firmware Patch Script
<img src="test.jpg" alt="image" width="300">

[Japanese](https://github.com/honehonekun/hp-ld220-firmware-patch/blob/main/README_ja.md)


The HP LD220-HP is a 20-character × 2-line VFD (Vacuum Fluorescent Display). This script patches the official firmware version 15.00.6 to unlock certain display features.

**Warning**

This script is only compatible with the HP version of the LD220.
Although it has been tested, use it at your own risk.

## Display Features Enabled by the Patched Firmware

| Feature | Display Location |
| --- | --- |
| Underline cursor | Horizontal bar directly below each character on the upper row |
| Decimal point and comma | Lower-right corner of each character on both rows. Both can be illuminated simultaneously |
| Triangle indicators | Each column of the lower row |
| User-defined characters | Both rows. Custom 5×7 dot matrix glyphs can be displayed using their assigned character codes |

## Why Some Symbols Could Not Be Illuminated with the Official Firmware

The LD220 receives commands via serial communication and controls the display accordingly.

**Underline Cursor, Decimal Points, Commas, and Triangle Indicators**

The official firmware already contains commands for controlling these symbols.
However, when sending display data, the firmware was programmed to always keep these symbols turned off. The patched firmware has been modified to output the state specified by the commands.

**User-Defined Characters**

The official firmware accepted custom character definitions and stored their glyphs in EEPROM. However, the character rendering routine did not check the registered glyphs and instead used the built-in font.

With the patched firmware, when user-defined characters are enabled and a corresponding character code is sent, the firmware retrieves the registered glyph.

## 1. Requirements

- A display labeled **LD220-HP** and a Windows PC with USB connectivity.
- Python 3
- [Firmware patch script](https://github.com/honehonekun/hp-ld220-firmware-patch/blob/main/patch_ld220_15006.py)
- **SP74211 (Firmware updater and official firmware)** [Download](https://ftp.hp.com/pub/softpaq/sp74001-74500/sp74211.exe)

Run SP74211 and locate the folder containing `HP_LD220_15.00.6.bin`, `HP Line Display Firmware Update.exe`, and `Firmware Update.pdf`.

Example: `C:\SWSetup\sp74211`

## 2. Patch the Official BIN File

Open PowerShell in the writable folder where the patch script is saved and run the following command:

```powershell
python .\patch_ld220_15006.py "C:\SWSetup\sp74211\HP_LD220_15.00.6.bin"
```

If successful, `HP_LD220_15.00.6-user-glyphs-tagged-only.bin` will be created in the folder.

To change the output destination, append `--output ".\LD220-patched.bin"` to the command. If a file with the same name already exists at the output destination, specify a different filename.

| File | SHA-256 |
| --- | --- |
| Official firmware 15.00.6 | `5693cffd42fda0fea247554767d34121b417c82874324a7873fd1380a3f59b6e` |
| Patched firmware | `15e7e2c30dead90360a521a2c95592c659e4014def3e48c1df0498ce6d9a91de` |

To verify the SHA-256 hash, run the following command in PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 .\HP_LD220_15.00.6-user-glyphs-tagged-only.bin
```

## 3. Apply the Patched Firmware Using the HP Update Tool

1. Connect the LD220 via USB. Open **Ports (COM & LPT)** in Windows Device Manager and verify that the display is recognized correctly. Note its COM port number. Close any serial communication software that is currently running.

2. Launch `HP Line Display Firmware Update.exe` and verify the automatically detected display and its COM port number.

3. Click **Open** and select the generated BIN file. The patched firmware will also be displayed as version **15.00.6**.

4. Click **Update VFD firmware** and keep the USB connection intact until the completion dialog appears.

5. Click **OK** in the completion dialog, then disconnect and reconnect the USB cable. Verify that the display returns to normal operation. The update procedure is also described in the included `Firmware Update.pdf`. [HP firmware distribution information](https://ftp.hp.com/pub/softpaq/sp74001-74500/sp74211.html)

The patched firmware has been tested on one LD220-HP unit. Recovery from a failed or interrupted firmware update has not been tested.

## 4. Display Tests

Before running the test script, check the serial port number and modify the script as necessary.

```pip install pyserial```
Connect the LD220, configure the correct serial port number, and run [vfdtest.py](https://github.com/honehonekun/hp-ld220-firmware-patch/blob/main/vfdtest.py).

The script allows you to perform various display tests.

There appears to be very little noticeable difference between the brightness levels.
