# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Run only with the temporary profile created by probelib."""
import argparse
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path("toolkit/themes/tools").resolve()))
import probelib

def probe(client):
    def run(script):
        return client.execute_script("""
          const {NewTabPagePreloading:pre} = ChromeUtils.importESModule(
              'moz-src:///browser/components/tabbrowser/NewTabPagePreloading.sys.mjs');
          const {RustFoxMemory:m} = ChromeUtils.importESModule(
              'moz-src:///browser/components/tabbrowser/TabUnloader.sys.mjs');
          const g = window.gBrowser;
        """ + script)

    def state():
        return run("""return [m.mode, !!g.preloadedBrowser,
            pre.browserCounts.normal, !!m.timer, g.tabs.length]""")

    client.set_context("chrome")
    time.sleep(2)
    print("COLD", state())
    assert state() == [1, False, 0, True, 1]
    run("""g.selectedTab = g.addTrustedTab('about:newtab', {skipAnimation:true});""")
    time.sleep(2)
    print("NEW", state())
    assert state() == [1, True, 1, True, 2]
    assert run("""const before=g.preloadedBrowser;
        g.selectedTab = g.addTrustedTab('about:newtab', {skipAnimation:true});
        return before === g.selectedBrowser""")
    time.sleep(1)
    print("REUSED", state())
    assert state() == [1, True, 1, True, 3]
    assert run("""pre.releaseUnused(window, Date.now()+10000);
        return !!g.preloadedBrowser""")
    run("""pre.releaseUnused(window, Date.now()+46000)""")
    print("EXPIRED", state())
    assert state() == [1, False, 0, True, 3]
    run("""m.setMode('performance')""")
    print("PERFORMANCE", state())
    assert state() == [0, True, 1, False, 3]
    run("""m.setMode('eco');
        g.selectedTab = g.addTrustedTab('about:newtab', {skipAnimation:true})""")
    time.sleep(2)
    print("ECO", state())
    assert state() == [2, False, 0, True, 4]
    run("""m.setMode('balanced');m.setMode('bogus')""")
    assert state()[0] == 1
    print("PASS")

parser = argparse.ArgumentParser()
probelib.add_launch_arguments(parser)
probelib.add_page_arguments(parser)
args = parser.parse_args()
sys.stdout.reconfigure(line_buffering=True)
sys.exit(probelib.run(args, "RustFoxPreload", probe))
