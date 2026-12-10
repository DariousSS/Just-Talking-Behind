p = op('/project1')
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip()  == '网站':
        sp.par.Texture = ''
for n in ('sc_web_flip', 'sc_web_txt'):
    if p.op(n) is not None:
        p.op(n).destroy()
print('已撤销：「网站」形状的纹理清空。')
