# 在 TD 的 Textport 里运行：把被子 Kantan 里「二维码」形状摆正成长方形并缩小。撤销：qr_shape_undo.py
# 原理：Kantan 把四个角被拖离的量存在 keyOffset 表（id 0=左下 1=右下 2=左上 3=右上）。清零=摆正；再往中心各收 SHRINK 就是缩小。
SHRINK = 0.2        # 每个角向中心收的量：0.2 约等于缩到 60%；想再小改 0.25，想大一点改 0.1
s = [x for x in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4) if x.op('parameters') is not None and hasattr(x.op('parameters').par, 'Name') and str(x.op('parameters').par.Name.eval()).strip() == '二维码'][0]
t = s.op('keyOffset')
old = [[c.val for c in r] for r in t.rows()]
if not op('/project1').fetch('qr_key_backup', None):
    op('/project1').store('qr_key_backup', old)          # 只在第一次备份原样，方便撤销
dirs = {'0': (1, 1), '1': (-1, 1), '2': (1, -1), '3': (-1, -1)}
for r in range(1, t.numRows):
    k = t[r, 0].val
    t[r, 1] = dirs[k][0] * SHRINK
    t[r, 2] = dirs[k][1] * SHRINK
print('keyOffset 已改：', [[c.val for c in r] for r in t.rows()])
print('四个角现在：', [(round(q.x, 2), round(q.y, 2)) for q in s.op('keyHandles').points])
