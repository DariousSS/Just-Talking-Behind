# 在 TD 的 Textport 里运行：把"表演窗口(柜子投影仪 gz_win)"和"被子窗口(sc_win2)"分别放到两个外接投影仪上，不再出现在电脑屏幕上。
# 外接投影仪 = 1920x1080 的屏幕（电脑自带屏幕是别的大小）。默认：序号小的 = 柜子，序号大的 = 被子；如果插反了，运行时加一行 SWAP = True。
import re, json
SWAP = globals().get('SWAP', False)
J = '/Users/shanzeyang/Desktop/I can Here You/ai-thesis/td_live/gaze_bridge/audio_fx.json'
mons = [(i, m.width, m.height) for i, m in enumerate(monitors)]
print('TD 看到的屏幕：', mons)
ext = [i for i, w, h in mons if (w, h) == (1920, 1080)]
if len(ext) != 2:
    print('没认出两个外接投影仪（需要恰好两块 1920x1080）。请确认系统设置→显示器里两个投影仪都是"扩展"，再运行一次。')
else:
    nl, nb = (ext[1], ext[0]) if SWAP else (ext[0], ext[1])
    txt = open(J, encoding='utf-8').read()
    for k, v in (('win_display', nl), ('bed_display', nb)):
        txt = re.sub(r'("%s"\s*:\s*)\d+' % k, lambda m, v=v: m.group(1) + str(v), txt)
    open(J, 'w', encoding='utf-8').write(txt)
    ge = op('/project1/sc_game_exec')
    cfg = dict(ge.fetch('cfg', None) or {})
    cfg['bed_display'] = nb
    ge.store('cfg', cfg)
    ge.store('bd_t', 0.0)
    w, g = op('/project1/sc_win2'), op('/project1/gz_win')
    w.par.winclose.pulse(); g.par.winclose.pulse()
    g.par.display = nl; w.par.display = nb
    for _w, _i in ((g, nl), (w, nb)):
        _w.par.alwaysontop = True
        _w.par.winoffsetx = _w.par.winoffsety = 0
        _w.par.winw, _w.par.winh = monitors[_i].width, monitors[_i].height
    run("op('/project1/gz_win').par.winopen.pulse(); op('/project1/sc_win2').par.winopen.pulse()", delayFrames=10)
    print('OK：柜子(gz_win) = 屏幕', nl, '| 被子(sc_win2) = 屏幕', nb)
SWAP = False
