"""
提前画一排 Lucy 的脸：同一张脸（同一个种子），把某一层的某个通道从小调到大，存成一串编号图片。
TD 里用 Movie File In 读这个文件夹，再用"脸的位置"选第几张，就能实时、不烫地"推旋钮"。
（Lucy 画一张要 1-2 秒，不可能实时；所以先画好，TD 里只是切换图片。）

用法（在 ai-thesis/code 目录）：
  python lucy_sequence.py                                       # 默认：U3 层 102 号通道，40 张，力度 40 → 140
  python lucy_sequence.py --layer D3 --channel 96 --start 60 --end 160 --frames 40 --seed 1
  python lucy_sequence.py --steps 10 --size 256                 # 更快更粗
  python lucy_sequence.py --name 我的第一排
结果：ai-thesis/td_live/lucy_seq/<名字>/frame_000.png ... + sheet.png（缩略总览）+ info.json
时间：每张约 1.7 秒（20 步），40 张约 70 秒。
"""
import argparse
import json
import os
import sys
import time

from PIL import Image, ImageDraw

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import lucy_core as L          # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--layer", default="U3")
ap.add_argument("--channel", type=int, default=102)
ap.add_argument("--start", type=float, default=40.0, help="第一张的力度（这个模型 30 以下几乎看不出变化）")
ap.add_argument("--end", type=float, default=140.0, help="最后一张的力度")
ap.add_argument("--frames", type=int, default=40)
ap.add_argument("--steps", type=int, default=20)
ap.add_argument("--size", type=int, default=512, help="输出边长（原生 128，更大是放大的）")
ap.add_argument("--mode", default="even")
ap.add_argument("--region", default="full")
ap.add_argument("--t0", type=float, default=0.0)
ap.add_argument("--t1", type=float, default=1.0)
ap.add_argument("--name", default=None)
ap.add_argument("--cooldown", type=float, default=0.0, help="每张之间休息几秒（让电脑降温）")
args = ap.parse_args()

name = args.name or f"seed{args.seed}_{args.layer}_ch{args.channel}_{int(args.start)}-{int(args.end)}"
out = os.path.join("/Users/shanzeyang/Desktop/I can Here You/ai-thesis/td_live/lucy_seq", name)
os.makedirs(out, exist_ok=True)
L.load()
t0 = time.time()
thumbs = []
for i in range(args.frames):
    f = args.start + (args.end - args.start) * (i / max(1, args.frames - 1))
    edits = {args.layer: {"channel": args.channel, "factor": f, "mode": args.mode, "region": args.region,
                          "t0": args.t0, "t1": args.t1}}
    im = L.sample(args.seed, edits, args.steps, args.size)
    im.save(os.path.join(out, f"frame_{i:03d}.png"))
    thumbs.append((i, f, im.resize((128, 128))))
    print(f"  {i + 1}/{args.frames}  力度 {f:.1f}", flush=True)
    if args.cooldown:
        time.sleep(args.cooldown)
cols = 10
rows = (len(thumbs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 128, rows * 142), (15, 15, 15)); d = ImageDraw.Draw(sheet)
for k, (i, f, im) in enumerate(thumbs):
    x, y = (k % cols) * 128, (k // cols) * 142
    sheet.paste(im, (x, y + 14)); d.text((x + 2, y + 1), f"{i}: +{f:.0f}", fill=(255, 230, 120))
sheet.save(os.path.join(out, "sheet.png"))
json.dump(vars(args) | {"folder": out}, open(os.path.join(out, "info.json"), "w"), ensure_ascii=False, indent=1)
print(f"[完成] {args.frames} 张，用时 {time.time() - t0:.0f} 秒 -> {out}")
