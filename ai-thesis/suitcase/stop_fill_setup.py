# 在 TD 的 Textport 里运行（可重复运行）：把红字 STOP ASIAN HATE 叠在被子的「人脸万花筒」纹理上（结尾最后一张卡出现时，游戏脚本会让红字一点点铺满）。
# 被子投影仪的画面是 Kantan 里「人脸万花筒」形状的纹理（原来是 sc_bed_face）。做法：新建 sc_stop_txt（红字、透明底）+ sc_bed_face_stop（红字盖在 sc_bed_face 上），再把那个形状的纹理换成 sc_bed_face_stop。
# 游戏脚本的"纹理守护"也会自动贴 sc_bed_face_stop。撤销：stop_fill_undo.py
p = op('/project1')
# 先清掉上一版（直接换被子窗口画面）留下的东西
old = p.op('sc_stop_over')
if old is not None:
    w0 = op('/project1/sc_win2')
    try:
        if str(w0.par.winop.eval()).endswith('sc_stop_over'):
            w0.par.winop = old.fetch('prev', '/project1/sc_bedkantan/kantanMapper')
    except Exception:
        pass
    old.destroy()
src = p.op('sc_bed_face')
if src is None:
    print('找不到 sc_bed_face（被子的人脸万花筒纹理），先不动。')
else:
    t = p.op('sc_stop_txt') or p.create(textTOP, 'sc_stop_txt')
    o = p.op('sc_bed_face_stop') or p.create(overTOP, 'sc_bed_face_stop')
    t.par.outputresolution = 'custom'
    t.par.resolutionw, t.par.resolutionh = src.width, src.height
    t.par.fontsizex = 88
    t.par.fontcolorr, t.par.fontcolorg, t.par.fontcolorb = 1.0, 0.12, 0.12
    t.par.bgalpha = 0
    t.par.alignx, t.par.aligny = 'left', 'top'
    t.par.text = ' '
    fl = p.op('sc_stop_flip') or p.create(flipTOP, 'sc_stop_flip')      # 被子投影仪是倒挂的，红字要转 180 度
    fl.par.flipx = True
    fl.par.flipy = True
    fl.inputConnectors[0].connect(t)
    fl.nodeX, fl.nodeY = 2900, -4800
    o.inputConnectors[0].connect(fl)
    o.inputConnectors[1].connect(src)
    t.nodeX, t.nodeY, o.nodeX, o.nodeY = 2800, -4800, 3000, -4800
    hit = None
    for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
        sp = s.op('parameters')
        if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '人脸万花筒':
            hit = sp
    if hit is None:
        print('没找到名字叫「人脸万花筒」的形状。')
    else:
        hit.par.Texture = o.path
        hit.par.Showtexture = True
        print('OK：「人脸万花筒」的纹理 =', o.path, '（红字层大小', t.par.resolutionw.eval(), 'x', t.par.resolutionh.eval(), '）')
