"""Dependency-free local web console for the RadeonHome task preview.

Run ``python -m radeon_home.dashboard`` and open http://127.0.0.1:8080.
It is intentionally local only and never sends task text to a third party.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from . import live_runner
from .language import DEFAULT_INSTRUCTION
from .local_llm import local_qwen_status
from .orchestrator import preview_task
from .semantic_world import observe_room


DASHBOARD_INSTRUCTION = "把垃圾扔进垃圾桶"


PAGE = """<!doctype html><html lang='zh-CN'><meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<title>RadeonHome Control Center</title>
<style>body{font:15px system-ui;margin:0;background:#09111f;color:#e8eef8}header{padding:18px 6%;background:#101c31}main{max-width:1180px;margin:24px auto;padding:0 16px;display:grid;grid-template-columns:1.1fr .9fr;gap:18px}.card{background:#101c31;border:1px solid #243753;border-radius:12px;padding:18px}textarea{width:100%;box-sizing:border-box;height:84px;background:#07101d;color:white;border:1px solid #355070;border-radius:8px;padding:10px}button{background:#ec7a2d;border:0;border-radius:8px;padding:10px 16px;font-weight:700;margin-top:10px}button.secondary{background:#2f70c9;margin-left:8px}canvas,video{width:100%;background:#07101d;border-radius:10px}pre{white-space:pre-wrap;max-height:420px;overflow:auto;color:#b8ccdf}.tag{color:#7fdbca;font-weight:700}small{color:#9cb1c9}.media{display:grid;grid-template-columns:1fr 1fr;gap:8px}.media img{width:100%;border-radius:8px}@media(max-width:760px){main{grid-template-columns:1fr}.media{grid-template-columns:1fr}}</style>
<header><b>AMD RadeonHome</b> · Mobile Franka Control Center <small>Genesis / ROCm</small></header>
<main><section class='card'><h2>自然语言任务 / Task</h2><textarea id='instruction'></textarea><br><button onclick='plan()'>生成闭环计划 / Plan task</button><button class='secondary' onclick='execute()'>真实 Genesis 执行 / Run physical experiment</button><p><small>本地 Qwen 只解释任务；真实执行会在 Radeon GPU 上生成 RGB、深度、接触结果和视频。一次仅运行一个实验。</small></p><canvas id='map' width='640' height='640'></canvas></section><section class='card'><h2>系统状态 <span class='tag' id='status'>READY</span></h2><pre id='out'>Loading semantic map…</pre><div id='media'></div></section></main>
<script>const out=document.getElementById('out'),input=document.getElementById('instruction');input.value=__DEFAULT_INSTRUCTION__;
function draw(s,routes=[]){const c=document.getElementById('map'),x=c.getContext('2d'),g=s.grid,sc=c.width/g.width;x.clearRect(0,0,c.width,c.height);x.strokeStyle='#1b2e48';for(let i=0;i<=g.width;i++){x.beginPath();x.moveTo(i*sc,0);x.lineTo(i*sc,c.height);x.stroke()}x.fillStyle='#58677a';s.occupied_cells.forEach(a=>x.fillRect(a[0]*sc,c.height-(a[1]+1)*sc,sc,sc));x.fillStyle='#7fdbca';Object.entries(s.semantic_docks).forEach(([n,a])=>{let px=(a[0]-g.origin_xy_m[0])/g.resolution_m,py=(a[1]-g.origin_xy_m[1])/g.resolution_m;x.fillRect(px*sc-4,c.height-py*sc-4,8,8);x.fillText(n,px*sc+6,c.height-py*sc)});x.strokeStyle='#ec7a2d';x.lineWidth=3;routes.forEach(r=>{let p=r.pickup_path.concat(r.delivery_path);x.beginPath();p.forEach((a,i)=>{let px=(a[0]+.5)*sc,py=c.height-(a[1]+.5)*sc;i?x.lineTo(px,py):x.moveTo(px,py)});x.stroke()});}
async function plan(){document.getElementById('status').textContent='PLANNING';let q=await fetch('/api/preview',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({instruction:input.value,use_local_llm:true})});let d=await q.json();if(!q.ok){out.textContent=d.error;return}draw(d.observation,d.routes);out.textContent=JSON.stringify({language_backend:d.language_backend,mode:d.mode,disclosure:d.disclosure,events:d.events,routes:d.routes},null,2);document.getElementById('status').textContent='PREVIEW READY'}
let activeRun=null;async function execute(){document.getElementById('media').innerHTML='';document.getElementById('status').textContent='GENESIS RUNNING';let q=await fetch('/api/execute',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({instruction:input.value})}),d=await q.json();if(!q.ok){out.textContent=d.error;document.getElementById('status').textContent='READY';return}activeRun=d.run_id;out.textContent=JSON.stringify(d,null,2);pollRun()}async function pollRun(){if(!activeRun)return;let q=await fetch('/api/runs/'+activeRun),d=await q.json();out.textContent=JSON.stringify(d,null,2);document.getElementById('status').textContent=d.status.toUpperCase();if(d.status==='running'){let media=document.getElementById('media'),stamp=Date.now(),rgb=d.live_rgb_url?'<img alt="live Genesis RGB" src="'+d.live_rgb_url+'?t='+stamp+'">':'<p>Genesis 正在初始化相机…</p>',depth=d.live_depth_url?'<img alt="live Genesis depth" src="'+d.live_depth_url+'?t='+stamp+'">':'';media.innerHTML='<h3>实时 Genesis 画面 / Live simulator</h3><div class="media">'+rgb+depth+'</div><small>阶段：'+(d.live_status.latest_event||'initializing')+'；控制步：'+(d.live_status.control_steps||0)+'</small>';setTimeout(pollRun,1000);return}if(d.status==='completed'){let a=d.artifacts,imgs=(a.rgb_key_frame_urls||[]).slice(-2).map(x=>'<img alt="RGB" src="'+x+'">').join('')+(a.depth_key_frame_urls||[]).slice(-2).map(x=>'<img alt="depth" src="'+x+'">').join('');document.getElementById('media').innerHTML='<h3>真实实验视频 / Physical run</h3><video controls src="'+a.video_url+'"></video><div class="media">'+imgs+'</div>'}}
Promise.all([fetch('/api/scene').then(x=>x.json()),fetch('/api/llm-status').then(x=>x.json())]).then(([s,l])=>{draw(s);out.textContent='语义地图已加载。Local Qwen: '+(l.available?'ONLINE':'OFFLINE (deterministic fallback)')});</script></html>""".replace(
    "__DEFAULT_INSTRUCTION__", json.dumps(DASHBOARD_INSTRUCTION)
)


class Handler(BaseHTTPRequestHandler):
    def _json(self, status: int, value: dict) -> None:
        body = json.dumps(value, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/":
            body = PAGE.encode()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/scene":
            self._json(HTTPStatus.OK, observe_room())
        elif path == "/api/llm-status":
            self._json(HTTPStatus.OK, local_qwen_status())
        elif path.startswith("/api/runs/"):
            try:
                self._json(HTTPStatus.OK, live_runner.describe_run(path.rsplit("/", 1)[-1]))
            except KeyError:
                self._json(HTTPStatus.NOT_FOUND, {"error": "unknown run"})
        elif path.startswith("/runs/"):
            parts = path.split("/")
            if len(parts) != 4:
                self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})
                return
            try:
                artifact = live_runner.resolve_artifact(parts[2], parts[3])
            except (KeyError, FileNotFoundError):
                self._json(HTTPStatus.NOT_FOUND, {"error": "artifact not found"})
                return
            body = artifact.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mimetypes.guess_type(artifact.name)[0] or "application/octet-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/execute":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length))
                self._json(
                    HTTPStatus.ACCEPTED,
                    live_runner.start_physical_run(instruction=payload["instruction"]),
                )
            except (RuntimeError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
                self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        if path != "/api/preview":
            self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length))
            self._json(
                HTTPStatus.OK,
                preview_task(
                    payload["instruction"],
                    use_local_llm=bool(payload.get("use_local_llm", False)),
                ),
            )
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})

    def log_message(self, _format: str, *_args) -> None:
        return


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local RadeonHome dashboard")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"RadeonHome dashboard: http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
