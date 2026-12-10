# 在 TD 的 Textport 里运行（可重复运行）：把游戏说明写进被子 Kantan 里新建的「游戏说明」形状，一直显示。
# 做法：新建文字层 sc_howto_txt（大小按形状的宽高比算），再翻转节点 sc_howto_flip（默认关着；被子上字是倒的就把它打开），把形状的纹理设成它。
# 改文字：改下面 HOWTO；改完重新运行。撤销：howto_undo.py
import textwrap
HOWTO = [      # 给路过的人看的说明（不是给玩家的）：怎么开始 + 背景。想改文字：改这里再重新运行
    "HOW TO PLAY",
    "Lie down on the bed.",
    "Wave your hand in front of the camera to start.",
    "Then keep waving your hand in front of the camera to find the lights.",
    "ABOUT",
    "You are a child who lives in this house. Your family rents out a room to pay the bills.",
    "A girl has just moved in. She keeps her door closed. She keeps a secret.",
]
p = op('/project1')
hit, item = None, None
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '游戏说明':
        hit, item = sp, s
if hit is None:
    print('没找到被子 Kantan 里名字叫「游戏说明」的形状。')
else:
    asp = 0.65
    try:
        pts = [(q.x, q.y) for q in item.op('script1').points]
        w_ = max(q[0] for q in pts) - min(q[0] for q in pts)
        h_ = max(q[1] for q in pts) - min(q[1] for q in pts)
        if h_ > 0 and w_ > 0:
            asp = w_ / h_
    except Exception as e:
        print('读不到形状大小，先按宽高比', asp, '处理：', repr(e)[:60])
    W = 800
    H = int(W / asp)
    px = 60
    while px > 18:                                       # 从大到小试字号，找到刚好放得下的
        wrap = max(8, int(W * 0.72 / (px * 0.62)))          # 每行字数留够边距，左右不会被切
        lines = []
        for para in HOWTO:
            lines.extend(textwrap.wrap(para, wrap))
            lines.append('')
        if len(lines) * px * 1.3 <= H * 0.92:
            break
        px -= 2
    t = p.op('sc_howto_txt') or p.create(textTOP, 'sc_howto_txt')
    t.par.outputresolution = 'custom'
    t.par.resolutionw, t.par.resolutionh = W, H
    t.par.fontsizex = px
    t.par.fontcolorr, t.par.fontcolorg, t.par.fontcolorb = 0.96, 0.92, 0.82
    t.par.bgcolorr, t.par.bgcolorg, t.par.bgcolorb = 0.0, 0.0, 0.0
    t.par.bgalpha = 1                                    # 黑色底
    t.par.alignx, t.par.aligny = 'center', 'center'
    t.par.text = chr(10).join(lines).strip(chr(10))
    fl = p.op('sc_howto_flip') or p.create(flipTOP, 'sc_howto_flip')
    fl.par.flipx = True
    fl.par.flipy = True
    fl.inputConnectors[0].connect(t)
    fl.bypass = True
    t.nodeX, t.nodeY, fl.nodeX, fl.nodeY = 2800, -5400, 3000, -5400
    hit.par.Texture = fl.path
    hit.par.Showtexture = True
    print('OK：「游戏说明」的纹理 =', fl.path, '| 文字层', W, 'x', H, '| 字号', px, '| 形状宽高比', round(asp, 2))
