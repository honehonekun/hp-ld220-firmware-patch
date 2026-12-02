
import serial
import time

PORT = "COM3"
BAUD = 9600
results = {}

with serial.Serial(
    PORT,
    BAUD,
    bytesize=serial.EIGHTBITS,
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    timeout=1,
    write_timeout=3
) as ser:

    def send(data, delay=0.08):
        if isinstance(data, str):
            data = bytes.fromhex(data)

        print("TX:", data.hex(" ").upper())
        ser.write(data)
        ser.flush()
        time.sleep(delay)

    def text(s, encoding="ascii"):
        send(s.encode(encoding))

    def cursor(x, y):
        assert 1 <= x <= 20
        assert 1 <= y <= 2
        send(bytes([0x1F, 0x24, x, y]))

    def line(y, s, encoding="ascii"):
        cursor(1, y)
        data = s.encode(encoding)
        assert len(data) <= 20
        send(data)

    def clear():
        send("0C")
        cursor(1, 1)

    def triangle(column, enabled=True):
        assert 0 <= column <= 20
        send(bytes([
            0x1F, 0x23,
            int(enabled), column
        ]))

    def reset():
        send("1B 40", 0.5)
        send("1F 01")       # Overwrite mode
        send("1F 43 00")    # Cursor off
        send("1F 45 00")    # Blink off
        send("1F 72 00")    # Reverse off
        send("1B 25 00")    # Custom characters off
        send("1B 74 00")    # CP437
        send("1F 58 04")    # Maximum brightness
        triangle(0, False)
        clear()

    def start(name, initialize=True):
        input(f"\nPress Enter to start: {name}")
        print("=" * 50)
        print(name)
        print("=" * 50)

        if initialize:
            reset()

    def check(name, expected):
        print(f"Expected behavior: {expected}")

        while True:
            answer = input(
                "[y] Pass / [n] Fail / [s] Unsure: "
            ).strip().lower()

            if answer in ("y", "n", "s"):
                break

        results[name] = {
            "y": "PASS",
            "n": "FAIL",
            "s": "UNKNOWN"
        }[answer]

    def define_char(code, pattern):
        assert 0x20 <= code <= 0x7E
        assert len(pattern) == 5

        send(bytes([
            0x1B, 0x26, 0x01,
            code, code, 0x05,
            *pattern
        ]), delay=1.0)

    try:
        # ==================================
        # TEST 01: ASCII
        # ==================================

        start("01 ASCII")

        line(1, "HELLO WORLD!")
        line(2, "LD220 MODIFIED FW")

        check(
            "01 ASCII",
            "Text is displayed correctly on both rows."
        )

        # ==================================
        # TEST 02: Cursor
        # ==================================

        start("02 CURSOR")

        cursor(1, 1)
        text("A")
        cursor(20, 1)
        text("B")
        cursor(1, 2)
        text("C")
        cursor(20, 2)
        text("D")

        check(
            "02 CURSOR",
            "A, B, C, and D appear in the four corners."
        )

        # ==================================
        # TEST 03: CP437
        # ==================================

        start("03 CP437")

        line(1, "CP437 BLOCKS")
        cursor(1, 2)

        send(bytes([
            0xB0, 0xB1, 0xB2, 0xDB,
            0xDC, 0xDF, 0xDD, 0xDE
        ]))

        check(
            "03 CP437",
            "Eight distinct block and shading characters are displayed."
        )

        # ==================================
        # TEST 04: Katakana
        # ==================================

        start("04 KATAKANA")

        line(1, "KATAKANA TEST")
        send("1B 74 01")
        line(2, "ｶﾀｶﾅﾃｽﾄ 123", "cp932")

        check(
            "04 KATAKANA",
            "Half-width Katakana characters are displayed correctly."
        )

        # ==================================
        # TEST 05: Special electrodes
        # ==================================

        start("05 SPECIAL ELECTRODES")

        for row in (1, 2):
            cursor(1, row)

            text("P:")
            send("1F 2E 31")  # 1 + period

            text(" C:")
            send("1F 2C 32")  # 2 + comma

            text(" S:")
            send("1F 3B 33")  # 3 + semicolon

            text(" END")

        check(
            "05 SPECIAL ELECTRODES",
            "The dedicated punctuation electrodes for 1., 2, and 3; "
            "light up on both rows."
        )

        # ==================================
        # TEST 06: All triangles
        # ==================================

        start("06 ALL TRIANGLES")

        line(1, "ALL TRIANGLES ON")
        line(2, "1234567890123456789")

        triangle(0, True)

        check(
            "06a ALL ON",
            "All 20 triangle indicators light up."
        )

        triangle(0, False)

        check(
            "06b ALL OFF",
            "All triangle indicators turn off."
        )

        # ==================================
        # TEST 07: Individual triangles
        # ==================================

        start("07 INDIVIDUAL TRIANGLES")

        line(1, "1 5 10 15 20")
        line(2, "12345678901234567890")

        for column in (1, 5, 10, 15, 20):
            triangle(column, True)

        check(
            "07a INDIVIDUAL ON",
            "Only the indicators at columns 1, 5, 10, 15, and 20 light up."
        )

        triangle(10, False)

        check(
            "07b INDIVIDUAL OFF",
            "Only the indicator at column 10 turns off."
        )

        # ==================================
        # TEST 08: Triangle animation
        # ==================================

        start("08 TRIANGLE ANIMATION")

        line(1, "TRIANGLE SWEEP")
        line(2, "12345678901234567890")

        for _ in range(2):
            for column in range(1, 21):
                triangle(0, False)
                triangle(column, True)
                time.sleep(0.12)

        triangle(0, False)

        check(
            "08 TRIANGLE ANIMATION",
            "The triangle indicator moves from left to right."
        )

        # ==================================
        # TEST 09: Reverse
        # ==================================

        start("09 REVERSE")

        reverse_text = "REVERSE TEXT"
        line(1, reverse_text)

        cursor(1, 2)
        send("1F 72 01")
        text(reverse_text)
        send("1F 72 00")

        check(
            "09 REVERSE",
            "Both rows display REVERSE TEXT, but only the characters "
            "on the second row are inverted."
        )

        # ==================================
        # TEST 10: Brightness
        # ==================================

        start("10 BRIGHTNESS")

        line(1, "BRIGHTNESS TEST")

        for level in range(1, 5):
            cursor(1, 2)
            text(f"LEVEL {level}")
            send(bytes([0x1F, 0x58, level]))
            input("Verify the brightness and press Enter: ")

        check(
            "10 BRIGHTNESS",
            "The display brightness changes across four distinct levels."
        )

        # ==================================
        # TEST 11: Blink
        # ==================================

        start("11 BLINK")

        line(1, "BLINK TEST")
        line(2, "0.5 SEC INTERVAL")

        send("1F 45 0A")

        check(
            "11a BLINK ON",
            "The entire display blinks."
        )

        send("1F 45 00")

        check(
            "11b BLINK OFF",
            "The display stops blinking."
        )

        # ==================================
        # TEST 12: Custom character
        # ==================================

        start("12 CUSTOM CHARACTER")

        print(
            "If a full-block glyph for 'A' has already been defined, "
            "select 's' to reuse the stored glyph."
        )
        print(
            "Selecting 'y' writes a full-block glyph for 'A' to EEPROM."
        )

        while True:
            answer = input(
                "[y] Define / [s] Use stored glyph / [Enter] Skip: "
            ).strip().lower()

            if answer in ("y", "s", "", "n"):
                break

        if answer in ("y", "s"):

            if answer == "y":
                # Redefine 'A' as a full-block character
                define_char(0x41, [0xFF] * 5)

            # Display standard characters on the first row
            send("1B 25 00")
            line(1, "NORMAL: AAAAA")

            # Display custom characters on the second row
            send("1B 25 01")
            line(2, "CUSTOM: AAAAA")

            check(
                "12a CUSTOM GLYPH",
                "The CUSTOM: label retains its standard appearance, "
                "while the five 'A' characters on the second row "
                "appear as full blocks."
            )

            # Verify that custom characters work on both rows
            clear()
            line(1, "AAAAA")
            line(2, "AAAAA")

            check(
                "12b CUSTOM BOTH ROWS",
                "All 'A' characters on both rows appear as full blocks."
            )

            # ==================================
            # TEST 13: Custom character off
            # ==================================

            start("13 CUSTOM OFF", initialize=False)

            send("1B 25 00")
            clear()

            line(1, "CUSTOM DISABLED")
            line(2, "ABCDE AAAAA")

            check(
                "13 CUSTOM OFF",
                "All characters in ABCDE AAAAA on the second row "
                "use their standard glyphs."
            )

            # ==================================
            # TEST 14: Custom character on again
            # ==================================

            start("14 CUSTOM ON AGAIN", initialize=False)

            clear()
            line(1, "ENABLED AGAIN")

            send("1B 25 01")
            line(2, "ABCDE AAAAA")

            check(
                "14 CUSTOM ON AGAIN",
                "Only the 'A' characters on the second row appear "
                "as full blocks, while B, C, D, and E retain "
                "their standard glyphs."
            )

        else:
            results["12-14 CUSTOM CHAR"] = "SKIPPED"

    except KeyboardInterrupt:
        print("\nTest interrupted by user.")

    finally:
        print("\n" + "=" * 50)
        print("TEST RESULTS")
        print("=" * 50)

        for name, result in results.items():
            print(f"{name:<28} {result}")

        passed = sum(v == "PASS" for v in results.values())
        failed = sum(v == "FAIL" for v in results.values())

        print("-" * 50)
        print(f"PASS: {passed}")
        print(f"FAIL: {failed}")

        reset()
        line(1, "TEST COMPLETE")
        line(2, f"PASS:{passed} FAIL:{failed}")
