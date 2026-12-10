# 在 TD 的 Textport 里运行（可重复运行）：把被子 Kantan 里两个二维码形状（二维码-采访 / 二维码-ig）都摆成"正方形、一样大"，并把二维码图重新做成正方形（不拉伸）。
# 原理：每个形状的原始大小在 script1 里；四个角被拖离的量在 keyOffset 表里（单位是形状自己的宽/高）。清掉拖动，再按目标边长往中心收。
# 目标边长 SIDE：默认取两个形状里较小的那条边的 SCALE 倍。想更大改 SCALE（最大 1.0 = 不缩）。撤销：qr_square_undo.py
import subprocess
SCALE = 0.85
BASE = '/Users/shanzeyang/Desktop/I can Here You/ai-thesis/suitcase'
ITEMS = [('二维码-采访', 'sc_qr_img', 'interview_qr_src.png'), ('二维码-ig', 'sc_qr_ig_img', 'ig_qr_src.png')]
p = op('/project1')
found = {}
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name'):
        found[str(sp.par.Name.eval()).strip()] = s
size = {}
for nm, node, src in ITEMS:
    s = found.get(nm)
    if s is None:
        print('没找到形状：', nm)
        break
    pts = [(q.x, q.y) for q in s.op('script1').points]
    size[nm] = (max(q[0] for q in pts) - min(q[0] for q in pts), max(q[1] for q in pts) - min(q[1] for q in pts))
else:
    SIDE = SCALE * min(min(v) for v in size.values())
    bk = p.fetch('qr_square_backup', None) or {}
    for nm, node, src in ITEMS:
        s = found[nm]
        w, h = size[nm]
        t = s.op('keyOffset')
        if nm not in bk:
            bk[nm] = [[c.val for c in r] for r in t.rows()]
        ox, oy = 0.5 * (1 - SIDE / w), 0.5 * (1 - SIDE / h)
        dirs = {'0': (1, 1), '1': (-1, 1), '2': (1, -1), '3': (-1, -1)}
        for r in range(1, t.numRows):
            k = t[r, 0].val
            t[r, 1] = dirs[k][0] * ox
            t[r, 2] = dirs[k][1] * oy
        out = BASE + '/qr/' + src.replace('_src', '_sq')
        r_ = subprocess.run(['/opt/miniconda3/bin/python3', BASE + '/qr_make.py', BASE + '/qr/' + src, out, '1000', '1000', 'keep'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        img = p.op(node) or p.create(moviefileinTOP, node)
        img.par.file = out
        s.op('parameters').par.Texture = img.path
        print(nm, '| 原大小', round(w), 'x', round(h), '-> 正方形边长', round(SIDE), '| 图生成', 'OK' if r_.returncode == 0 else '失败')
    p.store('qr_square_backup', bk)
    print('完成。两个二维码现在一样大、正方形。')
