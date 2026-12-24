"""A real call on the private Jitsi Meet server, with a real LibreOffice presentation in it. Two hidden displays: the guest who presents has one,
the viewer whose screen is filmed has the other. Runs inside quiet.sh, so nothing is heard."""
import base64, json, os, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
from Xlib import X, XK, display
from Xlib.ext import xtest

W = Path(__file__).resolve().parent
ROOM = "http://localhost:8123/WeeklyMeeting"
VIEW, SHOW = os.environ["VIEW"], os.environ["SHOW"]
plan = json.loads((W / "say/plan.json").read_text())
MIC = """(() => { const real = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices); let ctx, dest;
const ready = () => { if (!ctx) { ctx = new AudioContext({sampleRate: 48000}); dest = ctx.createMediaStreamDestination(); const n = ctx.createBuffer(1, 48000, 48000), d = n.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = (Math.random() - 0.5) * 0.0006; const s = ctx.createBufferSource(); s.buffer = n; s.loop = true; s.connect(dest); s.start(); } };
window.__say = async b => { ready(); const raw = Uint8Array.from(atob(b), c => c.charCodeAt(0)); const buf = await ctx.decodeAudioData(raw.buffer); const s = ctx.createBufferSource(); s.buffer = buf; s.connect(dest); s.start(); };
navigator.mediaDevices.getUserMedia = async c => { const out = new MediaStream(); if (c.video) (window.__camera ? await window.__camera() : await real({video: c.video})).getVideoTracks().forEach(t => out.addTrack(t));
  if (c.audio) { ready(); out.addTrack(dest.stream.getAudioTracks()[0].clone()); } return out; }; })()"""
CAMERA = """window.__camera = async () => { if (!window.__cam) { const v = document.createElement('video'); v.muted = v.loop = true; v.src = URL.createObjectURL(await (await fetch('data:video/webm;base64,%s')).blob());
  v.style.cssText = 'position:fixed;left:0;top:0;width:2px;height:2px;opacity:0.01;z-index:9999'; document.documentElement.append(v); await v.play(); window.__cam = v.captureStream(24); } return new MediaStream(window.__cam.getVideoTracks().map(t => t.clone())); };
navigator.mediaDevices.enumerateDevices = async () => [{kind: 'videoinput', deviceId: 'camera', label: 'Camera', groupId: '1'}, {kind: 'audioinput', deviceId: 'mic', label: 'Microphone', groupId: '1'}, {kind: 'audiooutput', deviceId: 'default', label: 'Speakers', groupId: '1'}];"""
COMMON = ["--autoplay-policy=no-user-gesture-required", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", "--disable-background-timer-throttling", "--no-first-run",
          "--no-default-browser-check", "--disable-gpu", "--password-store=basic", "--disable-features=Translate,WebRtcHideLocalIpsWithMdns", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1"]
QUIET = "&config.notifications=[]&config.disableInitialGUM=false&config.disableDeepLinking=true&interfaceConfig.SHOW_JITSI_WATERMARK=false&config.analytics.disabled=true"


def address(name, video=True, audio=True, more=""):
    return f'{ROOM}#userInfo.displayName="{name}"&config.startWithVideoMuted={str(not video).lower()}&config.startWithAudioMuted={str(not audio).lower()}{QUIET}{more}'


class Call:
    def __init__(self, scale=2, size=(960, 618), at=(70, 44)):
        self.p = sync_playwright().start()
        self.guests, self.open = {}, []
        self.show = subprocess.Popen(["libreoffice", f"-env:UserInstallation=file://{W}/show/lo", "--norestore", "--nologo", "--show", str(W / "show/Release 2.4.fodp")], env={**os.environ, "DISPLAY": SHOW},
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for name in ("Ellie", "Rex", "Victor"):
            presents = name == "Ellie"
            c = self.p.chromium.launch_persistent_context(str(W / f"profiles/{name}"), headless=not presents, env={**os.environ, "DISPLAY": SHOW}, viewport={"width": 800, "height": 500}, permissions=["camera", "microphone"], ignore_default_args=["--enable-automation"],
                args=[*COMMON, "--mute-audio", *(["--auto-select-desktop-capture-source=Presenting"] if presents else ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream=fps=24", f"--use-file-for-fake-video-capture={W}/films/{name.lower()}.mjpeg"])])
            c.add_init_script((CAMERA % base64.b64encode((W / "films/ellie-cam.webm").read_bytes()).decode() if presents else "") + MIC)
            g = c.pages[0]
            if os.environ.get("LOUD"):
                g.on("console", lambda m, name=name: m.type in ("error", "warning") and print(name, m.text[:260], flush=True))
            g.goto(address(name, more="&interfaceConfig.SHOW_JITSI_WATERMARK=false"))
            self.guests[name] = g
            self.open.append(c)
            print("joined", name, flush=True)
        self.size, self.at, self.scale = size, at, scale

    def view(self, dark=True):
        """The viewer's own window."""
        w, h = self.size
        c = self.p.chromium.launch_persistent_context(str(W / f"profiles/Sam-{'dark' if dark else 'light'}"), headless=False, env={**os.environ, "DISPLAY": VIEW, "XDG_CONFIG_HOME": str(W / "gtk")}, no_viewport=True, color_scheme="dark" if dark else "light", permissions=["camera", "microphone"],
            ignore_default_args=["--enable-automation", "--mute-audio", "--hide-scrollbars"], args=[*COMMON, "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", f"--app={address('Sam', video=False, audio=False)}", f"--window-size={w},{h}", f"--window-position={self.at[0]},{self.at[1]}", f"--force-device-scale-factor={self.scale}", *(["--force-dark-mode"] if dark else [])])
        self.open.append(c)
        self.viewer = c.pages[0]
        self.viewer.wait_for_function("window.APP && APP.conference && APP.conference.isJoined && APP.conference.isJoined()", timeout=12000)
        return self.viewer

    def share(self):
        g = self.guests["Ellie"]
        g.wait_for_function("window.APP && APP.conference.isJoined && APP.conference.isJoined()", timeout=12000)
        g.mouse.move(400, 300)
        g.locator('[aria-label="Start sharing your screen"], [aria-label*="sharing your screen"]').first.click(timeout=15000)

    def key(self, name, on=SHOW):
        d = display.Display(on)
        code = d.keysym_to_keycode(XK.string_to_keysym(name))
        for what in (X.KeyPress, X.KeyRelease):
            xtest.fake_input(d, what, code)
            d.sync()
            time.sleep(0.04)
        d.close()

    def talk(self, lines=None, tick=lambda: None):
        """Everybody says their lines, and the slides move with them."""
        begun, slide = time.monotonic(), 1
        for i, l in enumerate(plan[:lines]):
            while time.monotonic() - begun < l["at"]:
                tick()
                self.viewer.wait_for_timeout(30)
            if l["slide"] != slide:
                slide = l["slide"]
                self.key("Next")
            print(f"{time.monotonic() - begun:.1f} {l['who']}: {l['text'][:50]}", flush=True)
            self.guests[l["who"]].evaluate("b => { __say(b) }", base64.b64encode((W / f"say/{i}.wav").read_bytes()).decode())
        while time.monotonic() - begun < plan[: lines][-1]["at"] + plan[: lines][-1]["seconds"] + 1:
            tick()
            self.viewer.wait_for_timeout(30)

    def end(self):
        for c in self.open:
            try:
                c.close()
            except Exception as e:
                print(e)
        self.p.stop()
        os.killpg(self.show.pid, 15)


if __name__ == "__main__":  # a look at the call alone
    call = Call()
    try:
        call.view(dark=os.environ["LOOK"] == "dark")
        call.share()
        call.viewer.wait_for_timeout(9000)
        shot = lambda n, on: subprocess.run(["import", "-display", on, "-window", "root", str(W / f"look-{n}.png")])
        shot("show", SHOW); shot("view", VIEW)
        call.talk(2)
        shot("view2", VIEW)
        call.guests["Rex"].screenshot(path=str(W / "look-rex.png"))
    except Exception as e:
        print("FAILED", str(e)[:300])
        for n, g in {**call.guests, "Sam": getattr(call, "viewer", None)}.items():
            if g: print(n, g.url[:60], g.evaluate("[!!window.APP, document.title, document.body.innerText.slice(0,300), !!(window.APP&&APP.conference&&APP.conference._room), window.isSecureContext]"))
        for n, on in (("show", SHOW), ("view", VIEW)): subprocess.run(["import", "-display", on, "-window", "root", str(W / f"look-{n}.png")])
    finally:
        call.end()
