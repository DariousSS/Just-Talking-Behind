p = op('/project1')
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '二维码-ig':
        sp.par.Texture = ''
if p.op('sc_qr_ig_img') is not None:
    p.op('sc_qr_ig_img').destroy()
print('已撤销：「二维码-ig」形状的纹理清空。')
