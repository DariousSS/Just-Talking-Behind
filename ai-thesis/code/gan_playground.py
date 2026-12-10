"""
GAN 隐藏层游乐场：在浏览器里拖滑块，实时看脸怎么变。

启动（在 ai-thesis/code 目录）：
  python gan_playground.py
然后在浏览器打开  http://127.0.0.1:8765
关掉：在终端按 ctrl+c

只在你自己的电脑上运行（127.0.0.1），别人访问不到。
"""
import io
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import gan_core

PORT = 8765
FAV = "/Users/shanzeyang/Desktop/I can Here You/ai-thesis/outputs_gan/favorites"
LOCK = threading.Lock()

PAGE = r"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GAN 隐藏层游乐场</title>
<style>
body{margin:0;background:#141414;color:#eee;font-family:system-ui,-apple-system,"PingFang SC",sans-serif;font-size:14px}
.wrap{display:flex;gap:24px;flex-wrap:wrap;padding:20px;max-width:1000px;margin:0 auto}
.img{flex:0 0 auto}
img{width:512px;height:512px;max-width:90vw;max-height:90vw;background:#222;border-radius:6px;image-rendering:auto}
.ctl{flex:1 1 320px;min-width:300px}
h1{font-size:16px;margin:0 0 12px}
.row{margin:12px 0}
.lab{font-size:12px;opacity:.75;margin-bottom:4px}
.big{font-size:20px;font-weight:600}
input[type=range]{width:100%}
input[type=number]{width:80px;background:#222;color:#eee;border:1px solid #555;border-radius:6px;padding:4px 6px}
select{background:#222;color:#eee;border:1px solid #555;border-radius:6px;padding:4px 6px}
button{font:inherit;background:#2d2d2d;color:#eee;border:1px solid #666;border-radius:8px;padding:5px 10px;cursor:pointer;margin:2px 2px 2px 0}
button:hover{background:#3a3a3a}
button.on{background:#378add;border-color:#378add;color:#fff}
.hint{font-size:12px;opacity:.65;line-height:1.7}
.st{display:flex;gap:4px;flex-wrap:wrap}
#msg{font-size:12px;color:#8bd;min-height:18px}
</style></head><body><div class="wrap">
<div class="img"><img id="im" alt="face"><div id="msg"></div></div>
<div class="ctl">
<h1>GAN 隐藏层游乐场</h1>
<div class="row"><div class="lab">① 哪张脸（种子）</div>
 <input type="number" id="seed" value="1"> <button id="rnd">🎲 换一张</button></div>
<div class="row"><div class="lab">② 改哪一层（越靠左越管大形状，越靠右越管颜色和纹理）</div><div class="st" id="stages"></div></div>
<div class="row"><div class="lab">③ 改哪个小工人（通道）：<span class="big" id="chv">0</span> / <span id="chmax">512</span></div>
 <input type="range" id="ch" min="0" max="511" value="0">
 <div><button id="chm10">−10</button><button id="chm1">◀ −1</button><button id="chp1">+1 ▶</button><button id="chp10">+10</button><button id="chr">随机通道</button></div></div>
<div class="row"><div class="lab">④ 让它多大声（力度）：<span class="big" id="fv">0</span></div>
 <input type="range" id="f" min="0" max="60" step="1" value="16"></div>
<div class="row"><div class="lab">⑤ 怎么加 &nbsp;&nbsp; ⑥ 加在哪一块</div>
 <select id="mode"><option value="even">均匀加</option><option value="random">加随机（纹理感）</option></select>
 <select id="region"><option value="full">整张图</option><option value="center">中间</option><option value="top">上半</option><option value="bottom">下半</option><option value="left">左半</option><option value="right">右半</option><option value="eyes">眼睛附近</option><option value="mouth">嘴巴附近</option></select></div>
<div class="row"><button id="zero">还原（力度 0）</button><button id="save">💾 保存这张</button></div>
<div class="hint">键盘：← → 换通道（Shift 一次跳 10）；↑ ↓ 调力度；R 随机通道；S 保存。<br>
保存的图在 ai-thesis/outputs_gan/favorites/，文件名里带着所有设置。<br>
"眼睛附近""嘴巴附近"是按脸的常见位置估的，不一定准。</div>
</div></div>
<script>
var STAGES=["4×4","8×8","16×16","32×32","64×64","128×128","256×256"];
var NCH=[512,512,512,512,256,128,64];
var st=3, timer=null;
function $(i){return document.getElementById(i);}
function build(){var h='';for(var i=0;i<7;i++)h+='<button data-i="'+i+'" class="'+(i==st?'on':'')+'">'+STAGES[i]+'</button>';$('stages').innerHTML=h;
 var bs=$('stages').querySelectorAll('button');for(var k=0;k<bs.length;k++)bs[k].onclick=function(){st=parseInt(this.getAttribute('data-i'));setStage();};}
function setStage(){build();$('ch').max=NCH[st]-1;$('chmax').textContent=NCH[st];if(parseInt($('ch').value)>=NCH[st])$('ch').value=NCH[st]-1;sync();}
function q(){return 'seed='+$('seed').value+'&stage='+st+'&channel='+$('ch').value+'&factor='+$('f').value+'&mode='+$('mode').value+'&region='+$('region').value;}
function sync(){$('chv').textContent=$('ch').value;$('fv').textContent=$('f').value;clearTimeout(timer);timer=setTimeout(draw,60);}
function draw(){var t=Date.now();$('msg').textContent='正在画…';var im=$('im');im.onload=function(){$('msg').textContent='第 '+STAGES[st]+' 层，通道 '+$('ch').value+'，力度 '+$('f').value+'，种子 '+$('seed').value+'  （'+(Date.now()-t)+' 毫秒）';};im.src='/render?'+q()+'&t='+t;}
function setCh(v){var m=NCH[st]-1;v=Math.max(0,Math.min(m,v));$('ch').value=v;sync();}
$('ch').oninput=sync;$('f').oninput=sync;$('seed').onchange=sync;$('mode').onchange=sync;$('region').onchange=sync;
$('rnd').onclick=function(){$('seed').value=Math.floor(Math.random()*100000);sync();};
$('chm1').onclick=function(){setCh(parseInt($('ch').value)-1);};$('chp1').onclick=function(){setCh(parseInt($('ch').value)+1);};
$('chm10').onclick=function(){setCh(parseInt($('ch').value)-10);};$('chp10').onclick=function(){setCh(parseInt($('ch').value)+10);};
$('chr').onclick=function(){setCh(Math.floor(Math.random()*NCH[st]));};
$('zero').onclick=function(){$('f').value=0;sync();};
function save(){fetch('/save?'+q()).then(function(r){return r.json();}).then(function(j){$('msg').textContent='已保存：'+j.file;});}
$('save').onclick=save;
document.addEventListener('keydown',function(e){if(e.target.tagName=='INPUT'&&e.target.type=='number')return;if(e.target.tagName=='SELECT')return;
 var d=e.shiftKey?10:1;
 if(e.key=='ArrowLeft'){setCh(parseInt($('ch').value)-d);e.preventDefault();}
 else if(e.key=='ArrowRight'){setCh(parseInt($('ch').value)+d);e.preventDefault();}
 else if(e.key=='ArrowUp'){$('f').value=Math.min(60,parseInt($('f').value)+(e.shiftKey?5:1));sync();e.preventDefault();}
 else if(e.key=='ArrowDown'){$('f').value=Math.max(0,parseInt($('f').value)-(e.shiftKey?5:1));sync();e.preventDefault();}
 else if(e.key=='r'||e.key=='R'){setCh(Math.floor(Math.random()*NCH[st]));}
 else if(e.key=='s'||e.key=='S'){save();}});
setStage();
</script></body></html>"""


def parse(qs):
    g = lambda k, d: qs.get(k, [d])[0]
    seed = int(g("seed", "1"))
    stage = int(g("stage", "3"))
    ch = min(int(g("channel", "0")), gan_core.n_channels(stage) - 1)
    edits = {stage: {"channel": ch, "factor": float(g("factor", "0")), "mode": g("mode", "even"), "region": g("region", "full")}}
    return seed, stage, ch, edits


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
        qs = parse_qs(u.query)
        try:
            if u.path == "/":
                self.send(200, "text/html; charset=utf-8", PAGE.encode("utf-8"))
            elif u.path == "/render":
                seed, stage, ch, edits = parse(qs)
                with LOCK:
                    im = gan_core.render(seed, edits, 256)
                buf = io.BytesIO(); im.save(buf, "PNG")
                self.send(200, "image/png", buf.getvalue())
            elif u.path == "/save":
                seed, stage, ch, edits = parse(qs)
                e = edits[stage]
                with LOCK:
                    im = gan_core.render(seed, edits, 256)
                os.makedirs(FAV, exist_ok=True)
                name = f"seed{seed}_stage{stage}_ch{ch}_f{e['factor']:g}_{e['mode']}_{e['region']}.png"
                im.resize((512, 512)).save(os.path.join(FAV, name))
                self.send(200, "application/json", json.dumps({"file": name}).encode())
            else:
                self.send(404, "text/plain", b"not found")
        except Exception as ex:
            self.send(500, "text/plain", repr(ex).encode())


if __name__ == "__main__":
    print("加载 PGAN …")
    gan_core.load()
    gan_core.render(1, {}, 256)       # 预热
    srv = HTTPServer(("127.0.0.1", PORT), H)
    print(f"\n已就绪。请在浏览器打开:  http://127.0.0.1:{PORT}\n（关掉：在这个窗口按 ctrl+c）\n")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已退出。")
