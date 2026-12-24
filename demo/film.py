"""Films LibreWispr while it takes notes of the call. film.py [LINES]   LOOK=light|dark"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from Xlib import X, XK, display
from Xlib.ext import xtest
from call import Call, W, VIEW
LOOK, REPO = os.environ["LOOK"], Path(os.environ["APP"])
lines = int(sys.argv[1]) if len(sys.argv) > 1 else None
tmp = Path(tempfile.mkdtemp(prefix="film-")); out = W / f"out-{LOOK}"; shutil.rmtree(out, ignore_errors=True); out.mkdir()
(tmp / "sotto").mkdir(); (tmp / "librewispr").mkdir(); (tmp / "mic.pcm").write_bytes(b"\0" * 32000 * 200)
config = {"setup_done": True, "sound": "off", "sounds": False, "language": "en", "stt_source": "builtin", "stt_local": "cohere", "cleanup": False, "learn": False, "name": "Sam", "theme": LOOK, "hotkey": "Control_R", "capture_known": ["lecture", "meeting"],
          "llm_source": "builtin", "llm_local": "text-edit-2b", "notes_model": "qwen3.5-4b", "capture": {"meeting": {"screen": True, "sound": True, "voice": False, "everything": False}}, "capture_folder": str(tmp / "Documents"),
          "mic_command": f"{sys.executable} {REPO}/tests/tools/fake_mic.py {tmp}/mic.pcm"}
for f in ("sotto", "librewispr"): (tmp / f / "config.json").write_text(json.dumps(config))
size = subprocess.run(["xdpyinfo", "-display", VIEW], capture_output=True, text=True).stdout.split("dimensions:")[1].split()[0]
back = subprocess.Popen([str(REPO / ".venv/bin/python"), str(W / "desktop.py"), LOOK], env={**os.environ, "DISPLAY": VIEW, "QT_QPA_PLATFORM": "xcb"})
env = {**os.environ, "DISPLAY": VIEW, "QT_SCALE_FACTOR": "2", "QT_QPA_PLATFORM": "xcb", "SOTTO_DEBUG": "1", "SOTTO_MODELS": os.environ["MODELS"], **{f"XDG_{v}_HOME": str(tmp) for v in ("CONFIG", "DATA", "CACHE")}}
app = subprocess.Popen([str(REPO / ".venv/bin/sotto"), "run", "--hidden"], env=env, stdout=open(tmp / "log", "w"), stderr=subprocess.STDOUT)
d = display.Display(VIEW); S = 2; events = []
def key(name, down): xtest.fake_input(d, X.KeyPress if down else X.KeyRelease, d.keysym_to_keycode(XK.string_to_keysym(name))); d.sync()
def move_keys():
    key("Control_R", True); time.sleep(0.15); key("n", True); time.sleep(0.06); key("n", False); time.sleep(0.08); key("Control_R", False)
here = [900, 560]
def glide(x, y, seconds=0.8):
    a, b = here; t0 = time.monotonic()
    while (t := min(1, (time.monotonic() - t0) / seconds)) < 1:
        e = t * t * (3 - 2 * t); xtest.fake_input(d, X.MotionNotify, x=int((a + (x - a) * e) * S), y=int((b + (y - b) * e) * S)); d.sync(); time.sleep(0.012)
    here[:] = x, y; xtest.fake_input(d, X.MotionNotify, x=int(x * S), y=int(y * S)); d.sync()
def click():
    for what in (X.ButtonPress, X.ButtonRelease): xtest.fake_input(d, what, 1); d.sync(); time.sleep(0.07)
def mark(what): events.append((what, round(time.monotonic() - t0, 2))); print(*events[-1], flush=True)
def shot(n): subprocess.run(["import", "-display", VIEW, "-window", "root", str(out / f"{n}.png")])
def wait(cond, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if got := cond(): return got
        call.viewer.wait_for_timeout(100)
def button():
    """The middle of the gold button on the message above the pill."""
    import numpy as np; from PIL import Image
    a = np.asarray(Image.open(out / "ready.png").convert("RGB")).astype(int); part = a[int(a.shape[0] * 0.8):, 700:1500]
    y, x = np.nonzero((abs(part - np.array([0xFF, 0xDB, 0x80])).sum(2) < 60)); print("gold:", len(x), x.min(initial=0), x.max(initial=0), flush=True)
    return ((x.mean() + 700) / S, (y.mean() + int(a.shape[0] * 0.8)) / S) if len(x) > 40 else (640, 694)
call, film, t0 = None, None, time.monotonic()
try:
    call = Call(); call.view(dark=True); call.share()
    glide(560, 700, 0.1); call.viewer.wait_for_timeout(9000)
    film = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "x11grab", "-framerate", "30", "-video_size", size, "-draw_mouse", "1", "-i", VIEW, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", str(out / "film.mkv")], stdin=subprocess.PIPE)
    time.sleep(1); t0 = time.monotonic() - 1
    glide(610, 520); mark("pointer"); call.viewer.wait_for_timeout(700)
    move_keys(); mark("start"); call.viewer.wait_for_timeout(900); shot("start")
    begun, seen = time.monotonic(), set()
    def tick():
        for at in (8, 20, 30):
            if time.monotonic() - begun > at and at not in seen: seen.add(at); shot(f"at-{at}")
    call.talk(lines, tick); mark("said"); move_keys(); mark("stop"); call.viewer.wait_for_timeout(900); shot("stop")
    log = lambda: (tmp / "log").read_text(errors="replace")
    file = wait(lambda: next((f for f in (tmp / "Documents").glob("*.md") if "## Notes" in f.read_text()), None), 260); mark("written")
    call.viewer.wait_for_timeout(700); shot("ready")
    glide(*button()); mark("at the button"); time.sleep(0.25); click(); mark("click")
    call.viewer.wait_for_timeout(1500); shot("open"); call.viewer.wait_for_timeout(2500)
    glide(560, 460, 0.6)
    for _ in range(int(os.environ.get("SCROLL", "9"))):
        xtest.fake_input(d, X.ButtonPress, 5); xtest.fake_input(d, X.ButtonRelease, 5); d.sync(); call.viewer.wait_for_timeout(110)
    call.viewer.wait_for_timeout(2500); shot("scrolled"); mark("end")
finally:
    if film: film.communicate(b"q", timeout=20)
    (out / "events.json").write_text(json.dumps(events)); shutil.copy(tmp / "log", out / "log")
    for f in (tmp / "Documents").rglob("*") if (tmp / "Documents").exists() else []: f.is_file() and shutil.copy(f, out)
    app.terminate(); back.terminate()
    try: app.wait(15)
    except subprocess.TimeoutExpired: app.kill()
    if call: call.end()
    shutil.rmtree(tmp, ignore_errors=True)
