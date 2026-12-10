p = op('/project1')
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '游戏说明':
        sp.par.Texture = ''
for n in ('sc_howto_flip', 'sc_howto_txt'):
    if p.op(n) is not None:
        p.op(n).destroy()
print('已撤销。')
