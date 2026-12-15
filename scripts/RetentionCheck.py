# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Track closed tab and browser elements by weak reference, without forcing a GC."""

import argparse
import pathlib
import statistics
import sys
import threading
import time

sys.path.insert(0, str(pathlib.Path("toolkit/themes/tools").resolve()))
import probelib

from MemoryBench import Handler, LocalServer, windows_sample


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
    time.sleep(8)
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
    time.sleep(5)
    sample("ACTIVE")
    if args.cycles:
        run("window.rustfoxWeakRefs = new window.Array()")
        for n in range(args.cycles):
            add_pages(urls)
            wait_ready(10)
            run("""for (const tab of tabs.slice(5)) {
                window.rustfoxWeakRefs.push(new window.WeakRef(tab), new window.WeakRef(tab.linkedBrowser))
                g.removeTab(tab, {animate:false})
            }""")
            wait_ready(5)
            if (n+1)%10==0:
                time.sleep(2)
                sample("BATCH_"+str(n+1))
        for seconds in (15, 60):
            time.sleep(15 if seconds==15 else 45)
            sample("COOLDOWN_"+str(seconds))
            heap("COOLDOWN_HEAP_"+str(seconds))
            print("REACHABLE",run("""let refs=window.rustfoxWeakRefs;
              return [refs.length,refs.filter(r=>!!r.deref()).length,tabs.length,m.unloaded]"""))
        run("delete window.rustfoxWeakRefs")
        print("PASS")
        return


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    probelib.add_launch_arguments(parser)
    probelib.add_page_arguments(parser)
    parser.add_argument("--size", type=int, default=32, choices=range(0, 385), metavar="MiB")
    parser.add_argument("--mode", choices=["balanced","performance","eco"])
    parser.add_argument("--same-site", action="store_true")
    parser.add_argument("--detail", action="store_true")
    parser.add_argument("--cycles", type=int, default=30)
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
        sys.exit(probelib.run(args, "RustFoxRetention", probe))
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()
