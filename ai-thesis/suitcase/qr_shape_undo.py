s = [x for x in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4) if x.op('parameters') is not None and hasattr(x.op('parameters').par, 'Name') and str(x.op('parameters').par.Name.eval()).strip() == '二维码'][0]
old = op('/project1').fetch('qr_key_backup', None)
if not old:
    print('没有备份，没法撤销。')
else:
    t = s.op('keyOffset')
    for r in range(1, t.numRows):
        t[r, 1] = old[r][1]
        t[r, 2] = old[r][2]
    print('已撤销，四个角回到原来的位置。')
