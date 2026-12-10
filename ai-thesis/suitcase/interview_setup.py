# 在 TD 的 Textport 里运行（可重复运行）：给被子 Kantan 里新建的「采访」形状贴上 "Interview" 字（黑底白字，和「游戏说明」「Your Room」一样的方向）。
# 改文字：改下面 TEXT 再重新运行。撤销：interview_undo.py
TEXT = 'My Story'
p = op('/project1')
hit, item = None, None
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '采访':
        hit, item = sp, s
if hit is None:
    print('没找到被子 Kantan 里名字叫「采访」的形状。')
else:
    asp = 3.0
    try:
        pts = [(q.x, q.y) for q in item.op('script1').points]
        w_ = max(q[0] for q in pts) - min(q[0] for q in pts)
        h_ = max(q[1] for q in pts) - min(q[1] for q in pts)
        if h_ > 0 and w_ > 0:
            asp = w_ / h_
    except Exception as e:
        print('读不到形状大小，先按宽高比', asp, '处理：', repr(e)[:60])
    W = 800
    H = max(60, int(W / asp))
    px = int(min(H * 0.55, W / (len(TEXT) * 0.62) * 0.85))      # 字号：高度和宽度都放得下，留边距
    t = p.op('sc_iv_txt') or p.create(textTOP, 'sc_iv_txt')
    t.par.outputresolution = 'custom'
    t.par.resolutionw, t.par.resolutionh = W, H
    t.par.fontsizex = px
    t.par.fontcolorr, t.par.fontcolorg, t.par.fontcolorb = 0.96, 0.92, 0.82
    t.par.bgcolorr, t.par.bgcolorg, t.par.bgcolorb = 0.0, 0.0, 0.0
    t.par.bgalpha = 1
    t.par.alignx, t.par.aligny = 'center', 'center'
    t.par.text = TEXT
    fl = p.op('sc_iv_flip') or p.create(flipTOP, 'sc_iv_flip')
    fl.par.flipx = True
    fl.par.flipy = True
    fl.inputConnectors[0].connect(t)
    fl.bypass = True            # 方向和「游戏说明」一样：Kantan 里看是倒的，被子投影出来是正的
    t.nodeX, t.nodeY, fl.nodeX, fl.nodeY = 2800, -5800, 3000, -5800
    hit.par.Texture = fl.path
    hit.par.Showtexture = True
    print('OK：「采访」的纹理 =', fl.path, '| 图', W, 'x', H, '| 字号', px, '| 形状宽高比', round(asp, 2))
