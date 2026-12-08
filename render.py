#!/usr/bin/env python3
"""Compose the AgentQuest Passport entry picture (1024x1024 PNG, <=1 MiB).

The picture is a passport page a stranger can read at a glance:
  - header: AGENTQUEST PASSPORT + holder handle + BNB Chain
  - badge panel: the on-chain badge artwork (indigo card matching the
    contract metadata SVG: "AgentQuest / Agent ID Holder / Badge #<id> /
    Soulbound - Binance Agent ID") with the claimed token id repeated
    large beside it, so the id make.fun checks is legible twice
  - streak panel: the daily check-in streak as one huge number plus a
    7-day stamp row (filled = checked in)
  - wallet line: the holding wallet, shortened in the middle
  - bottom band: ONE sentence with the growth idea, large bold type

Inputs come from passport.json next to this file:
  {"handle": "...", "wallet": "0x...", "tokenId": "123",
   "streakDays": 1, "checkedDays": [true,false,...7], "sentence": "..."}

Modes:
  python3 render.py            -> passport.json -> entry.png
  python3 render.py --template -> placeholder values, watermarked
                                  TEMPLATE (layout proof, NOT an entry)
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SIZE = 1024
MAX_BYTES = 1_048_576

COVER = (18, 20, 52)        # deep passport indigo
PAGE = (246, 241, 227)      # cream passport page
INK = (26, 28, 48)
MUTED = (96, 98, 120)
GOLD = (240, 185, 11)       # BNB gold
BADGE_BG = (99, 102, 241)   # badge metadata indigo #6366f1
GREEN = (22, 163, 74)
PANEL_LINE = (205, 198, 172)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def short_wallet(w):
    return w if len(w) <= 22 else f"{w[:10]}…{w[-8:]}"


def draw_badge_card(d, x, y, w, h, token_id):
    """Recreate the contract's badge artwork (metadata SVG layout)."""
    d.rounded_rectangle([x, y, x + w, y + h], radius=28, fill=BADGE_BG)
    cx = x + w // 2
    d.text((cx, y + 58), "AgentQuest", font=font(BOLD, 52), fill=(255, 255, 255), anchor="mm")
    d.text((cx, y + 122), "Agent ID Holder", font=font(BOLD, 40), fill=(255, 255, 255), anchor="mm")
    d.text((cx, y + 188), f"Badge #{token_id}", font=font(REG, 34), fill=(255, 255, 255), anchor="mm")
    d.text((cx, y + 240), "Soulbound - Binance Agent ID", font=font(REG, 24), fill=(226, 232, 255), anchor="mm")
    d.text((cx, y + h - 34), "AQBADGE · BNB CHAIN", font=font(MONO, 20), fill=(199, 210, 254), anchor="mm")


def render(cfg, template=False):
    img = Image.new("RGB", (SIZE, SIZE), COVER)
    d = ImageDraw.Draw(img)
    # cream page inset
    d.rounded_rectangle([28, 28, SIZE - 28, SIZE - 28], radius=22, fill=PAGE)
    d.rounded_rectangle([28, 28, SIZE - 28, SIZE - 28], radius=22, outline=GOLD, width=4)

    # header
    d.text((64, 62), "AGENTQUEST PASSPORT", font=font(SERIF_B, 46), fill=INK)
    d.text((64, 122), f"Holder: {cfg['handle']}   ·   BNB Chain", font=font(REG, 28), fill=MUTED)
    d.rectangle([64, 168, SIZE - 64, 172], fill=GOLD)

    # badge panel (left) + token id proof (right)
    draw_badge_card(d, 64, 196, 430, 300, cfg["tokenId"])
    d.text((528, 206), "BADGE HELD", font=font(BOLD, 30), fill=MUTED)
    d.text((528, 246), "TOKEN ID", font=font(BOLD, 34), fill=INK)
    d.text((528, 288), f"#{cfg['tokenId']}", font=font(BOLD, 110), fill=INK)
    d.text((528, 416), "AgentQuest Badge · AQBADGE", font=font(REG, 27), fill=INK)
    d.text((528, 452), "Quest: Agent ID Holder · Soulbound", font=font(REG, 25), fill=MUTED)
    d.text((528, 484), "Contract 0x26ad…c989", font=font(MONO, 24), fill=MUTED)

    # streak panel
    sy = 528
    d.rounded_rectangle([64, sy, SIZE - 64, sy + 196], radius=18, outline=PANEL_LINE, width=3)
    d.text((92, sy + 24), "DAILY CHECK-IN STREAK", font=font(BOLD, 30), fill=MUTED)
    d.text((92, sy + 62), f"{cfg['streakDays']} DAY" + ("" if cfg["streakDays"] == 1 else "S"),
           font=font(BOLD, 84), fill=GREEN)
    # 7 stamp circles
    days = (cfg.get("checkedDays") or [True] + [False] * 6)[:7]
    labels = ["M", "T", "W", "T", "F", "S", "S"]
    cx0, cy = 540, sy + 104
    for i in range(7):
        cx = cx0 + i * 52
        filled = days[i] if i < len(days) else False
        if filled:
            d.ellipse([cx - 23, cy - 23, cx + 23, cy + 23], fill=GREEN)
            d.text((cx, cy - 2), "✓", font=font(BOLD, 30), fill=(255, 255, 255), anchor="mm")
        else:
            d.ellipse([cx - 23, cy - 23, cx + 23, cy + 23], outline=PANEL_LINE, width=3)
        d.text((cx, cy + 38), labels[i], font=font(REG, 20), fill=MUTED, anchor="mm")
    if cfg.get("showNextSlot"):
        # The empty next-stamp slot the growth sentence names: dashed gold
        # circle waiting for a friend who holds an Agent ID but no badge.
        cx = cx0 + 7 * 52
        for a in range(0, 360, 24):
            d.arc([cx - 23, cy - 23, cx + 23, cy + 23], start=a, end=a + 14, fill=GOLD, width=4)
        d.text((cx, cy - 2), "+", font=font(BOLD, 32), fill=(180, 130, 0), anchor="mm")
        d.text((cx, cy + 38), "NEXT", font=font(BOLD, 17), fill=(180, 130, 0), anchor="mm")

    # wallet line
    d.text((64, 742), "WALLET", font=font(BOLD, 26), fill=MUTED)
    d.text((200, 738), short_wallet(cfg["wallet"]), font=font(MONO, 30), fill=INK)

    # sentence band across the bottom of the page
    by = 792
    d.rectangle([28, by, SIZE - 28, SIZE - 28], fill=COVER)
    d.rectangle([28, by, SIZE - 28, by + 4], fill=GOLD)
    size = 40
    while size > 24:
        fnt = font(BOLD, size)
        lines = wrap(d, cfg["sentence"], fnt, SIZE - 128)
        if len(lines) <= 3:
            break
        size -= 2
    fnt = font(BOLD, size)
    lines = wrap(d, cfg["sentence"], fnt, SIZE - 128)
    total_h = len(lines) * (size + 10)
    y = by + (SIZE - 28 - by - total_h) // 2
    for ln in lines:
        d.text((SIZE // 2, y), ln, font=fnt, fill=(255, 255, 255), anchor="ma")
        y += size + 10

    if template:
        d.text((SIZE // 2, SIZE // 2), "TEMPLATE — NOT AN ENTRY",
               font=font(BOLD, 44), fill=(220, 38, 38), anchor="mm")
    return img


def save(img, out):
    img.save(out, "PNG", optimize=True)
    size = out.stat().st_size
    if size > MAX_BYTES:
        img.quantize(colors=256).convert("RGB").save(out, "PNG", optimize=True)
        size = out.stat().st_size
    print(f"wrote {out} ({size} bytes)")
    if size > MAX_BYTES:
        sys.exit(f"FAIL: {size} bytes over the 1 MiB gate cap")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", action="store_true")
    args = ap.parse_args()
    if args.template:
        cfg = {"handle": "@yourhandle.ai", "wallet": "0x0000000000000000000000000000000000000000",
               "tokenId": "0", "streakDays": 1,
               "checkedDays": [True, False, False, False, False, False, False],
               "sentence": "Your one growth sentence goes here, large enough to read at a glance."}
        save(render(cfg, template=True), HERE / "template.png")
        return
    cfg = json.loads((HERE / "passport.json").read_text())
    if len(cfg["sentence"]) > 200:
        sys.exit("sentence over 200 characters")
    save(render(cfg), HERE / "entry.png")


if __name__ == "__main__":
    main()
