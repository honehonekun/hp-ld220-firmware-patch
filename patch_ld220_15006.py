#!/usr/bin/env python3
"""Rebuild the tested HP LD220-HP 15.00.6 display firmware from SoftPaq SP74211."""

import argparse
from contextlib import suppress
from hashlib import sha256
from pathlib import Path


IMAGE_SIZE = 0x10000
ORIGINAL_SHA256 = "5693cffd42fda0fea247554767d34121b417c82874324a7873fd1380a3f59b6e"
PATCHED_SHA256 = "15e7e2c30dead90360a521a2c95592c659e4014def3e48c1df0498ce6d9a91de"
DEFAULT_OUTPUT = "HP_LD220_15.00.6-user-glyphs-tagged-only.bin"
CHANGED_BYTES = 322

# File offset, expected original hex (None for zero fill), replacement hex.
# Offsets are also CODE addresses in the flat 8051 firmware image.
PATCHES = (
    # Validate the character arguments for decimal, comma and semicolon.
    (0x2FD7, "F5 09 E5 2C", "02 95 10 00"),
    (0x30A6, "F5 09 E5 2C", "02 95 20 00"),
    (0x3175, "F5 09 E5 2C", "02 95 30 00"),
    # Keep all seven character rows and drive the separate electrodes.
    (0x3771, "30 1A 2F", "02 37 A3"),
    (0x37EE, "C2 91 C2 90", "02 94 80 00"),
    (0x3A54, "C2 91 C2 90", "02 95 40 00"),
    # Look up a registered glyph when drawing and mark records when storing.
    (0x4412, "90 77 B0", "02 98 00"),
    (0x6E9E, "FF 90 77 85", "02 9A 00 00"),
    # Upper decimal, comma and underline.
    (0x9480, None,
     "C2 91 74 18 C3 95 27 F5 82 75 83 74 E0 "
     "A2 E0 82 10 92 90 D2 91 "
     "C2 91 A2 E1 82 10 92 90 D2 91 "
     "C2 91 C3 E5 2F 95 27 65 25 24 FF B3 E5 26 64 01 60 01 C3 "
     "82 1A 82 10 92 90 D2 91 02 38 00"),
    (0x9510, None, "F5 09 C3 94 20 50 03 D2 18 22 E5 2C 02 2F DB"),
    (0x9520, None, "F5 09 C3 94 20 50 03 D2 18 22 E5 2C 02 30 AA"),
    (0x9530, None, "F5 09 C3 94 20 50 03 D2 18 22 E5 2C 02 31 79"),
    # Lower decimal, comma and triangle.
    (0x9540, None,
     "C2 91 74 2C C3 95 27 F5 82 75 83 74 E0 "
     "A2 E0 82 0F 92 90 D2 91 "
     "C2 91 A2 E1 82 0F 92 90 D2 91 "
     "C2 91 A2 E2 82 0F 92 90 D2 91 D2 92 C2 92 C2 93 C2 90 22"),
    # Require the tag in all nine slots. 80 2F skips an untagged record.
    (0x9800, None,
     "30 19 48 EB C3 94 7F 50 42 90 77 27 7E 09 "
     "E0 20 E7 0B 80 2F 00 00 00 00 00 00 00 00 00 "
     "54 7F 6B 70 21 A8 82 A3 E0 30 E7 18 A3 E0 20 E7 13 "
     "A3 E0 30 E7 0E A3 E0 20 E7 09 A3 E0 30 E7 04 88 82 80 10 "
     "88 82 E5 82 24 06 F5 82 DE C3 90 77 B0 02 44 15 "
     "A8 82 7F B3 7E 05 08 88 82 E0 54 7F 8F 82 F0 0F DE F4 02 47 6E"),
    # Store the tag in bits outside the 5 x 7 visible pattern.
    (0x9A00, None,
     "FF 90 77 80 E0 C3 94 20 40 18 94 5F 50 14 90 77 83 E0 70 05 "
     "EE 44 80 80 03 EE 54 7F FE EF 44 80 80 03 EF 54 7F FF 90 77 85 02 6E A2"),
)


def make_patched_image(original: bytes) -> bytes:
    if len(original) != IMAGE_SIZE:
        raise ValueError("Expected a 65,536-byte official BIN from HP SoftPaq SP74211.")

    actual_hash = sha256(original).hexdigest()
    if actual_hash != ORIGINAL_SHA256:
        raise ValueError(
            "Input SHA-256 does not match the official LD220-HP 15.00.6 BIN.\n"
            f"  Actual:   {actual_hash}\n"
            f"  Expected: {ORIGINAL_SHA256}"
        )

    image = bytearray(original)
    for offset, before, after in PATCHES:
        replacement = bytes.fromhex(after)
        end = offset + len(replacement)
        expected = bytes(len(replacement)) if before is None else bytes.fromhex(before)
        if image[offset:end] != expected:
            raise ValueError(f"Unexpected original bytes at 0x{offset:04X}.")
        image[offset:end] = replacement

    changed = sum(old != new for old, new in zip(original, image))
    if changed != CHANGED_BYTES or sha256(image).hexdigest() != PATCHED_SHA256:
        raise ValueError("Output does not match the tested firmware image.")
    return bytes(image)


def write_new_file(path: Path, data: bytes) -> None:
    target = path.open("xb")
    try:
        with target:
            if target.write(data) != len(data):
                raise OSError("Incomplete output write.")
    except OSError:
        with suppress(OSError):
            path.unlink()
        raise


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rebuild the tested HP LD220-HP 15.00.6 display firmware."
    )
    parser.add_argument("original", type=Path, help="Official 15.00.6 BIN from SP74211")
    parser.add_argument(
        "-o", "--output", type=Path, default=Path(DEFAULT_OUTPUT),
        help=f"New output file (default: {DEFAULT_OUTPUT} in the current directory)",
    )
    args = parser.parse_args()

    try:
        with args.original.open("rb") as source:
            original = source.read(IMAGE_SIZE + 1)
        patched = make_patched_image(original)
        write_new_file(args.output, patched)
    except FileExistsError:
        parser.exit(1, f"Error: output already exists. Choose a new path.\n{args.output}\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")

    print(f"Created: {args.output.resolve()}")
    print(f"Size: {len(patched):,} bytes")
    print(f"Changed bytes: {CHANGED_BYTES}")
    print(f"Input SHA-256:  {ORIGINAL_SHA256}")
    print(f"Output SHA-256: {PATCHED_SHA256}")


if __name__ == "__main__":
    main()
