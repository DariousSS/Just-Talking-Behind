p = op('/project1')
bk = p.fetch('qr_square_backup', None)
if not bk:
    print('没有备份，没法撤销。')
else:
    for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
        sp = s.op('parameters')
        if sp is not None and hasattr(sp.par, 'Name') and str(sp.par.Name.eval()).strip() in bk:
            t = s.op('keyOffset')
            old = bk[str(sp.par.Name.eval()).strip()]
            for r in range(1, t.numRows):
                t[r, 1] = old[r][1]
                t[r, 2] = old[r][2]
    print('已撤销，两个二维码的角回到运行前的位置（图还是正方形版本）。')
