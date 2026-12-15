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

    urls = [
        "https://example.com/",
        "https://www.mozilla.org/en-US/",
        "https://rust-lang.org/",
        "https://www.python.org/",
        "https://en.wikipedia.org/wiki/Rust_(programming_language)",
    ]
    time.sleep(2)
    print("BROWSER",run("""return [Services.appinfo.appBuildID,Services.appinfo.fissionAutostart,
        Services.prefs.getIntPref('dom.ipc.processPrelaunch.fission.number')]"""))
    for i, url in enumerate(urls):
        if i:
            run("""g.selectedTab=g.addTab("about:blank",{
                triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal(),
                skipAnimation:true});""")
            client.switch_to_window(client.window_handles[-1])
        client.set_context("content")
        try:
            client.timeout.page_load = 35
            client.navigate(url)
            time.sleep(2)
            ok = client.execute_script("""return [
                location.protocol==='https:', document.documentURI.startsWith('https:'),
                !!document.title,document.body?.innerText.length>40,
                !!document.styleSheets.length||document.querySelector('[style]')!==null,
                document.querySelectorAll("img").length,
                Array.from(document.images).filter(im=>im.naturalWidth>0).length,
                Math.round(performance.getEntriesByType("navigation")[0]?.domContentLoadedEventEnd||0)];""")
            print("SITE",i,ok)
        except Exception as e:
            print("LOAD_ERROR",i,type(e).__name__)
        finally:
            client.set_context("chrome")
    time.sleep(12)
    for i,handle in enumerate(client.window_handles):
        client.switch_to_window(handle)
        client.set_context("content")
        status=client.execute_script("""return [location.hostname,document.documentURI.startsWith('https:'),
            !!document.title,document.body?.innerText.length>40,document.styleSheets.length,
            Array.from(document.images).filter(im=>im.naturalWidth>0).length,
            document.readyState,Math.round(performance.getEntriesByType("navigation")[0]?.domContentLoadedEventEnd||0)];""")
        print("CHECK",i,status)
        client.set_context("chrome")
        assert status[1] and status[2] and status[3] and status[6]=="complete", "Page did not load"
    time.sleep(5)
    sample("LIVE", True)
    heap("LIVE_HEAP")
    t = run("""return tabs.map(t=>[t.hasAttribute("pending"),t.hasAttribute("busy"),
        t.linkedBrowser.isRemoteBrowser,t.linkedBrowser.hasBeforeUnload])""")
    print("TABS",t)
    print("LIVE_END")

parser=argparse.ArgumentParser()
probelib.add_launch_arguments(parser)
probelib.add_page_arguments(parser)
args=parser.parse_args()
sys.stdout.reconfigure(line_buffering=True)
sys.exit(probelib.run(args,"RustFoxSites",probe))
