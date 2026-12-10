"""
目光模拟器：不用 TD，也不用 MediaPipe，先在浏览器里用鼠标当"目光"，调手感。

  鼠标放在脸上 = 盯着那里看；看得越久，那一块的隐藏层变化越大；鼠标移开 = 目光移开，慢慢退。
  按 N = 换新脸（以后换成声音触发）；按 R = 累积清零；按 H = 显示/隐藏"注意力累积图"。

启动（在 ai-thesis/code 目录，一条命令同时启动模型和网页）：
  python gaze_sim.py
  python gaze_sim.py --model gan --layer 3 --channel 408 --fmax 49 --size 256     # 用 GAN（快很多）
  python gaze_sim.py --fmax 80 --rise 4 --decay 12 --sigma 0.1 --steps 10          # 调手感
然后浏览器打开  http://127.0.0.1:8767        关掉：终端 ctrl+c
"""
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = "/Users/shanzeyang/Desktop/I can Here You/ai-thesis/td_live/gaze_bridge"
PORT = 8767
LOCK = threading.Lock()
S = {"x": 0.5, "y": 0.5, "on": 0, "new": 0, "reset": 0}


def write_params():
    tmp = os.path.join(DIR, "params.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"gaze": {"x": S["x"], "y": S["y"], "on": S["on"]}, "new_face": S["new"], "reset": S["reset"]}, f)
    os.replace(tmp, os.path.join(DIR, "params.json"))


PAGE = r"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>目光模拟器</title>
<style>
body{margin:0;background:#141414;color:#eee;font-family:system-ui,-apple-system,"PingFang SC",sans-serif;font-size:14px}
.wrap{max-width:560px;margin:0 auto;padding:16px}
#box{position:relative;width:512px;height:512px;max-width:92vw;max-height:92vw;background:#222;border-radius:6px;overflow:hidden;cursor:crosshair;user-select:none}
#box img{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none}
#heat{mix-blend-mode:screen;opacity:.55}
#dot{position:absolute;width:18px;height:18px;margin:-9px 0 0 -9px;border:2px solid #fff;border-radius:50%;pointer-events:none;display:none;box-shadow:0 0 6px #000}
h1{font-size:16px;margin:0 0 10px}
.hint{font-size:12px;opacity:.7;line-height:1.7;margin-top:10px}
#st{font-size:12px;color:#8bd;margin-top:6px;min-height:18px}
button{font:inherit;background:#2d2d2d;color:#eee;border:1px solid #666;border-radius:8px;padding:5px 10px;cursor:pointer;margin:6px 4px 0 0}
</style></head><body><div class="wrap">
<h1>目光模拟器：鼠标放在脸上 = 盯着看</h1>
<div id="box"><img id="face"><img id="heat"><div id="dot"></div></div>
<div id="st"></div>
<div><button id="bn">N 换新脸</button><button id="br">R 累积清零</button><button id="bh">H 显示/隐藏累积图</button></div>
<div class="hint">盯着一个地方别动，几秒后那一块的隐藏层就会明显变化；移开目光，会慢慢退回去。<br>
（累积图 = "人的注意力热图"，亮的地方就是你看得久的地方。）</div>
</div>
<script>
var box=document.getElementById('box'),dot=document.getElementById('dot'),faceEl=document.getElementById('face'),heatEl=document.getElementById('heat');
var last=0,heatOn=true;
function $(i){return document.getElementById(i);}
function send(x,y,on){fetch('/gaze?x='+x.toFixed(3)+'&y='+y.toFixed(3)+'&on='+on).catch(function(){});}
box.addEventListener('mousemove',function(e){var r=box.getBoundingClientRect();var x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height;
 dot.style.left=(x*100)+'%';dot.style.top=(y*100)+'%';dot.style.display='block';var t=Date.now();if(t-last>80){last=t;send(x,y,1);}});
box.addEventListener('mouseleave',function(){dot.style.display='none';send(0.5,0.5,0);});
function act(p){fetch(p).catch(function(){});}
$('bn').onclick=function(){act('/new');};$('br').onclick=function(){act('/reset');};$('bh').onclick=function(){heatOn=!heatOn;heatEl.style.display=heatOn?'block':'none';};
document.addEventListener('keydown',function(e){var k=e.key.toLowerCase();if(k=='n')act('/new');else if(k=='r')act('/reset');else if(k=='h'){heatOn=!heatOn;heatEl.style.display=heatOn?'block':'none';}});
function swap(el,url){var im=new Image();im.onload=function(){el.src=url;};im.src=url;}
setInterval(function(){var t=Date.now();swap(faceEl,'/out.png?t='+t);swap(heatEl,'/heat.png?t='+t);
 fetch('/status').then(function(r){return r.json();}).then(function(j){$('st').textContent='种子 '+j.seed+'   累积最大 '+j.dwell_max+'   上一次重画 '+j.render_sec+' 秒';}).catch(function(){});},400);
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path == "/":
                self.send(200, "text/html; charset=utf-8", PAGE.encode("utf-8"))
            elif u.path == "/gaze":
                with LOCK:
                    S["x"] = float(q.get("x", ["0.5"])[0]); S["y"] = float(q.get("y", ["0.5"])[0]); S["on"] = int(q.get("on", ["0"])[0])
                    write_params()
                self.send(200, "text/plain", b"ok")
            elif u.path in ("/new", "/reset"):
                with LOCK:
                    S["new" if u.path == "/new" else "reset"] += 1
                    write_params()
                self.send(200, "text/plain", b"ok")
            elif u.path in ("/out.png", "/heat.png"):
                with open(os.path.join(DIR, u.path[1:]), "rb") as f:
                    self.send(200, "image/png", f.read())
            elif u.path == "/status":
                try:
                    body = open(os.path.join(DIR, "status.json"), "rb").read()
                except OSError:
                    body = b'{"seed":"-","dwell_max":0,"render_sec":0}'
                self.send(200, "application/json", body)
            else:
                self.send(404, "text/plain", b"not found")
        except Exception as ex:
            self.send(500, "text/plain", repr(ex).encode())


if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    write_params()
    proc = None
    if "--no-bridge" in sys.argv:
        sys.argv.remove("--no-bridge")
    else:
        proc = subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "gaze_bridge.py")] + sys.argv[1:])
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    print(f"\n网页已就绪（模型加载要几秒）。浏览器打开:  http://127.0.0.1:{PORT}\n关掉：在这个窗口按 ctrl+c\n")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if proc:
            proc.terminate()
        print("\n已退出。")
