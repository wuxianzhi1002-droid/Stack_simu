"""Chromium acceptance test for the direct page and an opaque srcdoc iframe."""
from __future__ import annotations

import argparse
import contextlib
import html
import json
import os
import subprocess
import tempfile
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
import websocket
from scipy.special import j1

from build_interactive import HTML, payload


@contextlib.contextmanager
def serving():
    document = HTML.read_text(encoding="utf-8")
    frame = (
        '<!doctype html><meta charset="utf-8"><style>body{margin:0}iframe{display:block;'
        'width:100%;height:100vh;border:0}</style><iframe sandbox="allow-scripts" '
        f'srcdoc="{html.escape(document, quote=True)}"></iframe>'
    )
    pages = {"/app": document, "/opaque": frame}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path in pages:
                content = pages[self.path].encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            else:
                self.send_response(204)
                self.end_headers()

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


class DevTools:
    def __init__(self, url):
        self.sock = websocket.create_connection(url, suppress_origin=True, timeout=15)
        self.index = 0
        self.events = []
        self.contexts = {}

    def send(self, name, params=None, session=None):
        self.index += 1
        message = {"id": self.index, "method": name, "params": params or {}}
        if session:
            message["sessionId"] = session
        self.sock.send(json.dumps(message))
        while True:
            response = json.loads(self.sock.recv())
            if response.get("id") == self.index:
                if "error" in response:
                    raise RuntimeError(f"{name}: {response['error']}")
                return response["result"]
            self.events.append(response)
            event = response.get("method")
            if event == "Runtime.executionContextCreated":
                ctx = response["params"]["context"]
                if ctx.get("auxData", {}).get("isDefault"):
                    self.contexts[(response.get("sessionId"), ctx["id"])] = ctx
            elif event == "Runtime.executionContextDestroyed":
                self.contexts.pop((response.get("sessionId"), response["params"]["executionContextId"]), None)
            elif event == "Runtime.executionContextsCleared":
                current_session = response.get("sessionId")
                self.contexts = {key: ctx for key, ctx in self.contexts.items() if key[0] != current_session}

    def eval(self, expression, env=None):
        params = {"expression": expression, "returnByValue": True, "awaitPromise": True}
        if env:
            session, ctx = env
            params["contextId"] = ctx
        else:
            session = None
        result = self.send("Runtime.evaluate", params, session)
        if "exceptionDetails" in result:
            raise AssertionError(result["exceptionDetails"])
        return result["result"].get("value")

    def size(self, w, h, dpr):
        self.send("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": dpr,
                                                        "mobile": False})


@contextlib.contextmanager
def chromium(executable, insecure=False):
    # A fresh temporary Chrome profile cannot access the user's normal browser sessions.
    with tempfile.TemporaryDirectory(prefix="c24-browser-", ignore_cleanup_errors=True) as temp:
        args = [str(executable), "--headless=new", "--no-first-run", "--no-default-browser-check",
                "--disable-background-networking", "--remote-debugging-port=0",
                "--use-angle=swiftshader", "--enable-unsafe-swiftshader", f"--user-data-dir={temp}"]
        if insecure:
            args.append("--ignore-certificate-errors")
        proc = subprocess.Popen(args + ["about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            port_file = Path(temp) / "DevToolsActivePort"
            for _ in range(120):
                if port_file.is_file():
                    break
                time.sleep(.1)
            port = port_file.read_text().splitlines()[0]
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as response:
                targets = json.load(response)
            target = next(t for t in targets if t["type"] == "page")
            dev = DevTools(target["webSocketDebuggerUrl"])
            try:
                yield dev
            finally:
                dev.sock.close()
        finally:
            proc.terminate()
            proc.wait(timeout=10)


READY = """document.readyState==='complete' && !!document.querySelector('#viewport canvas') &&
document.querySelector('#phase-rows').rows.length===5 && document.querySelector('#canvas-a').width>300"""


def wait_ready(dev, opaque):
    stop = time.monotonic()+24
    attached = set()
    while time.monotonic() < stop:
        dev.send("Page.getFrameTree")
        for event in dev.events:
            if event.get("method") == "Target.attachedToTarget":
                sid = event["params"]["sessionId"]
                if sid not in attached:
                    attached.add(sid)
                    dev.send("Runtime.enable", session=sid)
                    dev.send("Log.enable", session=sid)
        origin_check = "location.href==='about:srcdoc' && self.origin==='null'" if opaque else "location.protocol==='file:'"
        for ctx in list(dev.contexts):
            if dev.eval(f"({origin_check}) && ({READY})", ctx):
                return ctx
        time.sleep(.13)
    details = []
    for ctx in list(dev.contexts):
        details.append(dev.eval("""({href:location.href,origin:self.origin,state:document.readyState,
           failure:document.querySelector('#scene-error')?.textContent,t:typeof THREE})""", ctx))
    raise AssertionError(f"App and WebGL did not become ready. {details} {errors(dev)}")


def errors(dev):
    result = []
    for e in dev.events:
        event = e.get("method")
        p = e.get("params", {})
        if event == "Log.entryAdded" and p["entry"]["level"] == "error":
            result.append(p["entry"]["text"])
        elif event == "Runtime.consoleAPICalled" and p.get("type") in ("error", "assert"):
            result.append(" ".join(str(a.get("value", a.get("description", ""))) for a in p["args"]))
        elif event == "Runtime.exceptionThrown":
            result.append(p["exceptionDetails"].get("exception", {}).get("description", p["exceptionDetails"]["text"]))
    return result


def scipy_expected(state, data):
    wave = state["wave"]
    cam = data["cavity"][wave]
    slope = np.tan(np.deg2rad([state["bx"], state["by"]]))
    lengths = 1000*state["gap"]+1e6*np.asarray(data["roi"]) @ slope
    modes = np.arange(13)
    z = modes*4*np.pi*cam["cosCav"] / wave * data["roiRadius"]*1e6*np.linalg.norm(slope)
    spatial = np.divide(2*j1(z), z, out=np.ones_like(z), where=z != 0)
    opd = 2*np.outer(lengths*cam["cosCav"], modes)-2*state["dz"]*1000
    envelope = np.exp(-np.pi**2/(4*np.log(2))*(data["linewidth"]*opd/wave**2)**2)
    terms = np.asarray(cam["paths"])
    r = np.sum(envelope*np.exp(2j*np.pi*opd/wave)*spatial*(terms[:,0]+1j*terms[:,1]), axis=1)
    return lengths, np.stack([r.real,r.imag],axis=1)


def scenario(dev, ctx, label, widths, data):
    def test(js):
        assert dev.eval(js, ctx), f"{label}: {js}"

    def click(select):
        dev.eval(f"document.querySelector({json.dumps(select)}).click()", ctx)

    def dispatch_slider(key, value):
        dev.eval(f"""(() => {{const e=document.getElementById('{key}');e.value='{value}';
                     e.dispatchEvent(new Event('input',{{bubbles:true}}));}})()""",ctx)

    test("""el('metric-mask').textContent==='96.73%' &&
         el('metric-flux').textContent.includes('2.928') &&
         el('clearances').textContent.includes('0.98000') &&
         el('metric-p95-both').textContent.includes('84.221%/0.258%') &&
         el('metric-p95-both').textContent.includes('0.298%/3.754%')""")
    for view in ("iso","xy","xz","arms","pd"):
        click(f"[data-view={view}]")
        test(f"state.view==='{view}' && document.querySelector('[data-view={view}]').getAttribute('aria-pressed')==='true'")
    test("""new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(
         document.querySelectorAll('.label-3d:not([hidden])').length===5))))""")
    click("#labels")
    test("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(!document.querySelector('.label-3d:not([hidden])')))))")
    click("#labels")
    click("#mounts")
    test("state.mounts===false && !el('mounts').checked")
    click("#mounts")
    click("#focus-clearance")
    test("state.view==='clearance'")
    click("[data-preset=nominal]")
    drag = dev.eval("""(() => {
      const box=el('viewport');box.scrollIntoView({block:'center'});
      const r=box.getBoundingClientRect();return [r.x+r.width*.5,r.y+r.height*.66];
    })()""",ctx)
    settled = "new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(Array.from(" + \
        "document.querySelectorAll('.label-3d:not([hidden])'),n=>[n.style.left,n.style.top])))))"
    initial = dev.eval(settled,ctx)
    x,y = drag
    dev.send("Input.dispatchMouseEvent",{"type":"mousePressed","x":x,"y":y,"button":"left","buttons":1,"clickCount":1})
    dev.send("Input.dispatchMouseEvent",{"type":"mouseMoved","x":x+80,"y":y-30,"button":"left","buttons":1})
    dev.send("Input.dispatchMouseEvent",{"type":"mouseReleased","x":x+80,"y":y-30,"button":"left","buttons":0,"clickCount":1})
    assert initial != dev.eval(settled,ctx), "OrbitControls drag did not change the projection"
    for wave in data["wavelengths"]:
        click(f"[data-wave='{wave}']")
        test(f"state.wave==={wave} && el('metric-wave').textContent==='{wave} nm'")
    click("[data-preset=nominal]")
    click("#tab-b")
    test("state.tab==='b' && !el('panel-b').hidden && el('phase-rows').rows.length===5")
    values = {"gap":123.4,"bx":.02,"by":-.02,"dz":5,"step":3}
    for key,value in values.items():
        dispatch_slider(key,value)
        test(f"state.{key}==={value}")
    test("live.pztOpd===399 && live.rows[1].lengthNm<live.rows[0].lengthNm && live.rows[4].lengthNm<live.rows[0].lengthNm")
    click("[data-wave='289']")
    snapshot = dev.eval("({state,rows:live.rows})",ctx)
    lengths,demod = scipy_expected(snapshot["state"],data)
    np.testing.assert_allclose([r["lengthNm"] for r in snapshot["rows"]],lengths,atol=1e-8,rtol=0)
    np.testing.assert_allclose([r["demod"] for r in snapshot["rows"]],demod,atol=1e-8,rtol=0)
    click("#tab-a")
    test("""state.tab==='a' && !el('panel-a').hidden &&
         el('canvas-a').getContext('2d').getImageData(el('canvas-a').width/2,el('canvas-a').height/2,1,1).data[3]>0""")
    direct = dev.eval("el('canvas-a').toDataURL()",ctx)
    click("[data-tol=wide]")
    assert dev.eval("el('canvas-a').toDataURL()",ctx) != direct
    click("[data-preset=pzt]")
    test("state.auto && state.tab==='b' && state.motion")
    test("new Promise(r=>{const before=state.step;setTimeout(()=>r(state.step!==before),760)})")
    click("#auto")
    test("!state.auto")
    test("new Promise(r=>{const before=state.step;setTimeout(()=>r(state.step===before),760)})")
    click("[data-preset=tilt]")
    test("state.bx!==0 && state.by!==0 && live.rows[0].lengthNm!==live.rows[1].lengthNm")
    click("[data-preset=sweep]")
    test("state.wave===289")
    test("new Promise(r=>setTimeout(()=>r(state.wave!==289),1100))")
    click("[data-preset=compare]")
    test("state.tol==='fine' && state.view==='pd' && el('metric-p95').textContent.includes('84.221%')")
    test("new Promise(r=>setTimeout(()=>r(state.tol==='wide' && el('metric-p95').textContent.includes('0.298%')),2700))")
    click("[data-preset=nominal]")
    for w,h,dpr in widths:
        dev.size(w,h,dpr)
        tests = f"""new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>{{
          const a=el('canvas-a'), box=el('viewport'), gl=box.querySelector('canvas');
          r(document.documentElement.scrollWidth<=innerWidth+1 &&
            document.querySelector('.wrapper').offsetHeight>=760 &&
            a.width===Math.round(a.clientWidth*Math.min(devicePixelRatio,2.5)) &&
            gl.width===Math.floor(box.clientWidth*Math.min(devicePixelRatio,2.25)) &&
            gl.height>0 && innerWidth==={w});
        }})))"""
        test(tests)
    print(f"{label}: all presets, timers, 5 views, OrbitControls drag, 10 wavelengths, toggles, 5 sliders, 2 rendered canvases, frozen telemetry, "
          f"SciPy comparison and {widths} passed.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", type=Path, default=Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe")
    parser.add_argument("--ignore-local-proxy-certificate-errors", action="store_true")
    args = parser.parse_args()
    _, data = payload()
    with serving() as site, chromium(args.chrome,args.ignore_local_proxy_certificate_errors) as dev:
        dev.send("Target.setAutoAttach", {"autoAttach": True,"flatten": True,"waitForDebuggerOnStart": False})
        dev.send("Runtime.enable")
        dev.send("Page.enable")
        dev.send("Log.enable")
        dev.size(1440,900,1)
        for label,url,opaque,widths in [
            ("Direct file",HTML.as_uri(),False,[(1440,900,1),(1024,780,1),(390,844,2)]),
            ("Opaque allow-scripts srcdoc",site+"/opaque",True,[(1280,800,1),(768,850,1),(375,812,2)]),
        ]:
            dev.size(1440,900,1)
            dev.send("Page.navigate",{"url":url})
            ctx = wait_ready(dev,opaque)
            if opaque:
                assert dev.eval("self.origin",ctx) == "null"
                assert dev.eval("document.querySelector('iframe').getAttribute('sandbox')") == "allow-scripts"
            scenario(dev,ctx,label,widths,data)
        assert not errors(dev), errors(dev)
        warnings = {e["params"]["entry"]["text"] for e in dev.events if e.get("method")=="Log.entryAdded"
                    and e["params"]["entry"]["level"]=="warning"}
        warnings |= {" ".join(str(x.get("value","")) for x in e["params"]["args"]) for e in dev.events
                     if e.get("method")=="Runtime.consoleAPICalled" and e["params"]["type"]=="warning"}
        print(f"Chromium zero console/page errors. Non-error warnings: {sorted(warnings)}")


if __name__ == "__main__":
    main()

