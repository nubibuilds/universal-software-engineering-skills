#!/usr/bin/env python3
"""WCAG 2.x contrast ratio between two opaque sRGB colours.

Usage:
    python3 contrast.py FOREGROUND BACKGROUND      e.g. contrast.py '#767676' '#ffffff'

Colours: #rgb, #rrggbb, or rgb(r, g, b). Alpha is rejected because the result depends
on what lies underneath; composite the colour first.
Formula: relative luminance and contrast ratio as defined in WCAG 2.2 (threshold 0.04045;
WCAG 2.0/2.1 used 0.03928, which gives identical results for 8-bit channel values)
(https://www.w3.org/TR/WCAG22/#dfn-relative-luminance, #dfn-contrast-ratio).
Exit status: 0 on success, 2 on invalid input.
"""
from __future__ import annotations

import re
import sys


def parse(value: str) -> tuple[int, int, int]:
    v = value.strip().lower()
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    m = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", v)
    if m:
        rgb = tuple(int(x) for x in m.groups())
        if all(0 <= c <= 255 for c in rgb):
            return rgb  # type: ignore[return-value]
    raise ValueError(f"unsupported or invalid colour '{value}' (use #rgb, #rrggbb or rgb(r, g, b); no alpha)")


def luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg: str, bg: str) -> float:
    l1, l2 = sorted((luminance(parse(fg)), luminance(parse(bg))), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        r = ratio(args[0], args[1])
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    def verdict(threshold: float) -> str:
        return "pass" if r >= threshold else "FAIL"
    print(f"contrast {r:.2f}:1  ({args[0]} on {args[1]})")
    print(f"  AA normal text (4.5:1):          {verdict(4.5)}")
    print(f"  AA large text / UI parts (3:1):  {verdict(3.0)}")
    print(f"  AAA normal text (7:1):           {verdict(7.0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
