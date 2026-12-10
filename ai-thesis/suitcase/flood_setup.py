# 在 TD 的 Textport 里运行（可重复运行）：给「他人视角」装上"那句话一句一句打出很多遍"的红字效果（不用图片，全是文字）。
# 做法：三层红字（sc_fl_a 大 / sc_fl_b 中 / sc_fl_c 小，各自歪一点）叠在字幕 sc_sub 上，叠成 sc_sub_flood，再把「他人视角」形状的纹理换成它。
# 撤销：flood_undo.py
p = op('/project1')
sub, st = p.op('sc_sub'), p.op('sc_sub_txt')
if sub is None or st is None:
    print('找不到 sc_sub / sc_sub_txt，先不动。')
else:
    for n in ('sc_flood_img', 'sc_flood_lv'):             # 上一版（图片）留下的，清掉
        if p.op(n) is not None:
            p.op(n).destroy()
    W, H = int(st.par.resolutionw.eval()), int(st.par.resolutionh.eval())
    spec = (('a', 64, -7.0, (0.92, 0.10, 0.10)), ('b', 44, 5.0, (0.62, 0.05, 0.05)), ('c', 30, -90.0, (0.95, 0.20, 0.15)))
    tx, xf = {}, {}
    for k, px, rot, col in spec:
        t = p.op('sc_fl_' + k) or p.create(textTOP, 'sc_fl_' + k)
        t.par.outputresolution = 'custom'
        t.par.resolutionw, t.par.resolutionh = W, H
        t.par.fontsizex = px
        t.par.fontcolorr, t.par.fontcolorg, t.par.fontcolorb = col
        t.par.bgalpha = 0
        t.par.alignx, t.par.aligny = 'left', 'top'
        t.par.text = ' '
        x = p.op('sc_fl_x' + k) or p.create(transformTOP, 'sc_fl_x' + k)
        x.par.rotate = rot
        x.inputConnectors[0].connect(t)
        tx[k], xf[k] = t, x
    oc = p.op('sc_fl_oc') or p.create(overTOP, 'sc_fl_oc')       # 小字盖在字幕上
    oc.inputConnectors[0].connect(xf['c']); oc.inputConnectors[1].connect(sub)
    ob = p.op('sc_fl_ob') or p.create(overTOP, 'sc_fl_ob')       # 中字盖在上面
    ob.inputConnectors[0].connect(xf['b']); ob.inputConnectors[1].connect(oc)
    ov = p.op('sc_sub_flood') or p.create(overTOP, 'sc_sub_flood')   # 大字盖在最上
    ov.inputConnectors[0].connect(xf['a']); ov.inputConnectors[1].connect(ob)
    y = -5200
    for i, n in enumerate(('sc_fl_a', 'sc_fl_b', 'sc_fl_c', 'sc_fl_xa', 'sc_fl_xb', 'sc_fl_xc', 'sc_fl_oc', 'sc_fl_ob', 'sc_sub_flood')):
        p.op(n).nodeX, p.op(n).nodeY = 2800 + 200 * i, y
    hit = None
    for s in op('/project1/kantanMapper/project/allShapes').findChildren(maxDepth=4):
        sp = s.op('parameters')
        if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '他人视角':
            hit = sp
    if hit is None:
        print('没找到名字叫「他人视角」的形状。')
    else:
        hit.par.Texture = ov.path
        hit.par.Showtexture = True
        print('OK：「他人视角」的纹理 =', ov.path, '| 文字层大小', W, 'x', H)
