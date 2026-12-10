p = op('/project1')
for n in ('sc_bed_face_stop', 'sc_stop_over', 'sc_stop_flip', 'sc_stop_txt'):
    if p.op(n) is not None:
        p.op(n).destroy()
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() == '人脸万花筒':
        sp.par.Texture = '/project1/sc_bed_face'
print('已撤销：「人脸万花筒」的纹理恢复为 sc_bed_face。')
