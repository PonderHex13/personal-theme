#!/usr/bin/env python3
"""Check the FORGE web pages (web/forge/index.html and web/forge/examples/*.html).

  tools/check.py              links, overflow, and a screenshot diff against the saved baseline
  tools/check.py --baseline   save screenshots as the new baseline (do this before a change)

Checks:
  links     every local href/src points to a file that exists
  overflow  nothing sticks out past the screen at 320, 375, 768 and 1440 px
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
FREEZE = ("<style>*,*::before,*::after{transition:none!important;animation:none!important;"
          "caret-color:transparent!important}.bp-carousel .bp-slide{opacity:0}"
          ".bp-carousel .bp-slide:first-child{opacity:1}</style>")

# Reports elements whose right edge is past the screen, unless a scrolling parent clips them.
OVERFLOW_JS = """<script>addEventListener("load",function(){setTimeout(function(){
var vw=document.documentElement.clientWidth,out=[];
document.querySelectorAll("body *").forEach(function(e){
  var r=e.getBoundingClientRect();
  if(!r.width||r.right<=vw+1||getComputedStyle(e).position==="fixed")return;
  for(var p=e.parentElement;p&&p!==document.body;p=p.parentElement)
    if(getComputedStyle(p).overflowX!=="visible"&&p.getBoundingClientRect().right<=vw+1)return;
  var k=e.tagName.toLowerCase()+(e.id?"#"+e.id:"")+(typeof e.className==="string"&&e.className.trim()?"."+e.className.trim().split(/\\s+/).join("."):"");
  if(out.indexOf(k)<0)out.push(k);
});
parent.postMessage(out.join(" "),"*")},300)})</script>"""


def chrome():
    for c in (os.environ.get("CHROME"), shutil.which("chromium"), shutil.which("chromium-browser"),
              shutil.which("google-chrome"), *sorted(glob.glob(os.path.expanduser(
                  "~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")), reverse=True)):
        if c and os.access(c, os.X_OK):
            return c
    sys.exit("No Chrome/Chromium found: set CHROME=/path/to/chrome")


def run(browser, *args):
    return subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                           "--run-all-compositor-stages-before-draw", "--virtual-time-budget=8000", *args],
                          capture_output=True, text=True, timeout=60).stdout


def pages():
    return ["index.html"] + sorted(f"examples/{p.name}" for p in (SITE / "examples").glob("*.html"))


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
        f = tmp / page
        f.write_text((SITE / page).read_text().replace("</body>", OVERFLOW_JS + "</body>", 1))
        for w in WIDTHS:
            url = frame(tmp, page, w, 900, '<pre id="r">?</pre><script>addEventListener("message",'
                        'function(e){document.getElementById("r").textContent=e.data||"ok"})</script>')
            m = re.search(r'<pre id="r">(.*?)</pre>', run(browser, "--window-size=1200,1000", "--dump-dom", url), re.S)
            res = html.unescape(m.group(1)) if m else "no result"
            if res != "ok":
                bad.append(f"{page} @{w}px: {res}")
        f.write_text((SITE / page).read_text())
    return bad


def screenshots(browser, tmp, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for page in pages():
        (tmp / page).write_text((SITE / page).read_text().replace("</head>", FREEZE + "</head>", 1))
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
        for name, result in (("links", check_links()), ("overflow", check_overflow(browser, tmp))):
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
