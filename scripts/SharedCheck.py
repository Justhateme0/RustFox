# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Run only with the temporary profile created by probelib."""
import argparse
import pathlib
import sys
import time
import threading
import MemoryBench as bench

sys.path.insert(0, str(pathlib.Path("toolkit/themes/tools").resolve()))
import probelib

def probe(client):
    def run(body):
        return client.execute_script("""
          const {RustFoxMemory:m} = ChromeUtils.importESModule(
              'moz-src:///browser/components/tabbrowser/TabUnloader.sys.mjs');
          const g = window.gBrowser;
        """ + body, script_args=[url])

    client.set_context("chrome")
    time.sleep(2)
    run("""g.selectedTab = g.addTrustedTab('about:newtab', {skipAnimation:true});
        const principal = Services.scriptSecurityManager.getSystemPrincipal();
        for (let i=0; i<5; i++) {
            g.addTab(arguments[0]+i+"/8",{triggeringPrincipal:principal,
               inBackground:true,skipAnimation:true});
        }
    """)
    for _ in range(120):
        ready = run("""return [...g.tabs].filter(t=>t.label.startsWith("ready-")).length""")
        if ready == 5:
            break
        time.sleep(.25)
    assert ready == 5
    totals = run("""return (async()=>{
        const rows = [...g.tabs].filter(t=>t.label.startsWith("ready-")).map(tab=>({tab}));
        const info = await ChromeUtils.requestProcInfo();
        m.measureTabs(info, rows);
        const ids = new Set(rows.flatMap(r=>[...r.processes.keys()]));
        const expected = info.children.filter(p=>ids.has(p.pid)).reduce((n,p)=>n+p.memory,0);
        const actual = rows.reduce((n,r)=>n+r.memory,0);
        return [ids.size, Math.round(expected), Math.round(actual), !!g.preloadedBrowser];
    })()""")
    print("SHARED", totals)
    assert 0 < totals[0] < 5
    assert totals[1] > 0 and totals[1] == totals[2] and totals[3]
    start = time.monotonic()
    for _ in range(48):
        time.sleep(2)
        if not run("return !!g.preloadedBrowser"):
            break
    result = run("""return [!!g.preloadedBrowser, g.tabs.length, m.unloaded,
        [...g.tabs].filter(t=>t.hasAttribute('pending')).length, !!m.timer]""")
    print("REAL_EXPIRY_SECONDS", round(time.monotonic()-start,1), result)
    assert result==[False, 7, 0, 0, True]
    print("PASS")

parser = argparse.ArgumentParser()
probelib.add_launch_arguments(parser)
probelib.add_page_arguments(parser)
args = parser.parse_args()
sys.stdout.reconfigure(line_buffering=True)
with bench.LocalServer(("127.0.0.1",0), bench.Handler) as server:
    url = f"http://127.0.0.1:{server.server_port}/"
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        sys.exit(probelib.run(args, "RustFoxShared", probe))
    finally:
        server.shutdown()
