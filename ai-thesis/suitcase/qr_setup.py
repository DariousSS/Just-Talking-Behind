# 在 TD 的 Textport 里运行（可重复运行）：把采访二维码贴到被子 Kantan 里的「二维码」形状上（同时清掉它原来贴的纹理 sc_chk_suit）。
# 想保留原来"白点黑底"的样子：把下面 KEEP 改成 True 再运行。想换二维码图：替换 qr/interview_qr_src.png 再运行。撤销：qr_undo.py
import subprocess
KEEP = True
BASE = '/Users/shanzeyang/Desktop/I can Here You/ai-thesis/suitcase'
p = op('/project1')
hit, item = None, None
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '二维码-采访':
        hit, item = sp, s
if hit is None:
    print('没找到被子 Kantan 里名字叫「二维码」的形状。')
else:
    asp = 1.0
    try:
        pts = [(q.x, q.y) for q in item.op('script1').points]
        w_ = max(q[0] for q in pts) - min(q[0] for q in pts)
        h_ = max(q[1] for q in pts) - min(q[1] for q in pts)
        if h_ > 0 and w_ > 0:
            asp = w_ / h_
    except Exception as e:
        print('读不到形状大小，先按正方形处理：', repr(e)[:60])
    W = 1000
    H = max(200, int(W / asp))
    args = ['/opt/miniconda3/bin/python3', BASE + '/qr_make.py', BASE + '/qr/interview_qr_src.png', BASE + '/qr/interview_qr_fit.png', str(W), str(H)] + (['keep'] if KEEP else [])
    r = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if r.returncode != 0:
        print('生成二维码图失败（返回', r.returncode, '）。')
    else:
        img = p.op('sc_qr_img') or p.create(moviefileinTOP, 'sc_qr_img')
        img.par.file = BASE + '/qr/interview_qr_fit.png'
        img.nodeX, img.nodeY = 2800, -5600
        hit.par.Texture = img.path          # 直接换掉原来的纹理（原来是 sc_chk_suit）
        hit.par.Showtexture = True
        print('OK：「二维码」的纹理 =', img.path, '| 图大小', W, 'x', H, '| 形状宽高比', round(asp, 2), '| 保留原样' if KEEP else '| 已反色成黑点白底')
