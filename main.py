import os, sys, math, random, socket, json
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle, Ellipse
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window

FOV = math.pi / 3
HALF_FOV = FOV / 2
NUM_RAYS = 140
MAX_DEPTH = 18
DELTA_ANGLE = FOV / NUM_RAYS

LEVEL_ORDER = [0, "sub0", "0.1", "0.2", 1, 2, "structures", 3, 4, 5, 37, "gallery", 188, "!"]

LEVELS = {
    0: {
        "name": "Level 0: The Lobby",
        "desc": "Yellow wallpaper and humming lights...",
        "sky": (0.55, 0.51, 0.27), "floor": (0.43, 0.37, 0.18),
        "wall1": (0.82, 0.76, 0.35), "wall2": (0.72, 0.66, 0.29),
        "fog": (0.23, 0.21, 0.10), "ambient": "ambient_0", "next": "sub0",
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W......W.......W",
            "W.WW.W.W.WWWWW.W",
            "W..W.W...W.....W",
            "WW.W.WWWWW.WWW.W",
            "W..W.......W...W",
            "W.WWWW.WWW.W.WWW",
            "W......W...W...W",
            "W.WWWWWW.WWWWW.W",
            "W..............W",
            "WWWWWWWWWWWWWWWE",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    "sub0": {
        "name": "Sublevel 0: Danger Zone",
        "desc": "Crimson-lit distorted Level 0. Heavy static and danger...",
        "sky": (0.38, 0.05, 0.05), "floor": (0.28, 0.04, 0.04),
        "wall1": (0.78, 0.12, 0.12), "wall2": (0.58, 0.08, 0.08),
        "fog": (0.18, 0.02, 0.02), "ambient": "ambient_0", "next": "0.1",
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W....W.........W",
            "W.WW.W.WWWWWWW.W",
            "W.W....W.....W.W",
            "W.WWWWWW.WWW.W.W",
            "W........W...W.W",
            "WWWW.WWWWW.WWW.W",
            "W..W.......W...W",
            "W..WWWWWWWWW.W.W",
            "W............W.W",
            "WWWWWWWWWWWWWWWE",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    "0.1": {
        "name": "Level 0.1: Zenith Station",
        "desc": "Empty concrete transit hub separate from Sublevel 0.",
        "wall_h": 1.35,
        "sky": (0.34, 0.33, 0.28), "floor": (0.28, 0.27, 0.24),
        "wall1": (0.58, 0.55, 0.46), "wall2": (0.74, 0.70, 0.42),
        "fog": (0.14, 0.14, 0.12), "ambient": "ambient_0", "next": "0.2",
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W...D......D...W",
            "W..............W",
            "W..WW..WW..WW..W",
            "W..............W",
            "WD.....DD.....DW",
            "W..............W",
            "W..WW..WW..WW..W",
            "W..............W",
            "W...D......D..EW",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    "0.2": {
        "name": "Sublevel 0.2: Remodeled Mess",
        "desc": "Unfinished white drywall mixed with decaying yellow wallpaper.",
        "sky": (0.78, 0.78, 0.76), "floor": (0.32, 0.31, 0.29),
        "wall1": (0.88, 0.87, 0.84), "wall2": (0.80, 0.73, 0.34),
        "fog": (0.30, 0.30, 0.28), "ambient": "ambient_0", "next": 1,
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W....D....W....W",
            "W.WW.D.WW.D.WW.W",
            "W.DW...WD...W..W",
            "W..WWWWW.WWWW..W",
            "W....D.....D...W",
            "WWWW.W.WWW.W.WWW",
            "W..D.W..D..W...W",
            "W.WW.WWWWW.WW..W",
            "W..............W",
            "WWWWWWWWWWWWWWWE",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    1: {
        "name": "Level 1: Habitable Zone",
        "desc": "Damp concrete warehouse with misty corridors.",
        "sky": (0.21, 0.23, 0.25), "floor": (0.17, 0.19, 0.20),
        "wall1": (0.43, 0.45, 0.47), "wall2": (0.33, 0.35, 0.39),
        "fog": (0.08, 0.09, 0.10), "ambient": "ambient_1", "next": 2,
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W......D.......W",
            "W..D.......D...W",
            "W......W.......W",
            "WWW.WWWWWWW.WWWW",
            "W...W.....W....W",
            "W.D.W..D..W.D..W",
            "W...W.....W....W",
            "WWWWWWW.WWWWWWWW",
            "W..............W",
            "W...D......D..EW",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    2: {
        "name": "Level 2: Pipe Dreams",
        "desc": "Long concrete tunnels lined with thick steam pipes.",
        "sky": (0.10, 0.10, 0.11), "floor": (0.30, 0.30, 0.29),
        "wall1": (0.74, 0.74, 0.71), "wall2": (0.22, 0.22, 0.24),
        "fog": (0.14, 0.13, 0.10), "ambient": "ambient_2", "next": "structures",
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWWWWWW",
            "W..B....B....B....BW",
            "WWWWWWWWWWWWWWWWWW.W",
            "W....B....B....B...W",
            "W.WWWWWWWWWWWWWWWWWW",
            "W..B....B....B....BW",
            "WWWWWWWWWWWWWWWWWW.W",
            "W....B....B....B..EW",
            "WWWWWWWWWWWWWWWWWWWW",
        ]
    },
    "structures": {
        "name": "The Structures",
        "desc": "VHS concrete shafts, striped walls, pillars & overhead beams.",
        "wall_h": 1.6,
        "sky": (0.64, 0.61, 0.50), "floor": (0.62, 0.59, 0.48),
        "wall1": (0.20, 0.21, 0.19), "wall2": (0.76, 0.75, 0.71),
        "fog": (0.18, 0.18, 0.15), "ambient": "ambient_sc", "next": 3,
        "spawn": (2.5, 1.5),
        "map": [
            "SSSSSSSSSSSSSSSS",
            "S....S....S....S",
            "S....S....S....S",
            "S..D.S..D.S..D.S",
            "S....S....S....S",
            "S.B..S.B..S.B..S",
            "S....S....S....S",
            "S..D.S....S..D.S",
            "S....S.B..S....S",
            "S....S....S....S",
            "SS.SSSS.SSSS.SSS",
            "S..............S",
            "S..D...B....D..S",
            "S..............S",
            "SSSSSSSSSSSSSSES",
            "SSSSSSSSSSSSSSSS",
        ]
    },
    3: {
        "name": "Level 3: Electrical Station",
        "desc": "Narrow brick corridors buzzing with high-voltage machinery.",
        "sky": (0.12, 0.11, 0.10), "floor": (0.16, 0.15, 0.14),
        "wall1": (0.42, 0.26, 0.20), "wall2": (0.28, 0.29, 0.30),
        "fog": (0.04, 0.04, 0.04), "ambient": "ambient_3", "next": 4,
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W...W...D...W..W",
            "W.W.W.WWWWW.W..W",
            "W.W...W...W....W",
            "W.WWWWW.D.WWWW.W",
            "W.......W......W",
            "WWWW.WWWW.WWWW.W",
            "W..D.W....W..D.W",
            "W.WW.W.WW.W.WW.W",
            "W......W......EW",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    4: {
        "name": "Level 4: Abandoned Office",
        "desc": "Quiet empty office building with concrete pillars and windows.",
        "sky": (0.68, 0.70, 0.72), "floor": (0.36, 0.38, 0.40),
        "wall1": (0.76, 0.78, 0.80), "wall2": (0.50, 0.62, 0.70),
        "fog": (0.28, 0.30, 0.32), "ambient": "ambient_4", "next": 5,
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W..............W",
            "W..D...D...D...W",
            "W..............W",
            "W..WW..D...WW..W",
            "W..............W",
            "W..D...D...D...W",
            "W..............W",
            "W..WW......WW..W",
            "W.............EW",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    5: {
        "name": "Level 5: Terror Hotel",
        "desc": "1920s vintage hotel hallways with crimson wallpaper.",
        "sky": (0.22, 0.14, 0.10), "floor": (0.28, 0.10, 0.10),
        "wall1": (0.52, 0.16, 0.16), "wall2": (0.72, 0.56, 0.24),
        "fog": (0.09, 0.04, 0.04), "ambient": "ambient_5", "next": 37,
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W..D..W..D..W..W",
            "W.....W.....W..W",
            "W.WWW.D.WWW.D..W",
            "W...W...W......W",
            "WWW.WWWWW.WWWW.W",
            "W...D.....D....W",
            "W.WWWWW.WWWWWW.W",
            "W..............W",
            "WWWWWWWWWWWWWWWE",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    37: {
        "name": "Level 37: Poolrooms",
        "desc": "White tiles and turquoise water.",
        "sky": (0.74, 0.88, 0.92), "floor": (0.16, 0.65, 0.76),
        "wall1": (0.92, 0.95, 0.96), "wall2": (0.68, 0.84, 0.88),
        "fog": (0.43, 0.62, 0.68), "ambient": "ambient_37", "next": "gallery",
        "spawn": (1.5, 1.5),
        "map": [
            "WWWWWWWWWWWWWWWW",
            "W....D....D....W",
            "W..............W",
            "W..WW......WW..W",
            "W..WW..D...WW..W",
            "W..............W",
            "W....D....D....W",
            "W..WW......WW..W",
            "W..WW......WW..W",
            "W..............W",
            "W....D....D...EW",
            "WWWWWWWWWWWWWWWW",
        ]
    },
    "gallery": {
        "name": "The Gallery (Found Footage 1)",
        "desc": "White walls, wooden floor, exit corridor and window to Level 188.",
        "wall_h": 1.35,
        "sky": (0.88, 0.89, 0.88), "floor": (0.44, 0.30, 0.19),
        "wall1": (0.87, 0.89, 0.88), "wall2": (0.32, 0.24, 0.17),
        "fog": (0.35, 0.36, 0.35), "ambient": "ambient_13", "next": 188,
        "spawn": (2.5, 2.5),
        "map": [
            "WWWWWWWWWWWWWWWWWWWW",
            "W.L......W.........W",
            "W........W...M.....W",
            "W..................W",
            "W........W.........W",
            "WWWW.AA.WWWWWWWWWWWW",
            "W....AA............W",
            "W.........X........W",
            "WWWWWWWW.....WWWWWWW",
            "W..................W",
            "W..H...............O",
            "W.................EW",
            "WWWWWWWWWWWWWWWWWWWW",
        ]
    },
    188: {
        "name": "Level 188: Courtyard (TMLB)",
        "desc": "TMLB Canon. Towering walls and center multi-floor bridges.",
        "wall_h": 6.5,
        "sky": (0.10, 0.11, 0.14), "floor": (0.25, 0.25, 0.27),
        "wall1": (0.57, 0.55, 0.53), "wall2": (0.96, 0.92, 0.66),
        "fog": (0.06, 0.07, 0.09), "ambient": "ambient_188", "next": "!",
        "spawn": (7.5, 16.5),
        "map": [
            "WDWDWDWDWDWDWDW",
            "W.............W",
            "D.............D",
            "W.............W",
            "D.............D",
            "W.............W",
            "W.....DDD.....W",
            "W.BBBBDDDBBBB.W",
            "W.....DDD.....W",
            "W.............W",
            "D.............D",
            "W.............W",
            "D.............D",
            "W.............W",
            "D.............D",
            "W.............W",
            "D.............D",
            "W.............W",
            "W.............W",
            "WEWDWDWDWDWDWDW",
        ]
    },
    "!": {
        "name": "Level !: Run For Your Life",
        "desc": "Red hospital corridor. Dodge the beds and do not stop running!",
        "sky": (0.35, 0.05, 0.05), "floor": (0.25, 0.06, 0.06),
        "wall1": (0.78, 0.14, 0.14), "wall2": (0.95, 0.85, 0.85),
        "fog": (0.18, 0.02, 0.02), "ambient": "ambient_!", "next": 0,
        "spawn": (1.5, 2.5),
        "map": [
            "W" + "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW" * 3 + "WW",
            "W" + "....D.......D..........D.......D..........D.......D..........D......" * 3 + ".W",
            "W" + ".......D..........D.......D..........D.......D..........D.......D..." * 3 + ".W",
            "W" + "....D.......D..........D.......D..........D.......D..........D......" * 3 + "EW",
            "W" + "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW" * 3 + "WW",
        ]
    }
}
class AndroidSound:
    def __init__(self, path, loop=False, vol=1.0):
        from jnius import autoclass
        MediaPlayer = autoclass('android.media.MediaPlayer')
        FileInputStream = autoclass('java.io.FileInputStream')
        self.mp = MediaPlayer()
        fis = FileInputStream(path)
        self.mp.setDataSource(fis.getFD())
        fis.close()
        self.mp.setLooping(loop)
        self.mp.setVolume(vol, vol)
        self.mp.prepare()
        self._loop, self._vol = loop, vol

    @property
    def loop(self): return self._loop
    @loop.setter
    def loop(self, v): self._loop = v; self.mp.setLooping(v)

    @property
    def volume(self): return self._vol
    @volume.setter
    def volume(self, v): self._vol = v; self.mp.setVolume(v, v)

    def play(self):
        try:
            if not self.mp.isPlaying():
                self.mp.start()
        except Exception:
            pass

    def stop(self):
        try:
            if self.mp.isPlaying():
                self.mp.stop()
            self.mp.release()
        except Exception:
            pass

def load_snd(name, loop=False, vol=1.0):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    for ext in (".ogg", ".wav", ".mp3", ".flac"):
        p = os.path.join(base, "sounds", name + ext)
        if os.path.exists(p):
            try:
                return AndroidSound(p, loop, vol)
            except Exception:
                s = SoundLoader.load(p)
                if s:
                    s.loop = loop
                    s.volume = vol
                    return s
    if name.startswith("ambient_") and name != "ambient_0":
        return load_snd("ambient_0", loop, vol)
    return None

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

class RaycastCanvas(Widget):
    def __init__(self, hud_cb, **kwargs):
        super().__init__(**kwargs)
        self.hud_cb = hud_cb
        self.lvl_id = 0
        self.px, self.py = LEVELS[0]["spawn"]
        self.pa = 0.0
        self.pitch = 0.0
        self.inv_y = False
        self.inv_x = False
        self.paused = False
        self.fwd = 0.0
        self.strf = 0.0
        self.bob = 0.0
        self.step_cd = 0.0
        self.m_tid = None
        self.m_orig = (0, 0)
        self.l_tid = None
        self.l_last = (0, 0)
        self.amb = None
        self.menu_bgm = load_snd("menu_bgm", True, 0.7)
        if self.menu_bgm:
            self.menu_bgm.play()
        self.audio_unlocked = False
        self.step_s = load_snd("step", False, 0.7)
        self.port_s = load_snd("portal", False, 0.85)
        self.sock = None
        self.net_mode = "OFF"
        self.peer_addr = None
        self.peer_data = None
        self.net_cd = 0.0
        self.keys = set()
        Window.bind(on_key_down=self._kd, on_key_up=self._ku)
        self.load_level(0, play_snd=False)
        Clock.schedule_interval(self.update, 1.0 / 60.0)

    def start_host(self):
        self.stop_net()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("0.0.0.0", 5555))
        self.sock.setblocking(False)
        self.net_mode = "HOST"
        return get_local_ip()

    def join_host(self, ip):
        self.stop_net()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setblocking(False)
        self.peer_addr = (ip.strip(), 5555)
        self.net_mode = "CLIENT"

    def stop_net(self):
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
        self.sock = None
        self.net_mode = "OFF"
        self.peer_addr = None
        self.peer_data = None

    def load_level(self, lid, play_snd=True):
        self.lvl_id = lid
        lvl = LEVELS[lid]
        self.px, self.py = lvl["spawn"]
        self.pa = 0.0
        self.pitch = 0.0
        if self.menu_bgm and play_snd:
            self.menu_bgm.stop()
        if self.amb:
            self.amb.stop()
        self.amb = load_snd(lvl["ambient"], True, 0.65)
        if self.amb and play_snd:
            self.amb.play()
        self.hud_cb(lvl["name"], lvl["desc"])

    def _kd(self, w, k, sc, cp, mod):
        self.keys.add(k)
        if not self.audio_unlocked:
            self.audio_unlocked = True
            if self.paused and self.menu_bgm:
                self.menu_bgm.play()
            elif not self.paused and self.amb:
                self.amb.play()

    def _ku(self, w, k, sc):
        self.keys.discard(k)

    def on_touch_down(self, t):
        if not self.audio_unlocked and self.amb:
            self.audio_unlocked = True
            self.amb.play()
        if self.paused:
            return False
        if super().on_touch_down(t):
            return True
        if t.x < self.width * 0.45 and self.m_tid is None:
            self.m_tid = t.uid
            self.m_orig = (t.x, t.y)
            return True
        if t.x >= self.width * 0.45 and self.l_tid is None:
            self.l_tid = t.uid
            self.l_last = (t.x, t.y)
            return True
        return False

    def on_touch_move(self, t):
        if self.paused:
            return False
        if t.uid == self.m_tid:
            self.strf = max(-1.0, min(1.0, (t.x - self.m_orig[0]) / 70.0))
            self.fwd = max(-1.0, min(1.0, (t.y - self.m_orig[1]) / 70.0))
            return True
        if t.uid == self.l_tid:
            dx = t.x - self.l_last[0]
            dy = t.y - self.l_last[1]
            self.l_last = (t.x, t.y)
            self.pa += dx * 0.006 * (-1.0 if self.inv_x else 1.0)
            self.pitch += dy * 1.1 * (-1.0 if self.inv_y else 1.0)
            mp = self.height * 0.35
            self.pitch = max(-mp, min(mp, self.pitch))
            return True
        return super().on_touch_move(t)

    def on_touch_up(self, t):
        if t.uid == self.m_tid:
            self.m_tid = None
            self.fwd = 0.0
            self.strf = 0.0
            return True
        if t.uid == self.l_tid:
            self.l_tid = None
            return True
        return super().on_touch_up(t)

    def cell(self, x, y, m):
        ix, iy = int(x), int(y)
        if 0 <= iy < len(m) and 0 <= ix < len(m[0]):
            return m[iy][ix]
        return 'W'

    def net_tick(self, dt):
        if self.net_mode == "OFF" or not self.sock:
            return
        while True:
            try:
                raw, addr = self.sock.recvfrom(1024)
                self.peer_addr = addr
                self.peer_data = json.loads(raw.decode("utf-8"))
            except Exception:
                break
        self.net_cd -= dt
        if self.net_cd <= 0 and self.peer_addr:
            self.net_cd = 0.033
            pkt = json.dumps({"lvl": self.lvl_id, "x": round(self.px, 3), "y": round(self.py, 3)}).encode("utf-8")
            try:
                self.sock.sendto(pkt, self.peer_addr)
            except Exception:
                pass
    def update(self, dt):
        self.net_tick(dt)
        if self.paused:
            return
        lvl = LEVELS[self.lvl_id]
        m = lvl["map"]
        fwd, strf = self.fwd, self.strf
        dx_dir = -1.0 if self.inv_x else 1.0
        dy_dir = -1.0 if self.inv_y else 1.0

        if 119 in self.keys: fwd = 1.0
        if 115 in self.keys: fwd = -1.0
        if 97 in self.keys: strf = -1.0
        if 100 in self.keys: strf = 1.0
        if 276 in self.keys: self.pa -= 2.5 * dt * dx_dir
        if 275 in self.keys: self.pa += 2.5 * dt * dx_dir
        if 273 in self.keys: self.pitch += 320.0 * dt * dy_dir
        if 274 in self.keys: self.pitch -= 320.0 * dt * dy_dir

        mp = self.height * 0.35
        self.pitch = max(-mp, min(mp, self.pitch))

        spd = (4.6 if self.lvl_id == "!" else 3.2) * dt
        sa, ca = math.sin(self.pa), math.cos(self.pa)
        dx = (ca * fwd - sa * strf) * spd
        dy = (sa * fwd + ca * strf) * spd

        if abs(dx) > 1e-4 or abs(dy) > 1e-4:
            self.bob += 10.0 * dt
            self.step_cd -= dt
            if self.step_cd <= 0:
                if self.step_s:
                    self.step_s.stop()
                    self.step_s.play()
                self.step_cd = 0.45
        else:
            self.bob = 0.0
            self.step_cd = 0.05

        mg = 0.22
        tx = self.cell(self.px + dx + (mg if dx > 0 else -mg), self.py, m)
        ty = self.cell(self.px, self.py + dy + (mg if dy > 0 else -mg), m)

        if tx == 'E' or ty == 'E':
            if self.port_s:
                self.port_s.play()
            self.load_level(lvl["next"])
            return

        if tx in ('.', 'B'): self.px += dx
        if ty in ('.', 'B'): self.py += dy

        self.canvas.clear()
        w, h = self.width, self.height
        if w <= 0 or h <= 0:
            return

        hor = max(0.0, min(h, h * 0.5 - self.pitch + math.sin(self.bob) * 6.0))
        sc = w / NUM_RAYS
        flk = random.uniform(-0.025, 0.025) if self.lvl_id in (0, "sub0", "0.2", 3) else 0.0
        wh = lvl.get("wall_h", 1.0)
        z_buf = []

        with self.canvas:
            Color(*lvl["sky"])
            Rectangle(pos=(0, hor), size=(w, h - hor))
            Color(*lvl["floor"])
            Rectangle(pos=(0, 0), size=(w, hor))

            start_a = self.pa - HALF_FOV
            for r in range(NUM_RAYS):
                ang = start_a + r * DELTA_ANGLE
                sr, cr = math.sin(ang), math.cos(ang)
                d = 0.0
                ht = 'W'
                bridge_d = None
                while d < MAX_DEPTH:
                    d += 0.05
                    c = self.cell(self.px + cr * d, self.py + sr * d, m)
                    if c == 'B' and bridge_d is None:
                        bridge_d = d
                    elif c not in ('.', 'B'):
                        ht = c
                        break

                rd = d
                d = max(0.001, d * math.cos(self.pa - ang))
                z_buf.append(d)
                ph = (h / d) * wh
                wb = hor - (h / d) * 0.5

                bc = (0.2, 0.9, 0.43) if ht == 'E' else (lvl["wall2"] if ht == 'D' else lvl["wall1"])
                hx, hy = self.px + cr * rd, self.py + sr * rd
                if int((hx + hy) * 8) % 2 == 0 and ht not in ('E', 'S', 2, 'A', 'X', 'O', 'M', 'L', 'H'):
                    bc = tuple(max(0.0, min(1.0, v - 0.05 + flk)) for v in bc)

                f = max(0.0, min(1.0, d / (MAX_DEPTH * 0.78)))
                fg = lvl["fog"]
                fc = tuple(bc[i] * (1.0 - f) + fg[i] * f for i in range(3))
                Color(*fc)
                Rectangle(pos=(r * sc, wb), size=(sc + 1.0, ph))

                if ht == 'S':
                    stripe_c = tuple(lvl["wall2"][i] * (1.0 - f) + fg[i] * f for i in range(3))
                    Color(*stripe_c)
                    for mult in (0.22, 0.72):
                        Rectangle(pos=(r * sc, wb + ph * mult), size=(sc + 1.0, ph * 0.07))

                if self.lvl_id == 2 and ht != 'E':
                    pipe_dark = tuple(0.18 * (1.0 - f) + fg[i] * f for i in range(3))
                    pipe_light = tuple(0.86 * (1.0 - f) + fg[i] * f for i in range(3))
                    Color(*pipe_dark)
                    for mult, thick in ((0.88, 0.08), (0.76, 0.04), (0.36, 0.03), (0.24, 0.03)):
                        Rectangle(pos=(r * sc, wb + ph * mult), size=(sc + 1.0, ph * thick))
                    Color(*pipe_light)
                    Rectangle(pos=(r * sc, wb + ph * 0.48), size=(sc + 1.0, ph * 0.13))

                if ht == 'A':
                    arch_c = tuple(0.28 * (1.0 - f) + fg[i] * f for i in range(3))
                    Color(*arch_c)
                    Rectangle(pos=(r * sc, wb), size=(sc + 1.0, ph))
                elif ht == 'X':
                    door_c = tuple(0.26 * (1.0 - f) + fg[i] * f for i in range(3))
                    sign_c = tuple(0.15 * (1.0 - f) + fg[i] * f for i in range(3))
                    Color(*door_c)
                    Rectangle(pos=(r * sc, wb), size=(sc + 1.0, ph * 0.72))
                    Color(sign_c[0], min(1.0, 0.78 * (1.0 - f) + fg[1] * f), sign_c[2])
                    Rectangle(pos=(r * sc, wb + ph * 0.76), size=(sc + 1.0, ph * 0.08))
                elif ht == 'O':
                    win_c = tuple(0.12 * (1.0 - f) + fg[i] * f for i in range(3))
                    Color(*win_c)
                    Rectangle(pos=(r * sc, wb + ph * 0.25), size=(sc + 1.0, ph * 0.48))
                elif ht == 'M':
                    bin_c = tuple(0.22 * (1.0 - f) + fg[i] * f for i in range(3))
                    Color(*bin_c)
                    Rectangle(pos=(r * sc, wb), size=(sc + 1.0, ph * 0.42))
                elif ht == 'L':
                    stair_c = tuple(0.58 * (1.0 - f) + fg[i] * f for i in range(3))
                    Color(*stair_c)
                    Rectangle(pos=(r * sc, wb), size=(sc + 1.0, ph * 0.55))
                elif ht == 'H':
                    chair_c = tuple(0.20 * (1.0 - f) + fg[i] * f for i in range(3))
                    Color(*chair_c)
                    Rectangle(pos=(r * sc, wb), size=(sc + 1.0, ph * 0.35))

                if bridge_d is not None:
                    bd = max(0.001, bridge_d * math.cos(self.pa - ang))
                    unit_h = h / bd
                    bf = max(0.0, min(1.0, bd / (MAX_DEPTH * 0.78)))
                    bfc = tuple(lvl["wall2"][i] * (1.0 - bf) + fg[i] * bf for i in range(3))
                    Color(*bfc)
                    floors = (0.95,) if self.lvl_id in ("structures", 2) else (0.9, 2.3, 3.7)
                    for floor_mult in floors:
                        b_bottom = hor + unit_h * floor_mult
                        Rectangle(pos=(r * sc, b_bottom), size=(sc + 1.0, unit_h * 0.65))
            if self.peer_data and self.peer_data.get("lvl") == self.lvl_id:
                pdx = self.peer_data["x"] - self.px
                pdy = self.peer_data["y"] - self.py
                pdist = math.hypot(pdx, pdy)
                pang = (math.atan2(pdy, pdx) - self.pa + math.pi) % (2 * math.pi) - math.pi
                if abs(pang) < HALF_FOV * 1.2 and pdist > 0.35:
                    sx = (0.5 + pang / FOV) * w
                    ri = int(sx // sc)
                    if 0 <= ri < NUM_RAYS and pdist < z_buf[ri]:
                        psz = h / pdist * 0.72
                        Color(0.18, 0.28, 0.48)
                        Rectangle(pos=(sx - psz * 0.14, hor - psz * 0.65), size=(psz * 0.12, psz * 0.34))
                        Rectangle(pos=(sx + psz * 0.02, hor - psz * 0.65), size=(psz * 0.12, psz * 0.34))
                        Color(0.32, 0.42, 0.38)
                        Rectangle(pos=(sx - psz * 0.17, hor - psz * 0.31), size=(psz * 0.34, psz * 0.36))
                        Color(0.92, 0.76, 0.64)
                        Ellipse(pos=(sx - psz * 0.12, hor + psz * 0.06), size=(psz * 0.24, psz * 0.24))

class BackroomsApp(App):
    def build(self):
        root = FloatLayout()
        self.t_lbl = Label(text="", size_hint=(None, None), size=(430, 30), pos_hint={"x": 0.02, "top": 0.98}, halign="left", valign="middle", bold=True, font_size="18sp")
        self.t_lbl.bind(size=self.t_lbl.setter("text_size"))
        self.d_lbl = Label(text="", size_hint=(None, None), size=(520, 26), pos_hint={"x": 0.02, "top": 0.92}, halign="left", valign="middle", color=(0.85, 0.85, 0.85, 1), font_size="14sp")
        self.d_lbl.bind(size=self.d_lbl.setter("text_size"))

        def hud(t, d):
            self.t_lbl.text = t
            self.d_lbl.text = d

        self.game = RaycastCanvas(hud_cb=hud)
        self.game.paused = True
        root.add_widget(self.game)
        root.add_widget(self.t_lbl)
        root.add_widget(self.d_lbl)

        lvl_panel = BoxLayout(orientation="vertical", spacing=8, padding=12, size_hint=(0.62, 0.72), pos_hint={"center_x": 0.5, "center_y": 0.5})
        sv = ScrollView(size_hint=(1, 0.85))
        grid = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        def close_lvls(i=None):
            self.game.paused = False
            if lvl_panel in root.children:
                root.remove_widget(lvl_panel)

        for lid in LEVEL_ORDER:
            btn = Button(text=LEVELS[lid]["name"], size_hint_y=None, height=44, font_size="14sp")
            btn.bind(on_release=lambda i, l=lid: (self.game.load_level(l), close_lvls()))
            grid.add_widget(btn)

        sv.add_widget(grid)
        b_lclose = Button(text="Close List", size_hint=(1, 0.15), background_color=(0.75, 0.2, 0.2, 1), font_size="15sp")
        b_lclose.bind(on_release=close_lvls)
        lvl_panel.add_widget(sv)
        lvl_panel.add_widget(b_lclose)

        main_menu = BoxLayout(orientation="vertical", spacing=12, padding=20, size_hint=(0.62, 0.68), pos_hint={"center_x": 0.5, "center_y": 0.5})
        title_lbl = Label(text="TMLB: THE BACKROOMS", font_size="24sp", bold=True, color=(0.95, 0.88, 0.45, 1), size_hint=(1, 0.25))
        b_play = Button(text="PLAY", background_color=(0.2, 0.72, 0.35, 1), font_size="18sp", bold=True)
        b_mm_mp = Button(text="MULTIPLAYER", background_color=(0.55, 0.32, 0.72, 1), font_size="16sp")
        b_mm_set = Button(text="SETTINGS", background_color=(0.25, 0.45, 0.75, 1), font_size="16sp")

        def show_main_menu(i=None):
            for p in (lvl_panel, mp_box, s_box):
                if p in root.children:
                    root.remove_widget(p)
            self.game.paused = True
            if main_menu not in root.children:
                root.add_widget(main_menu)

        def start_play(i=None):
            if main_menu in root.children:
                root.remove_widget(main_menu)
            self.game.paused = False

        b_play.bind(on_release=start_play)
        main_menu.add_widget(title_lbl)
        main_menu.add_widget(b_play)
        main_menu.add_widget(b_mm_mp)
        main_menu.add_widget(b_mm_set)

        mp_box = BoxLayout(orientation="vertical", spacing=8, padding=14, size_hint=(0.62, 0.58), pos_hint={"center_x": 0.5, "center_y": 0.5})
        mp_st = Label(text="Multiplayer: OFF (Wi-Fi UDP 5555)", font_size="14sp")
        ip_in = TextInput(text="192.168.1.", multiline=False, font_size="16sp", size_hint=(1, 0.22))
        b_host = Button(text="START HOST", background_color=(0.2, 0.6, 0.8, 1), font_size="14sp")
        b_join = Button(text="JOIN IP", background_color=(0.2, 0.7, 0.4, 1), font_size="14sp")
        b_mclose = Button(text="Back to Menu", background_color=(0.6, 0.2, 0.2, 1), font_size="14sp")

        def do_host(i):
            ip = self.game.start_host()
            mp_st.text = f"HOSTING! Your IP: {ip}"

        def do_join(i):
            self.game.join_host(ip_in.text)
            mp_st.text = f"Connected to {ip_in.text}"

        b_host.bind(on_release=do_host)
        b_join.bind(on_release=do_join)
        b_mclose.bind(on_release=show_main_menu)
        mp_box.add_widget(mp_st)
        mp_box.add_widget(ip_in)
        mp_box.add_widget(b_host)
        mp_box.add_widget(b_join)
        mp_box.add_widget(b_mclose)

        s_box = BoxLayout(orientation="vertical", spacing=10, padding=15, size_hint=(0.58, 0.56), pos_hint={"center_x": 0.5, "center_y": 0.5})
        by = Button(text="Look Up/Down: Normal", font_size="15sp")
        bx = Button(text="Look Left/Right: Normal", font_size="15sp")
        credits_lbl = Label(text="Audio & Ambience:\nNagging_Nagrom | xennaguy (LVL 188)\nThe Teaming Sisters (LVL 37)", font_size="12sp", halign="center", color=(0.8, 0.9, 1, 1))
        bc = Button(text="Back to Menu", background_color=(0.6, 0.2, 0.2, 1), font_size="15sp")

        def tog_y(i):
            self.game.inv_y = not self.game.inv_y
            by.text = "Look Up/Down: Inverted" if self.game.inv_y else "Look Up/Down: Normal"

        def tog_x(i):
            self.game.inv_x = not self.game.inv_x
            bx.text = "Look Left/Right: Inverted" if self.game.inv_x else "Look Left/Right: Normal"

        by.bind(on_release=tog_y)
        bx.bind(on_release=tog_x)
        bc.bind(on_release=show_main_menu)
        s_box.add_widget(by)
        s_box.add_widget(bx)
        s_box.add_widget(credits_lbl)
        s_box.add_widget(bc)

        def open_pop(w):
            for p in (main_menu, lvl_panel, mp_box, s_box):
                if p in root.children:
                    root.remove_widget(p)
            self.game.paused = True
            root.add_widget(w)

        b_mm_mp.bind(on_release=lambda i: open_pop(mp_box))
        b_mm_set.bind(on_release=lambda i: open_pop(s_box))

        bm = Button(text="MENU", size_hint=(0.09, 0.07), pos_hint={"x": 0.80, "top": 0.98}, background_color=(0.25, 0.45, 0.75, 0.85), font_size="13sp")
        bl = Button(text="LVLS", size_hint=(0.09, 0.07), pos_hint={"x": 0.90, "top": 0.98}, background_color=(0.2, 0.55, 0.35, 0.85), font_size="13sp")
        bm.bind(on_release=show_main_menu)
        bl.bind(on_release=lambda i: open_pop(lvl_panel))
        root.add_widget(bm)
        root.add_widget(bl)

        hint = Label(text="Left: Move | Right: Look | MENU: Title & Co-op | LVLS: 14 Levels | Green Door: Escape", size_hint=(1, None), height=26, pos_hint={"x": 0, "y": 0.01}, color=(0.75, 1.0, 0.75, 0.85), font_size="13sp")
        root.add_widget(hint)
        root.add_widget(main_menu)
        return root

    def on_stop(self):
        self.game.stop_net()
        if self.game.amb:
            self.game.amb.stop()

if __name__ == "__main__":
    BackroomsApp().run()