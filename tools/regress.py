#!/usr/bin/env python3
"""Regression checks for the app and the website. Run them before each release.

    python3 tools/regress.py host                  build, lint, generators, path limit, repo hygiene
    python3 tools/regress.py web                   the website in headless Firefox
    python3 tools/regress.py device [SERIAL...]    the app and its home-screen widgets on each device
    python3 tools/regress.py all [SERIAL...]       all of the above

device checks every adb device when no serial is given. It installs the release APK (--apk FILE for
another, --no-install to keep what is there), opens every face's page, then looks at every
home-screen page: each of our widgets must be drawn by the app and, unless it shows no seconds,
change within two seconds. --pin first adds a widget for each face that has none on the device.

Screenshots and results.json go to build/regress/ (--out DIR for elsewhere). The exit code is 0
only when every check passed.

Machine settings come from the environment or from tools/regress.local.json (not tracked):

    {"adb": "/path/to/adb", "java_home": "/path/to/jdk-17", "python": "/path/to/venv/bin/python",
     "private": ["regex", ...], "banned": ["word", ...]}

"private" and "banned" are patterns no tracked text file may contain: personal names, machine
paths, brand names. They stay in the local file so the repo doesn't spell them out. Without the
file, adb comes from PATH or local.properties' sdk.dir, Java from JAVA_HOME, and the generators run
with .venv/bin/python if it exists. The generators need fonttools, pillow, numpy, scipy and
cairocffi (tools/requirements.txt).
"""
import argparse
import glob
import hashlib
import http.server
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = "io.github.rijumone.wristless"
MINUTE_ONLY = {"Duo"}       # faces without seconds: they may not change between two screenshots
RESULTS = []


# --- settings -------------------------------------------------------------------------------------------

def local_settings():
    p = os.path.join(REPO, "tools", "regress.local.json")
    return json.load(open(p)) if os.path.exists(p) else {}


LOCAL = local_settings()


def adb_path():
    if os.environ.get("ADB") or LOCAL.get("adb"):
        return os.environ.get("ADB") or LOCAL["adb"]
    if shutil.which("adb"):
        return shutil.which("adb")
    props = os.path.join(REPO, "local.properties")
    if os.path.exists(props):
        m = re.search(r"^sdk\.dir=(.*)$", open(props).read(), re.M)
        if m:
            return os.path.join(m.group(1).strip(), "platform-tools", "adb")
    return "adb"


def gen_python():
    if os.environ.get("REGRESS_PYTHON") or LOCAL.get("python"):
        return os.environ.get("REGRESS_PYTHON") or LOCAL["python"]
    venv = os.path.join(REPO, ".venv", "bin", "python")
    return venv if os.path.exists(venv) else sys.executable


def faces():
    """[(name, provider class)] in the app's order, read from Face.java and strings.xml."""
    src = os.path.join(REPO, "app/src/main/java/io/github/rijumone/wristless")
    names = dict(re.findall(r'<string name="(face_\w+)">([^<]*)</string>',
                            open(os.path.join(REPO, "app/src/main/res/values/strings.xml")).read()))
    face = open(os.path.join(src, "Face.java")).read()
    return [(names[s], p) for s, p in re.findall(r"\w+\(R\.string\.(face_\w+), R\.string\.\w+, (\w+)\.class", face)]


# --- reporting ------------------------------------------------------------------------------------------

def check(name, ok, detail=""):
    RESULTS.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""), flush=True)


def skip(name, why):
    RESULTS.append({"check": name, "ok": True, "skipped": why})
    print(f"SKIP {name}  ({why})", flush=True)


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace", **kw)


# --- host -----------------------------------------------------------------------------------------------

def host(out):
    env = dict(os.environ)
    if LOCAL.get("java_home") and not os.environ.get("JAVA_HOME"):
        env["JAVA_HOME"] = LOCAL["java_home"]
    r = run(["./gradlew", ":app:assembleRelease", ":app:assembleDebug", ":app:lintRelease", "-q"], cwd=REPO, env=env)
    check("release and debug build, lint run", r.returncode == 0, r.stderr.strip()[-300:])
    report = os.path.join(REPO, "app/build/reports/lint-results-release.txt")
    errors = re.findall(r"^\S+: Error: .*$", open(report).read(), re.M) if os.path.exists(report) else ["no report"]
    check("lint: no errors", not errors, "; ".join(errors)[:400])

    py = gen_python()
    before = tracked_state()
    failed = []
    for gen in sorted(glob.glob(os.path.join(REPO, "tools/gen_*.py"))):
        if gen.endswith("gen_lcd_font.py"):
            continue                # builds the fonts from sources outside the repo
        r = run([py, gen], cwd=REPO)
        if r.returncode:
            failed.append(os.path.basename(gen) + ": " + r.stderr.strip()[-200:])
    check("every generator runs", not failed, "; ".join(failed))
    after = tracked_state()
    changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
    check("generators reproduce the checked-in files", not changed, ", ".join(changed[:10]))

    longest, where = 0, ""
    for xml in glob.glob(os.path.join(REPO, "app/src/main/res/drawable*/*.xml")):
        for d in re.findall(r'android:pathData="([^"]*)"', open(xml).read()):
            if len(d) > longest:
                longest, where = len(d), os.path.basename(xml)
    check("vector paths under the 32K limit", longest < 32767, f"longest {longest} in {where}")

    files = run(["git", "ls-files"], cwd=REPO).stdout.split()
    paths = re.compile(r"/home/[a-z_][\w.-]*/|/Users/[A-Za-z][\w.-]*/|/media/[a-z_][\w.-]*/|/tmp/claude-")
    private = re.compile("|".join(LOCAL.get("private", [])), re.I) if LOCAL.get("private") else None
    banned = re.compile(r"\b(" + "|".join(map(re.escape, LOCAL["banned"])) + r")\b", re.I) if LOCAL.get("banned") else None
    leaks = []
    for f in files:
        p = os.path.join(REPO, f)
        if f == "tools/regress.py" or not os.path.isfile(p):
            continue
        try:
            s = open(p, encoding="utf-8").read()
        except UnicodeDecodeError:
            continue                # binary
        m = paths.search(s) or (private and private.search(s))
        if m:
            leaks.append(f"{f}: '{m.group(0)}'")
        m = banned and not f.startswith(("tools/fonts/", "gradlew")) and banned.search(s)
        if m:
            leaks.append(f"{f}: '{m.group(0)}'")
    check("no machine paths" + (", private details" if private else "") + (" or banned names" if banned else "")
          + " in tracked files", not leaks, "; ".join(leaks[:8]))
    if not (private and banned):
        skip("private details and banned names", "no 'private'/'banned' lists in tools/regress.local.json")
    secrets = [f for f in files if re.search(r"(\.jks|\.keystore|\.p12|keystore\.properties|local\.properties|"
                                             r"\.secret|regress\.local\.json)$", f)]
    check("no keystores or local settings tracked", not secrets, ", ".join(secrets))


def tracked_state():
    out = {}
    for line in run(["git", "ls-files", "-s"], cwd=REPO).stdout.splitlines():
        path = line.split("\t", 1)[1]
        p = os.path.join(REPO, path)
        if os.path.isfile(p):
            data = open(p, "rb").read()
            if path == "docs/watches-data.js":     # each generator rewrites its own line: order doesn't matter
                data = b"\n".join(sorted(data.splitlines()))
            out[path] = hashlib.sha1(data).hexdigest()
    return out


# --- device ---------------------------------------------------------------------------------------------

class Device:
    def __init__(self, serial):
        self.serial = serial
        self.adb_bin = adb_path()

    def adb(self, *a, timeout=180):
        return run([self.adb_bin, "-s", self.serial, *a], timeout=timeout)

    def sh(self, *a, timeout=60):
        return self.adb("shell", *a, timeout=timeout).stdout

    def png(self):
        from PIL import Image
        data = subprocess.run([self.adb_bin, "-s", self.serial, "exec-out", "screencap", "-p"],
                              capture_output=True, timeout=60).stdout
        return Image.open(io.BytesIO(data)).convert("RGB")

    def nodes(self):
        self.sh("uiautomator", "dump", "/sdcard/regress.xml")
        xml = self.sh("cat", "/sdcard/regress.xml")
        out = []
        for m in re.finditer(r"<node ([^>]*?)/?>", xml):
            a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
            out.append((a, list(map(int, re.findall(r"-?\d+", a.get("bounds", "0,0,0,0"))))))
        return out

    def size(self):
        w, h = re.findall(r"(\d+)x(\d+)", self.sh("wm", "size"))[-1]
        return int(w), int(h)

    def tap(self, b):
        self.sh("input", "tap", str((b[0] + b[2]) // 2), str((b[1] + b[3]) // 2))

    def home(self):
        for _ in range(2):          # the second press leaves the launcher on its first page
            self.sh("input", "keyevent", "HOME")
            time.sleep(1.5)

    def open_app(self):
        self.sh("am", "start", "-W", "-f", "0x14000000", "-n", f"{PKG}/.MainActivity")
        time.sleep(2)
        w, h = self.size()
        self.sh("input", "swipe", str(w // 2), str(h // 4), str(w // 2), str(h * 3 // 4), "200")    # top of the list
        time.sleep(0.5)

    def tap_text(self, text, tries=10):
        w, h = self.size()
        for _ in range(tries):
            for a, b in self.nodes():
                if a.get("text") == text and b[3] > b[1]:
                    self.tap(b)
                    return True
            if tries > 1:
                self.sh("input", "swipe", str(w // 2), str(h * 3 // 4), str(w // 2), str(h // 3), "500")
                time.sleep(1)
        return False

    def pinned_providers(self):
        widgets = self.sh("dumpsys", "appwidget").split("Widgets:", 1)[-1].split("Hosts:", 1)[0]
        return re.findall(rf"provider=ProviderId\{{[^}}]*?ComponentInfo\{{{re.escape(PKG)}/[\w.]*?(\w+)\}}", widgets)

    def pin(self, face):
        """Opens the face's page and accepts the launcher's dialog: one widget, then home."""
        self.home()
        self.open_app()
        ok = self.tap_text(face)
        time.sleep(2.5)
        ok = ok and self.tap_text("Add to home screen", tries=2)
        time.sleep(2)
        for _ in range(8):
            nodes = self.nodes()
            ours = [b for a, b in nodes if a.get("package") == PKG and a.get("text") == "Add anyway" and b[3] > b[1]]
            if ours:                # the app's own question when alarms aren't allowed
                self.tap(ours[0])
                time.sleep(2)
                continue
            launcher = [(a.get("text", "").lower(), b) for a, b in nodes if a.get("package") != PKG]
            btn = [b for t, b in launcher if t in ("add to home screen", "add automatically", "add") and b[3] > b[1]]
            if btn:
                self.tap(btn[0])
                break
            if any(t == "add to home screen" for t, b in launcher):
                w, h = self.size()  # Pixel Launcher's sheet reports no bounds for its buttons: the right one
                self.sh("input", "tap", str(int(w * 0.73)), str(int(h * 0.913)))
                break
            time.sleep(1)
        else:
            ok = False
        time.sleep(3)
        self.home()
        return ok


def device(serial, out, apk, install, pin):
    from PIL import ImageChops
    out = os.path.join(out, serial.replace(":", "_"))
    os.makedirs(out, exist_ok=True)
    d = Device(serial)
    tag = f"[Android {d.sh('getprop', 'ro.build.version.release').strip()} {serial}]"
    print(tag)
    face_list = faces()
    names = [n for n, _ in face_list]

    if install:
        r = d.adb("install", "-r", apk)
        check(f"{tag} install", "Success" in r.stdout, (r.stdout + r.stderr).strip()[-200:])
    d.adb("logcat", "-c")

    if pin:
        have = set(d.pinned_providers())
        missing = [n for n, p in face_list if p not in have]
        failed = [n for n in missing if not d.pin(n)]
        check(f"{tag} pin a widget for each face that had none", not failed,
              ("added " + ", ".join(missing) if missing else "none missing") + ("; failed " + ", ".join(failed) if failed else ""))

    d.home()
    broken = []
    for i, face in enumerate(names):
        d.open_app()
        if not d.tap_text(face):
            broken.append(face + " (not listed)")
            continue
        time.sleep(2.5)
        texts = [a.get("text") for a, b in d.nodes()]
        if face in texts and "Add to home screen" in texts:
            d.png().save(os.path.join(out, f"app_{i:02d}_{face.replace(' ', '_')}.png"))
        else:
            broken.append(face + " (page)")
        d.sh("input", "keyevent", "BACK")
        time.sleep(1)
    check(f"{tag} all {len(names)} faces listed and their pages open", not broken, ", ".join(broken))

    d.home()
    w, h = d.size()
    seen, broken, frozen, last = {}, [], [], None
    for page in range(10):
        nodes = d.nodes()
        widgets = [(a.get("content-desc"), b) for a, b in nodes if a.get("class", "").endswith("AppWidgetHostView")]
        if widgets == last:
            break                   # the swipe didn't move: the last page was already checked
        last = widgets
        texts = " ".join(a.get("text", "") for a, b in nodes)
        m = re.search(r"(Can.t load|Couldn.t load|Problem loading) widget", texts, re.I)
        if m:
            broken.append(f"page {page + 1}: '{m.group(0)}'")
        ours = [(n, b) for n, b in widgets if n in names]
        if ours:
            a = d.png()
            time.sleep(2.2)
            b = d.png()
            a.save(os.path.join(out, f"home_{page + 1}.png"))
            for name, box in ours:
                inside = [n for n, nb in nodes if n.get("package") == PKG and nb[0] >= box[0] - 2 and nb[2] <= box[2] + 2
                          and nb[1] >= box[1] - 2 and nb[3] <= box[3] + 2]
                if not inside:
                    broken.append(f"{name}: no app views inside the widget")
                if ImageChops.difference(a.crop(box), b.crop(box)).getbbox() is None and name not in MINUTE_ONLY:
                    frozen.append(name)
                seen[name] = seen.get(name, 0) + 1
        d.sh("input", "swipe", str(w * 4 // 5), str(h // 2), str(w // 5), str(h // 2), "300")
        time.sleep(2)
    d.home()
    check(f"{tag} widgets on the home screen", bool(seen), ", ".join(f"{k} x{v}" for k, v in seen.items()) or
          "none: add some, or run with --pin")
    check(f"{tag} widgets drawn by the app, none failing to load", not broken, "; ".join(broken))
    check(f"{tag} every widget with seconds moves", not frozen, ", ".join(frozen))

    # The crash buffer holds only crashes; the system's own warnings that merely name the app don't count.
    log = d.adb("logcat", "-d", "-b", "crash").stdout
    crashes = [l for l in log.splitlines() if PKG in l]
    check(f"{tag} no crashes of the app in logcat", not crashes, " | ".join(crashes[:4])[:400])


def devices():
    out = run([adb_path(), "devices"]).stdout.splitlines()[1:]
    return [l.split()[0] for l in out if l.strip().endswith("\tdevice")]


# --- web ------------------------------------------------------------------------------------------------

WEB_TEST = """<!doctype html><meta charset=utf-8><body style="margin:0;font:22px monospace;background:#fff">
<div id=r>running</div><iframe id=f src="index.html" style="width:1440px;height:900px;border:0"></iframe>
<img src=slow?6 style="position:fixed;width:1px">
<script>
const APP = %s;
const f = document.getElementById('f'), out = [], bad = [];
f.addEventListener('load', () => {
  const w = f.contentWindow, doc = f.contentDocument;
  w.addEventListener('error', e => bad.push('script error: ' + e.message));
  try {
    const count = s => doc.querySelectorAll(s).length;
    const n = {pills: count('.hero-pill'), cards: count('article.cards-item'), dots: count('.stage-dot'),
               'mobile nav': count('#mobileDeckNav .cards-mobile-nav__item')};
    for (const [k, v] of Object.entries(n)) if (v !== APP.length) bad.push(k + ': ' + v + ', the app has ' + APP.length);
    out.push(Object.entries(n).map(([k, v]) => k + ' ' + v).join(', '));
    const titles = [...doc.querySelectorAll('.cards-item-title')].map(t => t.textContent.trim());
    const missing = APP.filter(a => !titles.includes(a)), extra = titles.filter(t => !APP.includes(t));
    if (missing.length || extra.length) bad.push('cards differ from the app: missing ' + missing + '; extra ' + extra);
    const idx = [...doc.querySelectorAll('article.cards-item')].map(c => c.dataset.index).join(',');
    if (idx !== [...Array(n.cards).keys()].join(',')) bad.push('card indexes out of order: ' + idx);
    for (const pill of doc.querySelectorAll('.hero-pill')) {
      const key = pill.dataset.face, name = pill.textContent.trim();
      pill.click();
      if (!doc.querySelector('svg[data-watch-face="' + key + '"]')) bad.push(name + ': no watch drawn');
      const btn = doc.querySelector('.js-open-customizer[data-face="' + key + '"]');
      if (!btn) { bad.push(name + ': no customiser button'); continue; }
      btn.click();
      if (doc.getElementById('custDialogTitle').textContent.trim() !== name) bad.push(name + ': customiser title wrong');
      if (!doc.querySelector('#custWatchFrame svg[data-watch-face]')) bad.push(name + ': customiser draws no watch');
      if (!doc.querySelector('#custTextFields input, #custColorFields input')) bad.push(name + ': customiser has no fields');
      doc.getElementById('customizerCloseBtn').click();
    }
  } catch (e) { bad.push('exception: ' + e); }
  document.getElementById('r').textContent = (bad.length ? 'FAIL ' + bad.join(' | ') : 'OK ') + ' / ' + out.join(' | ');
  fetch('result', {method: 'POST', body: JSON.stringify({bad, out})});
});
</script>"""


class Site(http.server.SimpleHTTPRequestHandler):
    result = None

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.startswith("/slow?"):  # holds the page's load event, so the screenshot waits for the tests
            time.sleep(float(self.path.split("?")[1]))
            self.send_response(204)
            self.end_headers()
        else:
            super().do_GET()

    def do_POST(self):
        Site.result = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(204)
        self.end_headers()


def web(out):
    out = os.path.join(out, "web")
    os.makedirs(out, exist_ok=True)
    firefox = shutil.which("firefox")
    if not firefox:
        skip("website", "firefox not found")
        return
    names = [n for n, _ in faces()]
    site = tempfile.mkdtemp(prefix="site-")
    profile = tempfile.mkdtemp(prefix="ff-")
    shutil.copytree(os.path.join(REPO, "docs"), site, dirs_exist_ok=True)
    open(os.path.join(site, "regress.html"), "w").write(WEB_TEST % json.dumps(names))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), lambda *a: Site(*a, directory=site))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/"

    def shot(name, page, size="1440,900"):
        run(["timeout", "120", firefox, "--headless", "--no-remote", "--profile", profile, "--window-size", size,
             "--screenshot", os.path.join(out, name), base + page])

    try:
        shot("checks.png", "regress.html", "1440,1000")
        res = Site.result
        check("website: counts and card names match the app, every face draws, every customiser opens",
              res is not None and not res["bad"],
              "no result from the page" if res is None else "; ".join(res["bad"] or res["out"])[:500])
        shot("hero.png", "index.html")
        shot("mobile.png", "index.html", "390,844")
        shot("privacy.png", "privacy.html")
        index = open(os.path.join(site, "index.html")).read()
        n = len(re.findall(r'<article class="cards-item', index))
        for i in range(n):          # each card where the deck's own jump puts it
            page = index.replace("</body>", "<script>document.documentElement.style.scrollBehavior='auto';"
                                 "addEventListener('DOMContentLoaded',()=>{const r=document.querySelector('.deck-runway');"
                                 "const t=r.getBoundingClientRect().top+scrollY;"
                                 f"scrollTo({{top:t+{i}*(r.offsetHeight-innerHeight)/{max(n - 1, 1)},behavior:'instant'}})}})"
                                 "</script><img src=slow?3 style='position:fixed;width:1px'></body>")
            open(os.path.join(site, f"deck{i}.html"), "w").write(page)
            # Firefox's screenshot of a top-level page is taken from the top; inside a frame the scroll holds
            open(os.path.join(site, f"card{i}.html"), "w").write(
                f"<body style=margin:0><iframe src=deck{i}.html style='width:1440px;height:900px;border:0'></iframe>")
            shot(f"card_{i + 1:02d}.png", f"card{i}.html")
        shots = [os.path.join(out, f"card_{i + 1:02d}.png") for i in range(n)]
        check("website: every card screenshot taken", all(os.path.exists(s) for s in shots), f"{n} cards in {out}")
    finally:
        server.shutdown()
        shutil.rmtree(site, ignore_errors=True)
        shutil.rmtree(profile, ignore_errors=True)


# --- main -----------------------------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["host", "web", "device", "all"])
    ap.add_argument("serials", nargs="*", help="adb serials for device and all (default: every connected device)")
    ap.add_argument("--out", default=os.path.join(REPO, "build", "regress"))
    ap.add_argument("--apk", default=os.path.join(REPO, "app/build/outputs/apk/release/app-release.apk"))
    ap.add_argument("--no-install", dest="install", action="store_false")
    ap.add_argument("--pin", action="store_true", help="add a widget for each face missing from the device")
    args = ap.parse_args()
    if args.mode in ("device", "all"):
        try:
            import PIL  # noqa: F401  the device checks compare screenshots
        except ImportError:
            py = gen_python()
            if os.path.abspath(py) == os.path.abspath(sys.executable):
                sys.exit("The device checks need Pillow: pip install -r tools/requirements.txt")
            os.execv(py, [py, os.path.abspath(__file__), *sys.argv[1:]])
    os.makedirs(args.out, exist_ok=True)
    started = time.time()

    if args.mode in ("host", "all"):
        host(args.out)
    if args.mode in ("web", "all"):
        web(args.out)
    if args.mode in ("device", "all"):
        serials = args.serials or devices()
        if not serials:
            check("devices", False, "no adb device connected")
        for s in serials:
            try:
                device(s, args.out, args.apk, args.install, args.pin)
            except Exception as e:  # one device failing shouldn't hide the others' results
                check(f"[{s}] device run", False, repr(e)[:300])

    failed = [r for r in RESULTS if not r["ok"]]
    commit = run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO).stdout.strip()
    json.dump({"commit": commit, "date": time.strftime("%Y-%m-%d %H:%M"), "results": RESULTS},
              open(os.path.join(args.out, f"results_{args.mode}.json"), "w"), indent=1)
    print(f"\n{len(RESULTS) - len(failed)} passed, {len(failed)} failed in {time.time() - started:.0f} s "
          f"(commit {commit}); results in {args.out}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
