# 在 TD 的 Textport 里运行（一次）：每次打开工程，自动把 MediaPipe 的摄像头切到外接摄像头（名字里有 CAM_KEY 的那个）。
# 原因：打开工程时 MediaPipe 页面的摄像头列表里只有电脑自带的，外接的要等页面加载完、刷新一次列表才出现，工程里存的名字就会被丢掉，回到电脑自带摄像头。
# 做法：打开后 20 秒刷新一次列表，35 秒起每 1 秒左右检查，一出现外接摄像头就切过去；没有外接就用电脑自带的。
# 撤销：op('/project1/sc_cam_exec').destroy()
SKIP = ('FaceTime', 'Desk View', 'iPhone', 'iPad', 'OBS', 'Virtual')      # 这些不算外接摄像头：电脑自带、桌面视角、手机连续互通、虚拟摄像头。名字里没有这些词的第一个摄像头 = 外接，优先用；没有外接就继续用电脑自带
p = op('/project1')
ex = p.op('sc_cam_exec') or p.create(executeDAT, 'sc_cam_exec')
ex.text = '''
import time
SKIP = %r
_T0 = None
_RESET = False
_WARN = 0.0
def onFrameEnd(frame):
    # 看门狗：只要当前摄像头不是想要的那个（比如页面刷新后退回电脑自带），而想要的摄像头已在列表里，就切过去。不会重置 MediaPipe（重置会让画面卡住）。
    global _T0, _RESET, _WARN
    if frame %% 60 != 0:
        return
    now = time.time()
    if _T0 is None:
        _T0 = now
        return
    e = now - _T0
    mp = op('/project1/MediaPipe1')
    if mp is None:
        return
    if e > 20 and not _RESET:
        _RESET = True
        mp.par.Reset.pulse()          # 只在刚打开时刷新这一次摄像头列表
        return
    if e < 35:
        return
    names, labels = list(mp.par.Webcam.menuNames), list(mp.par.Webcam.menuLabels)
    hit = [n for n, l in zip(names, labels) if not any(k in l for k in SKIP)]
    if hit:
        if mp.par.Webcam.eval() != hit[0]:
            mp.par.Webcam = hit[0]
            print('sc_cam_exec：已切到外接摄像头', hit[0])
        return
    # 没有外接：用电脑自带的（名字里有 FaceTime / MacBook / Built-in 的；找不到就用第一个不是桌面视角/手机/虚拟的）
    BAD = ('Desk View', 'iPhone', 'iPad', 'OBS', 'Virtual')
    own = [n for n, l in zip(names, labels) if any(k in l for k in ('FaceTime', 'MacBook', 'Built-in'))] or [n for n, l in zip(names, labels) if not any(k in l for k in BAD)]
    if own and mp.par.Webcam.eval() != own[0]:
        mp.par.Webcam = own[0]
        print('sc_cam_exec：没有外接摄像头，已切到电脑自带', own[0])
    return
''' % (SKIP,)
ex.par.active = True
ex.par.framestart = False
ex.par.frameend = True
ex.nodeX, ex.nodeY = 1900, -3900
print('OK：sc_cam_exec 已装好。以后每次打开工程，约 35 秒后自动切到外接摄像头。')
