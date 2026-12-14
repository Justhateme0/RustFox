# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Windows x64, from the pinned Firefox source root via mach python."""

import argparse
import json
import pathlib
import socketserver
import statistics
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path("toolkit/themes/tools").resolve()))
import probelib

PAGE = b"""<!doctype html><meta charset=utf-8><title>starting</title>
<style>body{font:16px sans-serif}main{display:grid;grid-template-columns:repeat(4,1fr)}
article{border:1px solid #999;padding:12px;background:linear-gradient(45deg,#fda,#ade)}
canvas{width:160px}img{width:48px}</style>
<button id="go">Add</button><output id="result">0</output><input id="edit">
<canvas width="1024" height="1024"></canvas><main></main>
<script>
const [index,mb] = location.pathname.slice(1).split("/").map(Number);
const main = document.querySelector("main");
const canvas = document.querySelector("canvas");
const ctx = canvas.getContext("2d");
ctx.fillStyle = "#ff5800";
ctx.fillRect(0,0,1024,1024);
main.innerHTML = Array.from({length:400}, (_, i) =>
  '<article><b>Article '+i+'</b><p>Local test page</p><a href="#'+i+'">Link</a></article>').join("");
const img = document.createElement('img');
img.src = canvas.toDataURL();
main.prepend(img);
window.data = new Uint8Array(mb*1024*1024);
for(let i=0;i<data.length;i+=4096) data[i]=i/4096%241+1;
go.onclick = () => result.value = String(Number(result.value)+1);
img.decode().then(() => {
  go.click();
  const ok = result.value==="1" && ctx.getImageData(1,1,1,1).data[0]===255 &&
    getComputedStyle(main).display==="grid" && main.childElementCount===401;
  if(ok) {
    document.documentElement.dataset.bytes=String(data.length);
    document.title = "ready-"+index;
  }
});
</script>"""


class LocalServer(ThreadingHTTPServer):
    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)


def windows_sample(roles, detail):
    command = r"""
    $ErrorActionPreference='Stop'
    $ids=@(PIDS)
    $processes=@(Get-CimInstance Win32_PerfFormattedData_PerfProc_Process -Filter "Name LIKE 'firefox%'" |
        Where-Object { $_.IDProcess -in $ids } |
        Select-Object IDProcess,WorkingSetPrivate,PrivateBytes,ThreadCount)
    $gpu=@()
    if (DETAIL) {
        $gpu=@(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -match '^pid_(\d+)_' -and [int]$Matches[1] -in $ids } |
            Select-Object DedicatedUsage,SharedUsage)
    }
    @{processes=$processes;gpu=$gpu} | ConvertTo-Json -Compress
    """.replace("PIDS", ",".join(map(str, roles))).replace("DETAIL", "$true" if detail else "$false")
    values = json.loads(subprocess.check_output(
        ["pwsh", "-NoProfile", "-Command", command], creationflags=0x08000000
    ))
    rows = values["processes"]
    assert {r["IDProcess"] for r in rows} == set(roles), "Process tree changed, resample"

    def mib(key, items):
        return round(sum(int(row[key]) for row in items)/1048576, 1)

    if detail:
        for role in sorted(set(roles.values())):
            group = [r for r in rows if roles[r["IDProcess"]] == role]
            print("GROUP", role, len(group), mib("WorkingSetPrivate", group),
                  sum(r["ThreadCount"] for r in group))
        gpu = values["gpu"]
        print("GPU", len(gpu), mib("DedicatedUsage", gpu), mib("SharedUsage", gpu))
    return [len(rows), mib("WorkingSetPrivate", rows), mib("PrivateBytes", rows),
            sum(r["ThreadCount"] for r in rows)]


def probe(client):
    def run(body, *values):
        return client.execute_script("""
            const {RustFoxMemory:m}=ChromeUtils.importESModule(
              'moz-src:///browser/components/tabbrowser/TabUnloader.sys.mjs');
            const g=window.gBrowser, tabs=Array.from(g.tabs);
        """ + body, script_args=list(values))

    def sample(label, detail=False):
        for attempt in range(4):
            info = run("""return ChromeUtils.requestProcInfo().then(p=>
                [p,...p.children].map(c=>[c.pid,c.type,c.cpuTime]))""")
            try:
                result = windows_sample({pid: role for pid, role, _ in info}, detail)
                break
            except AssertionError:
                if attempt == 3:
                    raise
                time.sleep(1)
        print(label, result, "CPU_ms", round(sum(cpu for _, _, cpu in info)/1e6))
        return result

    def heap(label):
        report = run("""
            const mgr=Cc["@mozilla.org/memory-reporter-manager;1"].getService(
              Ci.nsIMemoryReporterManager);
            const result={};
            return new Promise(resolve=>{
              mgr.getReports((proc,path,kind,units,amount)=>{
                if(path==="ghost-windows") {
                  result.ghosts=(result.ghosts||0)+amount;
                  return;
                }
                if(units!==Ci.nsIMemoryReporter.UNITS_BYTES || amount<=0) return;
                const category = path.split("/");
                if (category[0]!=="explicit" && path!=="heap-allocated") return;
                const key = category[0]==="explicit" ? category[1] : path;
                if(!["heap-allocated","heap-unclassified","heap-overhead","window-objects",
                     "images","gfx","js-non-window","storage","network","js-main-runtime",
                     "dom","workers","layout","webgl","gpu","d3d11","heap-committed"].includes(key))return;
                result[key]=(result[key]||0)+amount;
              },null,()=>resolve(result),null,true);
            });
        """)
        print(label, {k: (v if k=='ghosts' else round(v/1048576, 1)) for k, v in report.items()})

    def wait_ready(n):
        for _ in range(300):
            if run("""return tabs.length===arguments[0] && tabs.every(t=>
                t.label.startsWith("ready-") && !t.hasAttribute("busy") &&
                !t.hasAttribute("pending"))""", n):
                return
            time.sleep(.1)
        raise RuntimeError("A page did not pass its DOM/JS/CSS/canvas/image checks")

    def add_pages(sites):
        run("""for (let uri of arguments[0]) {
            g.addTab(uri,{triggeringPrincipal:Services.scriptSecurityManager.getSystemPrincipal(),
                          inBackground:true,skipAnimation:true});
        }""", sites)

    if args.mode:
        run('Services.prefs.setStringPref("browser.rustfox.memory.mode",arguments[0]);', args.mode)
    time.sleep(2)
    print("PREFS", run("""return [Services.appinfo.appBuildID, m?.mode,
        Services.appinfo.fissionAutostart,
        ...["dom.ipc.processPrelaunch.fission.number","dom.memory.memory_pressure_on_background",
        "dom.ipc.processCount.webIsolated","image.mem.surfacecache.min_expiration_ms"]
        .map(n=>Services.prefs.getIntPref(n)),!!g.preloadedBrowser]"""))
    start = time.monotonic()
    client.set_context("content")
    client.navigate(urls[0])
    client.set_context("chrome")
    add_pages(urls[1:])
    wait_ready(5)
    print("READY_MS", round(1000*(time.monotonic()-start)))
    if args.speed:
        time.sleep(2)
        times=[]
        for i in range(55):
            idx=i%5
            client.switch_to_window(client.window_handles[idx])
            client.set_context("content")
            client.navigate(urls[idx]+"?run="+str(i))
            for _ in range(200):
                state = client.execute_script("""return [document.title,document.readyState,
                    performance.getEntriesByType('navigation')[0]?.loadEventEnd||0]""")
                if state[0]=="ready-"+str(idx) and state[1]=="complete" and state[2]>0:
                    break
                time.sleep(.025)
            else:
                raise RuntimeError("load timeout")
            client.set_context("chrome")
            if i>=5:
                times.append(state[2])
        print("NAV",len(times),round(statistics.median(times),2),sorted(times)[47],max(times))
        wait_ready(5)
    time.sleep(3 if args.speed else 8)
    sample("LOADED", args.detail)
    if args.detail:
        heap("HEAP")
    timings = []
    for _ in range(11):
        timings.extend(run("""return (async()=>{
            const samples=[];
            for(let i=1;i<=10;i++) {
              const t=tabs[i%5], start=window.performance.now();
              const done=new Promise(resolve=>g.addEventListener("TabSwitchDone",resolve,{once:true}));
              g.selectedTab=t;
              await done;
              samples.push(window.performance.now()-start);
              await new Promise(resolve=>window.setTimeout(resolve,30));
            }
            return samples;
        })();"""))
    times = sorted(timings[10:])
    print("SWITCH",len(times),round(statistics.median(times),2),round(times[94],2),round(max(times),2))
    time.sleep(2 if args.speed else 5)
    sample("ACTIVE")
    if args.speed:
        print("PASS")
        return
    if args.cycles:
        for n in range(args.cycles):
            add_pages(urls)
            wait_ready(10)
            run("""for(const tab of tabs.slice(5))g.removeTab(tab,{animate:false})""")
            wait_ready(5)
            time.sleep(3)
            if n==0 or (n+1)%5==0:
                sample("CYCLE_"+str(n+1))
        time.sleep(15)
        sample("AFTER_CLOSE", True)
        heap("HEAP_AFTER")
        print("FINAL_TABS_UNLOADS_TIMER", run("""return [tabs.length, m.unloaded, !!m.timer]"""))
        return
    if args.real_wait:
        time.sleep(args.real_wait)
    else:
        run("""for(const [i,t] of tabs.entries()){
            if(!t.selected)t.updateLastAccessed(Date.now()-(1800-i*60)*1000);
        }""")
        for _ in range(5):
            run("return m.tick()")
            time.sleep(2)
    time.sleep(5)
    pending = run("""return tabs.flatMap((t,i)=>t.hasAttribute('pending')?[i]:[])""")
    print("PENDING", pending)
    sample("IDLE", args.detail)
    if args.detail:
        heap("HEAP_IDLE")
    handles = client.window_handles
    assert len(handles)==5
    for idx in pending:
        start = time.monotonic()
        run("g.selectedTab=tabs[arguments[0]]", idx)
        for _ in range(500):
            if run("""return g.selectedTab.label==="ready-"+arguments[0] &&
                !g.selectedTab.hasAttribute("busy") && !g.selectedTab.hasAttribute("pending")""",idx):
                break
            time.sleep(.02)
        else:
            raise RuntimeError("Restore failed")
        client.switch_to_window(handles[idx])
        client.set_context("content")
        try:
            for _ in range(250):
                ready = client.execute_script("""
                    return document.title==='ready-'+arguments[0] &&
                      document.readyState==='complete' &&
                      Number(document.documentElement.dataset.bytes)===arguments[1]*1048576 &&
                      document.querySelector("output")?.value==="1" &&
                      document.querySelectorAll("article").length===400 &&
                      document.querySelector("img")?.naturalWidth===1024;
                """, script_args=[idx, args.size])
                if ready:
                    break
                time.sleep(.02)
            else:
                print("RESTORE_CHECK",idx,client.execute_script("""
                    return [document.title,document.readyState,document.documentElement.dataset.bytes,
                        document.querySelector("output")?.value,document.querySelectorAll("article").length,
                        document.querySelector("img")?.naturalWidth];
                """))
                raise RuntimeError("The restored document did not finish loading")
        finally:
            client.set_context("chrome")
        print("RESTORED",idx,round(1000*(time.monotonic()-start)))
    wait_ready(5)
    print("PASS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    probelib.add_launch_arguments(parser)
    probelib.add_page_arguments(parser)
    parser.add_argument("--size", type=int, default=32, choices=range(0, 385), metavar="MiB")
    parser.add_argument("--mode", choices=["balanced","performance","eco"])
    parser.add_argument("--same-site", action="store_true")
    parser.add_argument("--detail", action="store_true")
    parser.add_argument("--speed", action="store_true")
    parser.add_argument("--cycles", type=int, default=0)
    parser.add_argument("--real-wait", type=int, default=0, metavar="SECONDS")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)
    servers, urls = [], []
    try:
        for i in range(5):
            if i==0 or not args.same_site:
                host = "127.0.0."+str(i+1)
                server = LocalServer((host,0),Handler)
                servers.append(server)
                threading.Thread(target=server.serve_forever,daemon=True).start()
            urls.append(f"http://{host}:{server.server_port}/{i}/{args.size}")
        sys.exit(probelib.run(args, "RustFoxMemory", probe))
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()
