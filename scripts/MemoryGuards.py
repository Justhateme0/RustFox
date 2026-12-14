# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Exercise the browser's real unload guards in a temporary profile."""

import argparse
import sys
import threading
import time

import MemoryBench as bench


class GuardHandler(bench.Handler):
    def do_GET(self):
        page = b"""<!doctype html><title>starting</title><textarea id=t></textarea>
        <script>
        const i = Number(location.pathname.slice(1));
        window.payload = new Uint8Array(56*1024*1024);
        for (let k=0;k<payload.length;k+=4096) payload[k]=1;
        if (i===2) t.value='draft';
        if (i===3) t.setAttribute('contenteditable','true');
        if (i===6) {
          window.pc=new RTCPeerConnection({iceServers:[]});
          window.chan=pc.createDataChannel('test');
          pc.createOffer().then(offer=>pc.setLocalDescription(offer));
        }
        if (i===7) {
          window.addEventListener('beforeunload',event=>{
            event.preventDefault();
            event.returnValue='confirm';
          });
        }
        if (i===8) {
          const video=document.createElement('video');
          video.muted=true;
          const el=document.createElement('canvas'), ctx=el.getContext('2d');
          window.draw=setInterval(()=>ctx.fillRect(0,0,20,20),100);
          video.srcObject=el.captureStream(10);
          document.body.appendChild(video);
          video.play();
        }
        document.title='ready-'+i;
        </script>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)


def probe(client):
    def run(body, *args):
        return client.execute_script("""
            const {RustFoxMemory:m}=ChromeUtils.importESModule(
              'moz-src:///browser/components/tabbrowser/TabUnloader.sys.mjs');
            const g=window.gBrowser, tabs=Array.from(g.tabs);
        """ + body, script_args=list(args))

    run('Services.prefs.setStringPref("browser.rustfox.memory.mode","eco")')
    client.set_context("content")
    client.navigate(url+"0")
    client.set_context("chrome")
    run("""for(let i=1;i<12;i++)
        g.addTab(arguments[0]+i,{
          triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal(),
          inBackground:true,skipAnimation:true
        });""", url)
    for _ in range(120):
        time.sleep(.25)
        if run("""return tabs.length===12 && tabs.every(t=>
            t.label.startsWith("ready-") && !t.hasAttribute("busy"))"""):
            break
    else:
        raise RuntimeError("Initial tabs did not load")
    run("""const {SessionStore}=ChromeUtils.importESModule(
            "moz-src:///browser/components/sessionstore/SessionStore.sys.mjs");
        for (const [i,t] of tabs.entries()){
          if (i===4) SessionStore.setCustomTabValue(t,"rustfoxKeep","1");
          if (!t.selected) t.updateLastAccessed(Date.now()-(i===11?15:4000-i*180)*1000);
        }
        g.pinTab(tabs[1]);""")
    time.sleep(2)
    assert run("""const t=tabs.find(t=>t.label==='ready-6');
        return t.linkedBrowser.browsingContext.currentWindowGlobal.hasActivePeerConnections()""")
    for _ in range(12):
        run("return m.tick()")
        time.sleep(.25)
    pending = run("""return tabs.filter(t=>t.hasAttribute("pending"))
        .map(t=>Number(t.label.split('-')[1]))""")
    assert set(pending)=={5,9,10}, pending
    assert run("""Services.prefs.setStringPref("browser.rustfox.memory.mode","performance");
        return !m.timer && !m.running""")
    print("PASS: active, pinned, draft, editable, protected, WebRTC, beforeunload, "
          "media stream and recent tabs stayed loaded. Performance stopped the timer.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    bench.probelib.add_launch_arguments(parser)
    bench.probelib.add_page_arguments(parser)
    args = parser.parse_args()
    with bench.LocalServer(("127.0.0.1",0), GuardHandler) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            sys.exit(bench.probelib.run(args, "RustFoxGuards", probe))
        finally:
            server.shutdown()
