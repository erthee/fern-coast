#!/usr/bin/env python3
"""Verify Fern Coast's accessibility claims against the palette itself.

The scheme in scheme/fern-coast.yaml is the source of truth. This script
recomputes WCAG 2.1 contrast for every slot on every surface, then checks that
the numbers quoted in README.md and the colours hard-coded in index.html still
agree with it. Drift fails the build, so the README's best paragraph cannot rot.

Usage:  python3 scripts/check_contrast.py [--verbose]
Exit:   0 = all claims hold, 1 = drift or failure.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEME = ROOT / "scheme" / "fern-coast.yaml"
README = ROOT / "README.md"
SITE = ROOT / "index.html"

AA = 4.5          # WCAG 2.1 normal text
SURFACES = ("base00", "base01", "base02")
# base03 is the comment tone: deliberately below AA, but must stay readable.
BASE03_FLOOR = 2.5

HEX = re.compile(r"#?([0-9a-fA-F]{6})\b")


def load_palette(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    block = re.search(r"^palette:\s*$(.*?)(?=^\S|\Z)", text, re.S | re.M)
    if not block:
        raise SystemExit(f"{path}: no 'palette:' block found")
    pal = {
        k: v.lower()
        for k, v in re.findall(
            r'^\s+(base0[0-9A-F]):\s*"?([0-9a-fA-F]{6})"?\s*$', block.group(1), re.M
        )
    }
    if len(pal) != 16:
        missing = [f"base0{i:X}" for i in range(16) if f"base0{i:X}" not in pal]
        raise SystemExit(f"{path}: palette has {len(pal)}/16 slots; missing {missing}")
    return pal


# Text slots: base00–base02 are the surfaces themselves and base03 is handled
# separately, so only these are held to AA against each surface.
TEXT_SLOTS = ("base04", "base05", "base06", "base07",
              "base08", "base09", "base0A", "base0B",
              "base0C", "base0D", "base0E", "base0F")


def _channel(c: float) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex6: str) -> float:
    r, g, b = (int(hex6[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def check_ratios(pal: dict[str, str]) -> list[str]:
    """Every text slot must clear AA on all three surfaces."""
    failures = []
    for slot in TEXT_SLOTS:
        hexv = pal[slot]
        for surf in SURFACES:
            ratio = contrast(hexv, pal[surf])
            if ratio < AA:
                failures.append(
                    f"{slot} #{hexv} on {surf} #{pal[surf]}: {ratio:.2f} < {AA}"
                )
    for surf in SURFACES:
        ratio = contrast(pal["base03"], pal[surf])
        if ratio < BASE03_FLOOR:
            failures.append(
                f"base03 #{pal['base03']} on {surf}: {ratio:.2f} < floor {BASE03_FLOOR}"
                " (comments would be unreadable)"
            )
    return failures


def check_readme_table(pal: dict[str, str]) -> list[str]:
    """The hexes in the README's palette table must match the scheme."""
    text = README.read_text(encoding="utf-8")
    rows = re.findall(r"^\|\s*(base0[0-9A-F])\s*\|[^|]*\|\s*`?#([0-9a-fA-F]{6})`?\s*\|", text, re.M)
    if not rows:
        return ["README.md: no palette table found"]
    return [
        f"README table says {slot} is #{hexv}, scheme says #{pal[slot]}"
        for slot, hexv in rows
        if slot in pal and hexv.lower() != pal[slot]
    ]


def check_readme_base03_claim(pal: dict[str, str]) -> list[str]:
    """The quoted base03 ratios (3.33 / 3.17 / 2.75) must match reality."""
    text = README.read_text(encoding="utf-8")
    quoted = re.search(r"\((?:[\d.]+ / )*([\d.]+) / ([\d.]+) / ([\d.]+)\)", text)
    if not quoted:
        return ["README.md: base03 contrast claim not found"]
    claimed = [float(x) for x in quoted.groups()]
    actual = [contrast(pal["base03"], pal[s]) for s in SURFACES]
    return [
        f"README claims base03 ratio {c:.2f} on {s}, computed {a:.2f}"
        for c, a, s in zip(claimed, actual, SURFACES)
        if abs(c - a) > 0.01
    ]


def check_site(pal: dict[str, str]) -> list[str]:
    """CSS variables and the swatch strip in index.html must match the scheme."""
    html = SITE.read_text(encoding="utf-8")
    failures = []

    for var, slot in (("ink", "base05"), ("accent", "base08"), ("ground", "base00")):
        m = re.search(rf"--{var}:\s*#([0-9a-fA-F]{{6}})", html)
        if not m:
            failures.append(f"index.html: --{var} not found")
        elif m.group(1).lower() != pal[slot]:
            failures.append(
                f"index.html --{var} is #{m.group(1).lower()}, scheme {slot} is #{pal[slot]}"
            )

    swatch = re.search(r'class="swatch".*?</div>', html, re.S)
    if not swatch:
        return failures + ["index.html: swatch strip not found"]
    order = [c.lower() for c in HEX.findall(swatch.group(0))]
    expected = [pal[f"base0{i:X}"] for i in range(16)]
    if order != expected:
        for i, (got, want) in enumerate(zip(order, expected)):
            if got != want:
                failures.append(
                    f"index.html swatch slot {i} (base0{i:X}) is #{got}, scheme says #{want}"
                )
        if len(order) != 16:
            failures.append(f"index.html swatch has {len(order)} spans, expected 16")
    return failures


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    pal = load_palette(SCHEME)

    if args.verbose or True:
        print(f"{'slot':7}{'hex':9}" + "".join(f"{s:>9}" for s in SURFACES))
        for slot in (f"base0{i:X}" for i in range(16)):
            ratios = [contrast(pal[slot], pal[s]) for s in SURFACES]
            if slot == "base03":
                flag = "  (documented exception)"
            elif slot in TEXT_SLOTS and min(ratios) < AA:
                flag = "  BELOW AA"
            else:
                flag = ""
            print(f"{slot:7}#{pal[slot]:8}" + "".join(f"{r:9.2f}" for r in ratios) + flag)
        print()

    failures = (
        check_ratios(pal)
        + check_readme_table(pal)
        + check_readme_base03_claim(pal)
        + check_site(pal)
    )

    if failures:
        print(f"FAIL — {len(failures)} claim(s) do not hold:")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("OK — every accent clears AA on all three surfaces; base03 is the only")
    print("     documented exception; README and index.html agree with the scheme.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
