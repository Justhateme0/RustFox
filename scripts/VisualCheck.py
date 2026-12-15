import argparse, sys, pathlib, time, base64
sys.path.insert(0,str(pathlib.Path("toolkit/themes/tools").resolve()))
import probelib as p
parser=argparse.ArgumentParser()
p.add_launch_arguments(parser)
p.add_page_arguments(parser)
parser.add_argument("--prefix",required=True)
parser.add_argument("--compact",action="store_true")
parser.add_argument("--check",action="store_true")
parser.add_argument("--tour",action="store_true")
args=parser.parse_args()
sys.stdout.reconfigure(line_buffering=True)
def probe(c):
    def js(body,*a):return c.execute_script(body,script_args=list(a))
    def shot(name):
        c.set_context("chrome")
        print("CHROME",js("""return [window.innerWidth,window.innerHeight,matchMedia('(prefers-color-scheme: dark)').matches,matchMedia('(forced-colors: active)').matches,getComputedStyle(document.getElementById('navigator-toolbox')).backgroundColor]"""))
        js("""let root=document.documentElement;window.rfTempCue=root.getAttribute("remotecontrol");root.removeAttribute("remotecontrol");gBrowser.selectedBrowser.focus()""")
        time.sleep(.45)
        try:
            png=js("""return (async()=>{
                const snap=await window.browsingContext.currentWindowGlobal.drawSnapshot(null,1,"white");
                const canvas=document.createElementNS("http://www.w3.org/1999/xhtml","canvas");
                canvas.width=snap.width;canvas.height=snap.height;
                canvas.getContext("2d").drawImage(snap,0,0);snap.close();
                return canvas.toDataURL("image/png").split(",")[1];
            })()""")
            pathlib.Path("artifacts/"+args.prefix+"-"+name+".png").write_bytes(base64.b64decode(png))
        finally:
            js("""if(window.rfTempCue!=null)document.documentElement.setAttribute('remotecontrol',window.rfTempCue)""")
        c.set_context("content")
        print("PAGE",name,js("""return [location.href,innerWidth,innerHeight,document.documentElement.scrollWidth,
            matchMedia('(prefers-color-scheme: dark)').matches,matchMedia('(forced-colors: active)').matches,
            ...['.logo-and-wordmark','.search-wrapper','.top-sites-list','.rf-clock','.rf-heading','.tab-table','#rustfox-memory-stats'].map(sel=>{
                const el=document.querySelector(sel);if(!el)return null;
                const r=el.getBoundingClientRect();
                return [sel,Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]
            })]"""))
        c.set_context("chrome")
    c.set_window_rect(width=800 if args.compact else 1360,height=654 if args.compact else 840)
    time.sleep(2)
    c.set_context("content")
    c.set_context("chrome")
    print("HOME_PREFS",js("""return ["browser.newtabpage.enabled","browser.newtabpage.activity-stream.enabled","browser.newtabpage.activity-stream.feeds.topsites","browser.newtabpage.activity-stream.showSearch","browser.newtabpage.activity-stream.feeds.system.topstories","browser.newtabpage.activity-stream.feeds.section.topstories"].map(n=>[n,Services.prefs.getBoolPref(n,false),Services.prefs.prefHasUserValue(n)])"""))
    c.set_context("content")
    c.navigate("about:newtab")
    time.sleep(3)
    print("STRUCT",js("return document.querySelector('#root')?.innerHTML.slice(0,480)"))
    print("newtab",js("""return [document.body.className, document.querySelector('.container')?.className,
        ...[...document.querySelectorAll('.content > *, .search-wrapper, .top-site-outer, .logo-and-wordmark-wrapper')].slice(0,14).map(el=>{
        const st=getComputedStyle(el);return [el.className,st.display,st.margin,st.padding,st.gap]})]"""))
    shot("home")
    c.set_context("chrome")
    js("""for(const url of ['https://rust-lang.org/','https://www.python.org/','https://www.mozilla.org/en-US/'])
        gBrowser.addTrustedTab(url,{inBackground:true,skipAnimation:true});
        gBrowser.selectedTab=gBrowser.addTrustedTab('about:unloads',{skipAnimation:true})""")
    time.sleep(6)
    c.switch_to_window(c.window_handles[-1])
    c.set_context("content")
    js("document.getElementById('rustfox-refresh').click()")
    time.sleep(.65)
    shot("memory")
    if args.check:
        c.set_context("content")
        print("MEMORY",js("""return [document.getElementById('rustfox-memory-stats')?.innerText,
          document.querySelectorAll("tbody tr").length,document.querySelector('input:checked')?.value]"""))
        assert js("""return document.getElementById('rf-error').hidden &&
          document.querySelectorAll('tbody tr:not([hidden])').length===5 &&
          document.querySelectorAll('tbody td:nth-child(3)[data-l10n-id]').length>=3 &&
          Math.abs([...document.querySelectorAll('.rf-meter rect')].reduce((n,r)=>n+Number(r.getAttribute('width')),0)-1000)<0.001""")
        for mode in ["eco","performance","balanced"]:
            js("""document.querySelector('input[value="'+arguments[0]+'"]').click()""",mode)
            time.sleep(.35)
            c.set_context("chrome")
            result=js("""const {RustFoxMemory:m}=ChromeUtils.importESModule("moz-src:///browser/components/tabbrowser/TabUnloader.sys.mjs");
              return [Services.prefs.getStringPref('browser.rustfox.memory.mode'),!!m.timer]""")
            if args.tour:
                shot(mode)
            print("MODE",result)
            assert result==[mode,mode!="performance"]
            c.set_context("content")
        js("document.getElementById('rustfox-refresh').click()")
        time.sleep(.5)
        assert js("return !document.getElementById('rustfox-refresh').disabled")
        assert js("""document.getElementById('technical').click()
          return getComputedStyle(document.querySelector('thead th:last-child')).display!=='none'""")
        if args.tour:
            shot("details")
            c.set_context("content")
        if args.tour:
            js("document.getElementById('technical').click()")
        js("document.getElementById('button-unload').click()")
        time.sleep(1.3)
        if args.tour:
            shot("unloaded")
            c.set_context("content")
        print("MANUAL",js("""return [document.querySelectorAll('tbody tr:not([hidden])').length,
          document.getElementById('rf-error').hidden]"""))
        assert js("""return document.querySelectorAll('tbody tr:not([hidden])').length===4 &&
          document.getElementById('rf-error').hidden""")
        c.set_context("chrome")
    if args.check and args.tour:
        k = js("return [...gBrowser.tabs].findIndex(t=>t.hasAttribute('pending'))")
        assert k>0
        print("PENDING_TAB",k)
        js("gBrowser.selectedTab=gBrowser.tabs[arguments[0]]", k)
        c.switch_to_window(c.window_handles[k])
        time.sleep(2.5)
        shot("restored")
    if not args.compact:
        old=set(c.window_handles)
        js("window.OpenBrowserWindow({private:true})")
        time.sleep(2.5)
        c.switch_to_window(next(iter(set(c.window_handles)-old)))
        c.set_window_rect(width=1360,height=840)
        time.sleep(.8)
        shot("private")
    print("PASS")
sys.exit(p.run(args,"RustFoxVisual",probe))
