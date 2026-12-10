"""
Lucy 隐藏层游乐场：在浏览器里拖滑块，看脸怎么变（扩散模型，每张约 2 秒 @20 步）。
启动（在 ai-thesis/code 目录）：  python lucy_playground.py
浏览器打开  http://127.0.0.1:8766        关掉：终端按 ctrl+c
只在你自己的电脑上运行（127.0.0.1）。
"""
import io
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import lucy_core

PORT = 8766
FAV = "/Users/shanzeyang/Desktop/I can Here You/ai-thesis/outputs_lucy/favorites"
LOCK = threading.Lock()
PAGE = r'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lucy 隐藏层游乐场</title>
<style>
body{margin:0;background:#141414;color:#eee;font-family:system-ui,-apple-system,"PingFang SC",sans-serif;font-size:14px}
.wrap{display:flex;gap:24px;flex-wrap:wrap;padding:20px;max-width:1000px;margin:0 auto}
img{width:512px;height:512px;max-width:90vw;max-height:90vw;background:#222;border-radius:6px;image-rendering:auto}
.ctl{flex:1 1 320px;min-width:300px}
h1{font-size:16px;margin:0 0 12px}
.row{margin:12px 0}.lab{font-size:12px;opacity:.75;margin-bottom:4px}.big{font-size:20px;font-weight:600}
input[type=range]{width:100%}
input[type=number]{width:80px;background:#222;color:#eee;border:1px solid #555;border-radius:6px;padding:4px 6px}
select{background:#222;color:#eee;border:1px solid #555;border-radius:6px;padding:4px 6px}
button{font:inherit;background:#2d2d2d;color:#eee;border:1px solid #666;border-radius:8px;padding:5px 10px;cursor:pointer;margin:2px 2px 2px 0}
button:hover{background:#3a3a3a}button.on{background:#378add;border-color:#378add;color:#fff}
.hint{font-size:12px;opacity:.65;line-height:1.7}.st{display:flex;gap:4px;flex-wrap:wrap}#msg{font-size:12px;color:#8bd;min-height:18px}
</style></head><body><div class="wrap">
<div><img id="im" alt="face"><div id="msg"></div></div>
<div class="ctl">
<h1>Lucy 隐藏层游乐场（扩散模型）</h1>
<div class="row"><div class="lab">① 哪张脸（种子）</div><input type="number" id="seed" value="1"> <button id="rnd">🎲 换一张</button>
 &nbsp; 擦雾步数 <select id="steps"><option value="10">10（最快，约 1 秒）</option><option value="20" selected>20（约 2 秒）</option><option value="50">50（最细，约 4 秒）</option></select></div>
<div class="row"><div class="lab">② 改哪一层（D=编码器 越往右越细→MID 最中间→U=解码器 越往右越细）</div><div class="st" id="layers"></div></div>
<div class="row"><div class="lab">③ 改哪个通道：<span class="big" id="chv">0</span> / <span id="chmax">256</span></div>
 <input type="range" id="ch" min="0" max="255" value="0">
 <div><button id="chm10">−10</button><button id="chm1">◀ −1</button><button id="chp1">+1 ▶</button><button id="chp10">+10</button><button id="chr">随机通道</button></div></div>
<div class="row"><div class="lab">④ 力度（倍数，<b>对数刻度</b>：左边细、右边粗；这个模型要到约 60–150 才开始大变）：<span class="big" id="fv">0</span></div>
 <input type="range" id="f" min="0" max="100" step="1" value="0"></div>
<div class="row"><div class="lab">⑤ 在擦雾的哪一段里改（0% = 刚开始的一团雾，100% = 快擦完）：<span id="tv">0–100%</span></div>
 开始 <input type="range" id="t0" min="0" max="100" value="0" style="width:45%"> 结束 <input type="range" id="t1" min="0" max="100" value="100" style="width:45%"></div>
<div class="row"><div class="lab">⑥ 怎么加 &nbsp; ⑦ 加在哪一块</div>
 <select id="mode"><option value="even">均匀加</option><option value="random">加随机</option></select>
 <select id="region"><option value="full">整张图</option><option value="center">中间</option><option value="top">上半</option><option value="bottom">下半</option><option value="left">左半</option><option value="right">右半</option><option value="eyes">眼睛附近</option><option value="mouth">嘴巴附近</option></select></div>
<div class="row"><button id="zero">还原（力度 0）</button><button id="save">💾 保存这张</button></div>
<div class="hint">键盘：← → 换通道（Shift 跳 10）；↑ ↓ 调力度；R 随机通道；S 保存。每次拖完滑块约等 0.4 秒才开始画。<br>
保存在 ai-thesis/outputs_lucy/favorites/，文件名带全部设置。</div>
</div></div>
<script>
var NAMES=["D0","D1","D2","D3","D4","MID","U0","U1","U2","U3","U4"],INFO={},cur="D3",timer=null;
function $(i){return document.getElementById(i);}
function fval(){var s=parseInt($('f').value);return s==0?0:Math.round(Math.pow(10,s/100*3.1)*10)/10;}   // 0..~1260 对数
function build(){var h='';NAMES.forEach(function(n){var i=INFO[n]||{};h+='<button data-n="'+n+'" class="'+(n==cur?'on':'')+'">'+n+'<span style="opacity:.6;font-size:11px"> '+(i.res?i.res+'²':'')+'</span></button>';});$('layers').innerHTML=h;
 var bs=$('layers').querySelectorAll('button');for(var k=0;k<bs.length;k++)bs[k].onclick=function(){cur=this.getAttribute('data-n');setLayer();};}
function setLayer(){build();var c=(INFO[cur]||{channels:256}).channels;$('ch').max=c-1;$('chmax').textContent=c;if(parseInt($('ch').value)>=c)$('ch').value=c-1;sync();}
function q(){return 'seed='+$('seed').value+'&layer='+cur+'&channel='+$('ch').value+'&factor='+fval()+'&mode='+$('mode').value+'&region='+$('region').value+'&t0='+($('t0').value/100)+'&t1='+($('t1').value/100)+'&steps='+$('steps').value;}
function sync(){$('chv').textContent=$('ch').value;$('fv').textContent=fval();$('tv').textContent=$('t0').value+'–'+$('t1').value+'%';clearTimeout(timer);timer=setTimeout(draw,400);}
function draw(){var t=Date.now();$('msg').textContent='正在画…';var im=$('im');im.onload=function(){$('msg').textContent=cur+' 通道 '+$('ch').value+'，力度 '+fval()+'，时间段 '+$('t0').value+'–'+$('t1').value+'%，种子 '+$('seed').value+'  （'+((Date.now()-t)/1000).toFixed(1)+' 秒）';};im.src='/render?'+q()+'&t='+t;}
function setCh(v){var m=parseInt($('ch').max);v=Math.max(0,Math.min(m,v));$('ch').value=v;sync();}
['ch','f','t0','t1'].forEach(function(i){$(i).oninput=sync;});['seed','mode','region','steps'].forEach(function(i){$(i).onchange=sync;});
$('rnd').onclick=function(){$('seed').value=Math.floor(Math.random()*100000);sync();};
$('chm1').onclick=function(){setCh(parseInt($('ch').value)-1);};$('chp1').onclick=function(){setCh(parseInt($('ch').value)+1);};
$('chm10').onclick=function(){setCh(parseInt($('ch').value)-10);};$('chp10').onclick=function(){setCh(parseInt($('ch').value)+10);};
$('chr').onclick=function(){setCh(Math.floor(Math.random()*(parseInt($('ch').max)+1)));};
$('zero').onclick=function(){$('f').value=0;sync();};
function save(){fetch('/save?'+q()).then(function(r){return r.json();}).then(function(j){$('msg').textContent='已保存：'+j.file;});}
$('save').onclick=save;
document.addEventListener('keydown',function(e){if(e.target.tagName=='INPUT'&&e.target.type=='number')return;if(e.target.tagName=='SELECT')return;var d=e.shiftKey?10:1;
 if(e.key=='ArrowLeft'){setCh(parseInt($('ch').value)-d);e.preventDefault();}else if(e.key=='ArrowRight'){setCh(parseInt($('ch').value)+d);e.preventDefault();}
 else if(e.key=='ArrowUp'){$('f').value=Math.min(100,parseInt($('f').value)+(e.shiftKey?5:1));sync();e.preventDefault();}else if(e.key=='ArrowDown'){$('f').value=Math.max(0,parseInt($('f').value)-(e.shiftKey?5:1));sync();e.preventDefault();}
 else if(e.key=='r'||e.key=='R'){setCh(Math.floor(Math.random()*(parseInt($('ch').max)+1)));}else if(e.key=='s'||e.key=='S'){save();}});
fetch('/info').then(function(r){return r.json();}).then(function(j){INFO=j;setLayer();});
</script></body></html>'''


def parse(qs):
    g = lambda k, d: qs.get(k, [d])[0]
    seed = int(g("seed", "1"))
    layer = g("layer", "D3")
    steps = int(g("steps", "20"))
    ch = min(int(g("channel", "0")), lucy_core.layer_info(layer)["channels"] - 1)
    e = {"channel": ch, "factor": float(g("factor", "0")), "mode": g("mode", "even"), "region": g("region", "full"),
         "t0": float(g("t0", "0")), "t1": float(g("t1", "1"))}
    return seed, layer, steps, ch, {layer: e}, e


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
            elif u.path == "/info":
                self.send(200, "application/json", json.dumps({n: lucy_core.layer_info(n) for n in lucy_core.LAYER_NAMES}).encode())
            elif u.path == "/render":
                seed, layer, steps, ch, edits, e = parse(qs)
                with LOCK:
                    im = lucy_core.sample(seed, edits, steps, 128)
                buf = io.BytesIO(); im.save(buf, "PNG")
                self.send(200, "image/png", buf.getvalue())
            elif u.path == "/save":
                seed, layer, steps, ch, edits, e = parse(qs)
                with LOCK:
                    im = lucy_core.sample(seed, edits, steps, 128)
                os.makedirs(FAV, exist_ok=True)
                name = f"seed{seed}_{layer}_ch{ch}_f{e['factor']:g}_t{e['t0']:g}-{e['t1']:g}_{e['mode']}_{e['region']}_steps{steps}.png"
                im.resize((512, 512), 3).save(os.path.join(FAV, name))
                self.send(200, "application/json", json.dumps({"file": name}).encode())
            else:
                self.send(404, "text/plain", b"not found")
        except Exception as ex:
            self.send(500, "text/plain", repr(ex).encode())


if __name__ == "__main__":
    print("加载 Lucy …")
    lucy_core.load()
    srv = HTTPServer(("127.0.0.1", PORT), H)
    print(f"\n已就绪。请在浏览器打开:  http://127.0.0.1:{PORT}\n（关掉：在这个窗口按 ctrl+c）\n")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已退出。")
