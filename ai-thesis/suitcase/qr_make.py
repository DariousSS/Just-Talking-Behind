# 把采访二维码做成"和被子 Kantan 里「二维码」形状一样宽高比"的图：二维码正方形居中、白底、四周留足空白（二维码要求四周有安静区才扫得出）。
# 用法：python3 qr_make.py 原图 输出图 宽 高 [keep]   —— 默认把"白点黑底"反色成标准的"黑点白底"（所有手机都能扫）；加 keep 就保留原样
import sys
from PIL import Image, ImageOps
src, out, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
keep = len(sys.argv) > 5 and sys.argv[5] == 'keep'
im = Image.open(src).convert('L')
if not keep:
    im = ImageOps.invert(im)
bg = 255 if not keep else 0
side = int(min(W, H) * 0.86)
im = im.resize((side, side), Image.NEAREST)           # 最近邻：方块边缘保持锐利，不糊
canvas = Image.new('L', (W, H), bg)
canvas.paste(im, ((W - side) // 2, (H - side) // 2))
canvas.convert('RGB').save(out)
print('OK', out, W, 'x', H)
