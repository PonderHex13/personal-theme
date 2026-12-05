#!/usr/bin/env python3
"""Check the FORGE web pages (web/forge/index.html and web/forge/examples/*.html).

  tools/check.py              links, overflow, and a screenshot diff against the saved baseline
  tools/check.py --baseline   save screenshots as the new baseline (do this before a change)

Checks:
  lint      html-validate, stylelint and eslint (after `npm install`; skipped without node_modules)
  rendered  html-validate on each page after forge.js has run, to catch markup the scripts build
  links     every local href/src points to a file that exists
  overflow  nothing sticks out past the screen at 320, 375, 768 and 1440 px, and nothing breaks the CSP
  diff      screenshots at 1440 and 375 px compared with the baseline (needs ImageMagick)

Needs headless Chrome or Chromium: set CHROME, or have chromium / google-chrome on PATH,
or a Playwright download in ~/.cache/ms-playwright. Screenshots go in .check/ (git-ignored).
Exits 1 if a check fails.
"""
import glob, html, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "web" / "forge"
OUT = ROOT / ".check"
WIDTHS = (320, 375, 768, 1440)
SHOT_WIDTHS = (1440, 375)

# Freeze motion so screenshots are stable: no transitions, carousel on its first slide.
# The pages' CSP allows only same-origin files, so test code goes in files, not inline.
FREEZE_CSS = ("*,*::before,*::after{transition:none!important;animation:none!important;"
              "caret-color:transparent!important}.bp-carousel .bp-slide{opacity:0}"
              ".bp-carousel .bp-slide:first-child{opacity:1}")

# Collects Content-Security-Policy violations; loaded first in <head>.
CSP_JS = """window.__csp=[];addEventListener("securitypolicyviolation",function(e){
__csp.push("CSP blocked "+(e.blockedURI||"inline")+" ("+e.violatedDirective+")")});"""

# Reports elements whose right edge is past the screen, unless a scrolling parent clips them.
OVERFLOW_JS = """addEventListener("load",function(){setTimeout(function(){
var vw=document.documentElement.clientWidth,out=[];
document.querySelectorAll("body *").forEach(function(e){
  var r=e.getBoundingClientRect();
  if(!r.width||r.right<=vw+1||getComputedStyle(e).position==="fixed")return;
  for(var p=e.parentElement;p&&p!==document.body;p=p.parentElement)
    if(getComputedStyle(p).overflowX!=="visible"&&p.getBoundingClientRect().right<=vw+1)return;
  var k=e.tagName.toLowerCase()+(e.id?"#"+e.id:"")+(typeof e.className==="string"&&e.className.trim()?"."+e.className.trim().split(/\\s+/).join("."):"");
  if(out.indexOf(k)<0)out.push(k);
});
parent.postMessage(out.concat(window.__csp||[]).join(" "),"*")},300)})"""


def inject(tmp, page, head="", body=""):
    """Write the test copy of a page with extra tags; paths are relative to the page."""
    up = "../" * page.count("/")
    for name, code in (("__freeze.css", FREEZE_CSS), ("__csp.js", CSP_JS), ("__overflow.js", OVERFLOW_JS)):
        (tmp / name).write_text(code)
    src = (SITE / page).read_text().replace("<head>", "<head>" + head.replace("{up}", up), 1)
    (tmp / page).write_text(src.replace("</body>", body.replace("{up}", up) + "</body>", 1))


def chrome():
    for c in (os.environ.get("CHROME"), shutil.which("chromium"), shutil.which("chromium-browser"),
              shutil.which("google-chrome"), *sorted(glob.glob(os.path.expanduser(
                  "~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")), reverse=True)):
        if c and os.access(c, os.X_OK):
            return c
    sys.exit("No Chrome/Chromium found: set CHROME=/path/to/chrome")


def run(browser, *args):
    return subprocess.run([browser, "--headless", "--disable-gpu", "--hide-scrollbars",
                           "--run-all-compositor-stages-before-draw", "--virtual-time-budget=8000", *args],
                          capture_output=True, text=True, timeout=60).stdout


def pages():
    return ["index.html"] + sorted(f"examples/{p.name}" for p in (SITE / "examples").glob("*.html"))


def check_lint():
    if not (ROOT / "node_modules").exists():
        return None
    r = subprocess.run(["npm", "run", "-s", "lint"], cwd=ROOT, capture_output=True, text=True)
    return [] if r.returncode == 0 else [l for l in (r.stdout + r.stderr).splitlines() if l.strip()][:40]


def check_rendered(browser, tmp):
    # Chrome writes boolean attributes as defer="", and the command palette is an ARIA
    # combobox on purpose (a native <select> can't filter as you type): .htmlvalidate-rendered.json
    out = tmp.parent.parent / "rendered"
    out.mkdir()
    for page in pages():
        (out / page.replace("/", "-")).write_text(
            run(browser, "--window-size=1200,900", "--dump-dom", (tmp / page).as_uri()))
    r = subprocess.run(["npx", "html-validate", "--config", ".htmlvalidate-rendered.json", *map(str, out.glob("*.html"))],
                       cwd=ROOT, capture_output=True, text=True)
    return [] if r.returncode == 0 else [l for l in r.stdout.splitlines() if l.strip()][:40]


def check_links():
    bad = []
    for page in pages():
        src = (SITE / page).read_text()
        for url in re.findall(r'(?:href|src)="([^"]+)"', src):
            if re.match(r"[a-z]+:|#|//", url):
                continue
            if not (SITE / page).parent.joinpath(url.split("#")[0].split("?")[0]).exists():
                bad.append(f"{page}: {url}")
    return bad


def frame(tmp, page, width, height, extra=""):
    # Headless Chrome won't make a window narrower than ~500px, so pages load in an iframe.
    (tmp / "__frame.html").write_text(
        f'<!DOCTYPE html><body style="margin:0"><iframe src="{page}" '
        f'style="width:{width}px;height:{height}px;border:0;display:block"></iframe>{extra}')
    return f"file://{tmp}/__frame.html"


def check_overflow(browser, tmp):
    bad = []
    for page in pages():
        inject(tmp, page, head='<script src="{up}__csp.js"></script>', body='<script src="{up}__overflow.js"></script>')
        for w in WIDTHS:
            url = frame(tmp, page, w, 900, '<pre id="r">?</pre><script>addEventListener("message",'
                        'function(e){document.getElementById("r").textContent=e.data||"ok"})</script>')
            m = re.search(r'<pre id="r">(.*?)</pre>', run(browser, "--window-size=1200,1000", "--dump-dom", url), re.S)
            res = html.unescape(m.group(1)) if m else "no result"
            if res != "ok":
                bad.append(f"{page} @{w}px: {res}")
        inject(tmp, page)
    return bad


def screenshots(browser, tmp, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for page in pages():
        inject(tmp, page, head='<link rel="stylesheet" href="{up}__freeze.css">')
        for w in SHOT_WIDTHS:
            name = f"{Path(page).stem}-{w}.png"
            run(browser, f"--window-size={w},3000", f"--screenshot={dest / name}", frame(tmp, page, w, 3000))


def check_diff(browser, tmp):
    base = OUT / "baseline"
    if not base.exists():
        return None
    if not shutil.which("magick"):
        return ["ImageMagick (magick) not found: skipped the screenshot diff"]
    screenshots(browser, tmp, OUT / "current")
    changed = []
    for b in sorted(base.glob("*.png")):
        c = OUT / "current" / b.name
        r = subprocess.run(["magick", "compare", "-metric", "AE", "-fuzz", "2%", b, c, OUT / f"diff-{b.name}"],
                           capture_output=True, text=True)
        px = r.stderr.split()[0] if r.stderr else "?"
        if px != "0":
            changed.append(f"{b.name}: {px} px differ (see .check/diff-{b.name})")
    return changed


def main():
    browser = chrome()
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t) / "web" / "forge"   # same folder names as the real site: forge.js shows them
        shutil.copytree(SITE, tmp)
        if "--baseline" in sys.argv:
            shutil.rmtree(OUT, ignore_errors=True)
            screenshots(browser, tmp, OUT / "baseline")
            print(f"Saved baseline screenshots of {len(pages())} pages in .check/baseline/")
            return
        failed = False
        lint = check_lint()
        if lint is None:
            print("lint: skipped (run npm install to enable)")
        if lint is not None:
            lint = [("lint", lint), ("rendered", check_rendered(browser, tmp))]
        for name, result in lint or ():
            print(f"{name}: {'ok' if not result else 'FAIL'}")
            for line in result:
                print("  " + line)
            failed |= bool(result)
        for name, result in (("links", check_links()), ("overflow + CSP", check_overflow(browser, tmp))):
            print(f"{name}: {'ok' if not result else 'FAIL'}")
            for line in result:
                print("  " + line)
            failed |= bool(result)
        diff = check_diff(browser, tmp)
        if diff is None:
            print("diff: no baseline (run with --baseline before a change)")
        else:
            print(f"diff: {'no changes' if not diff else 'changed (check these are wanted)'}")
            for line in diff:
                print("  " + line)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
