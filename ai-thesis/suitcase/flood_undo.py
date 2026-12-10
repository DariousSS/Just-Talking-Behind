p = op('/project1')
for s in op('/project1/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '他人视角':
        sp.par.Texture = '/project1/sc_sub'
for n in ('sc_sub_flood', 'sc_fl_ob', 'sc_fl_oc', 'sc_fl_xa', 'sc_fl_xb', 'sc_fl_xc', 'sc_fl_a', 'sc_fl_b', 'sc_fl_c', 'sc_flood_lv', 'sc_flood_img'):
    if p.op(n) is not None:
        p.op(n).destroy()
print('已撤销：「他人视角」的纹理恢复为 sc_sub。')
