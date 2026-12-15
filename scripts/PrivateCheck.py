# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Read back the version and verify the privacy and process data in about:unloads."""
import argparse
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path("toolkit/themes/tools").resolve()))
import probelib

def probe(client):
    def js(body):
        return client.execute_script(body)

    client.set_context("chrome")
    version = js("""return Services.prefs.getStringPref('browser.rustfox.version')""")
    print("VERSION", version)
    assert version == '0.2.1'
    old = set(client.window_handles)
    public = client.current_window_handle
    js("window.OpenBrowserWindow({private:true})")
    time.sleep(3)
    client.switch_to_window(next(iter(set(client.window_handles)-old)))
    assert js("return ChromeUtils.importESModule('resource://gre/modules/PrivateBrowsingUtils.sys.mjs').PrivateBrowsingUtils.isWindowPrivate(window)")
    js("""gBrowser.selectedTab=gBrowser.addTrustedTab('about:robots',{skipAnimation:true})""")
    time.sleep(1)
    client.switch_to_window(public)
    client.set_context("content")
    client.navigate("about:unloads")
    time.sleep(2)
    result = js("""return [document.getElementById('rf-error').hidden,
      [...document.querySelectorAll('tbody tr:not([hidden]) td:nth-child(2)')].map(t=>t.textContent),
      document.getElementById('button-unload').disabled]""")
    print("PRIVATE_FILTER",result)
    assert result==[True, ['about:unloads'], True]
    print("PASS")

parser = argparse.ArgumentParser()
probelib.add_launch_arguments(parser)
probelib.add_page_arguments(parser)
args = parser.parse_args()
sys.stdout.reconfigure(line_buffering=True)
sys.exit(probelib.run(args, "RustFoxPrivateCheck", probe))
