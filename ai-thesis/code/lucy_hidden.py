"""
Lucy 隐藏层实验（每张脸约 1.7 秒 @20 步；想更细用 --steps 50，约 4 秒）

  python lucy_hidden.py grid                    # 层 x 通道网格（6 层 x 每层 3 个随机通道）
  python lucy_hidden.py ladder --layer D3 --channel 100     # 同一通道：力度从小到大
  python lucy_hidden.py window --layer D3 --channel 100     # 同一通道：在擦雾的不同时间段里改
  python lucy_hidden.py grid --factor 8 --seed 5 --layers D2,MID,U2
  可选：--mode random（加随机）  --region center  --steps 50
结果：ai-thesis/outputs_lucy/<时间>/
"""
import argparse
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import lucy_core as L          # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["grid", "ladder", "window"])
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--factor", type=float, default=8.0)
ap.add_argument("--steps", type=int, default=20)
ap.add_argument("--layers", default="D2,D3,MID,U1,U2,U3")
ap.add_argument("--channels-per-layer", type=int, default=3)
ap.add_argument("--channel-seed", type=int, default=0)
ap.add_argument("--layer", default="D3")
ap.add_argument("--channel", type=int, default=100)
ap.add_argument("--mode", default="even")
ap.add_argument("--region", default="full")
ap.add_argument("--tile", type=int, default=180)
args = ap.parse_args()

L.load()
S = args.tile
od = os.path.join("/Users/shanzeyang/Desktop/I can Here You/ai-thesis/outputs_lucy", time.strftime("%Y%m%d_%H%M%S"))
os.makedirs(od, exist_ok=True)
t0 = time.time()


def edit(layer, ch, f, t0_=0.0, t1_=1.0):
    return {layer: {"channel": ch, "factor": f, "mode": args.mode, "region": args.region, "t0": t0_, "t1": t1_}}


base = L.sample(args.seed, steps=args.steps, size=S)
if args.cmd == "grid":
    names = [n.strip() for n in args.layers.split(",")]
    rng = np.random.RandomState(args.channel_seed)
    nch = args.channels_per_layer
    sheet = Image.new("RGB", (S * (1 + nch), (S + 16) * len(names)), (15, 15, 15)); d = ImageDraw.Draw(sheet)
    for r, n in enumerate(names):
        info = L.layer_info(n)
        chans = sorted(rng.choice(info["channels"], nch, replace=False).tolist())
        y = r * (S + 16)
        d.text((4, y + 2), f"layer {n}: {info['res']}x{info['res']}, {info['channels']} channels  (+{args.factor} x std, {args.mode}, {args.region})", fill=(255, 230, 120))
        sheet.paste(base, (0, y + 16)); d.text((4, y + 18), "original", fill=(255, 255, 255))
        for k, ch in enumerate(chans):
            im = L.sample(args.seed, edit(n, ch, args.factor), args.steps, S)
            sheet.paste(im, (S * (k + 1), y + 16)); d.text((S * (k + 1) + 4, y + 18), f"ch {ch}", fill=(255, 255, 255))
        print(f"  层 {n} 完成")
    p = os.path.join(od, "grid.png")
elif args.cmd == "ladder":
    fs = [0, 8, 32, 100, 300, 1000]
    sheet = Image.new("RGB", (S * len(fs), S + 34), (15, 15, 15)); d = ImageDraw.Draw(sheet)
    info = L.layer_info(args.layer)
    d.text((4, 4), f"layer {args.layer} ({info['res']}x{info['res']}) channel {args.channel}, seed {args.seed}, {args.mode}, {args.region}", fill=(255, 230, 120))
    for k, f in enumerate(fs):
        im = base if f == 0 else L.sample(args.seed, edit(args.layer, args.channel, f), args.steps, S)
        sheet.paste(im, (S * k, 34)); d.text((S * k + 4, 20), f"+{f} std", fill=(255, 255, 255))
    p = os.path.join(od, f"ladder_{args.layer}_c{args.channel}.png")
else:   # window
    wins = [("always 0-100%", 0, 1), ("early 0-33%", 0, .33), ("middle 33-66%", .33, .66), ("late 66-100%", .66, 1)]
    sheet = Image.new("RGB", (S * (1 + len(wins)), S + 34), (15, 15, 15)); d = ImageDraw.Draw(sheet)
    info = L.layer_info(args.layer)
    d.text((4, 4), f"layer {args.layer} ({info['res']}x{info['res']}) channel {args.channel}, +{args.factor} std, seed {args.seed}: WHEN during denoising", fill=(255, 230, 120))
    sheet.paste(base, (0, 34)); d.text((4, 20), "original", fill=(255, 255, 255))
    for k, (nm, a, b) in enumerate(wins, 1):
        im = L.sample(args.seed, edit(args.layer, args.channel, args.factor, a, b), args.steps, S)
        sheet.paste(im, (S * k, 34)); d.text((S * k + 4, 20), nm, fill=(255, 255, 255))
    p = os.path.join(od, f"window_{args.layer}_c{args.channel}.png")
sheet.save(p)
print(f"[完成] 用时 {time.time() - t0:.0f} 秒 -> {p}")
