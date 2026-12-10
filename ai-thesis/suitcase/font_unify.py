# 在 TD 的 Textport 里运行（可重复运行）：把被子投影仪上所有文字（Your Room / 游戏说明 / Interview / Instagram / 网站）调成"投出来一样大"。
# 原理：每个形状大小不同，文字层的像素大小就要按形状反着算。以「游戏说明」为标准（它字最多、最小），其他对齐它。
# 想整体更大/更小：改下面 SCALE（1.0 = 和游戏说明一样大；1.3 = 都放大 30%，但游戏说明会装不下，所以只对不会超出的生效）。
SCALE = 1.0
LAYERS = [('你的房间名牌', 'sc_yourplate'), ('游戏说明', 'sc_howto_txt'), ('采访', 'sc_iv_txt'), ('instgram', 'sc_ig_txt'), ('网站', 'sc_web_txt')]
p = op('/project1')
info = {}
for s in op('/project1/sc_bedkantan/kantanMapper/project/allShapes').findChildren(maxDepth=4):
    sp = s.op('parameters')
    if sp is None or not hasattr(sp.par, 'Name'):
        continue
    nm = str(sp.par.Name.eval()).strip().lower()
    try:
        pts = [(q.x, q.y) for q in s.op('script1').points]
        info[nm] = max(q[0] for q in pts) - min(q[0] for q in pts)       # 形状在画布上的宽度
    except Exception:
        pass
rows = []
for shape, node in LAYERS:
    t = p.op(node)
    w = info.get(shape.lower())
    if t is None or not w:
        print('跳过', shape, '（找不到文字层', node, '或形状）')
        continue
    rows.append((shape, t, t.par.resolutionw.eval(), w))
ref = [r for r in rows if r[0] == '游戏说明']
if not ref:
    print('没找到「游戏说明」，没法做标准。')
else:
    shape, t, rw, w = ref[0]
    target = t.par.fontsizex.eval() * w / rw * SCALE           # 标准：游戏说明投出来的字高（画布单位）
    for shape, t, rw, w in rows:
        if shape == '游戏说明':
            continue
        px = int(round(target * rw / w))
        txt = t.par.text.eval()
        longest = max((len(x) for x in str(txt).split(chr(10))), default=0)
        cap = int(0.85 * rw / (max(longest, 1) * 0.68))          # 放不下就缩：占宽不超过 85%（字宽按 0.68 倍字号估，偏保守）
        nl = max(1, len(str(txt).split(chr(10))))
        cap = min(cap, int(0.85 * t.par.resolutionh.eval() / (nl * 1.25)))      # 行数多时高度也要放得下
        shrunk = px > cap
        px = min(px, cap)
        t.par.fontsizex = px
        fit = longest * px * 0.68 / rw
        print(shape, '字号 ->', px, '| 估计占宽', round(fit * 100), '%', '（放不下，已自动缩小；想和别的一样大就把 Kantan 里这个形状拉宽，再运行一次）' if shrunk else '')
    print('标准（游戏说明）投出来的字高：', round(target, 1), '画布单位。之后别再单独运行 interview_setup / instagram_setup / howto_setup（会把字号重新自动算），改完它们要再运行本脚本一次。')
