# =====================================================================
#  FIVE NIGHTS AT FREDDY'S 1  -  TI-84 Evo (TI-Python) fan recreation
#  Screen 320x240 colour.  Modules: ti_draw, ti_system, random, time
#
#  CONTROLS (office)                    CONTROLS (cameras)
#   LEFT  / 4 : left door                LEFT/RIGHT/UP/DOWN : prev/next cam
#   RIGHT / 6 : right door               1 2 3 4 5 6 7 8 9  : 1A 1B 1C 2A 2B
#   1 : left light   3 : right light                          3  4A 4B 5
#   ENTER / UP / 5 : flip monitor        0 : Restrooms (7)
#   + : mute phone call                  ":" or ")" (the :) key) : Kitchen (6)
#   COS : pause     CLEAR : quit to menu  ENTER : close monitor
#
#  If keys do not respond, use "Key Test" in the menu and edit the
#  SK / IK tables below (they translate raw key values to actions).
# =====================================================================
import random
import ti_draw as D
import ti_system as S
try:
    import time
except ImportError:
    time = None

# ---------------------------- configuration --------------------------
W = 320
H = 240
HOUR = 45.0                  # real seconds per in-game hour
TS = 89.0 / HOUR             # speed-up vs. the original game timings
TXT_Y = 10                   # draw_text origin fix: set 0 if text is 10px too low
FOXY_RUN = 13.0              # seconds Foxy needs to run down West Hall
CALL_LINE = 7.0              # seconds per phone-call caption

# raw key value -> action.  Strings = get_key() text, ints = scan codes
SK = {"up": "U", "down": "D", "left": "L", "right": "R",
      "enter": "OK", "return": "OK",
      "esc": "QUIT", "clear": "QUIT", "del": "QUIT", "delete": "QUIT",
      "backspace": "QUIT",
      "cos": "PAUSE", "pause": "PAUSE",
      "+": "MUTE", "2nd": "MUTE", "shift": "MUTE", "ctrl": "MUTE",
      ":": "ALPHA", ")": "ALPHA", ":)": "ALPHA", ";": "ALPHA",
      "alpha": "ALPHA", "menu": "ALPHA", "var": "ALPHA"}
IK = {1: "D", 2: "L", 3: "R", 4: "U", 5: "OK", 9: "QUIT", 54: "MUTE",
      56: "QUIT", 48: "ALPHA", 33: "0", 34: "1", 26: "2", 18: "3",
      35: "4", 27: "5", 19: "6", 36: "7", 28: "8", 20: "9"}

# ------------------------------ game data ----------------------------
CAMS = ['1A', '1B', '1C', '2A', '2B', '3', '4A', '4B', '5', '6', '7']
NAMES = {'1A': 'Show Stage', '1B': 'Dining Area', '1C': 'Pirate Cove',
         '2A': 'West Hall', '2B': 'W. Hall Corner', '3': 'Supply Closet',
         '4A': 'East Hall', '4B': 'E. Hall Corner', '5': 'Backstage',
         '6': 'Kitchen', '7': 'Restrooms'}
CAMXY = {'1A': (229, 106), '1B': (224, 126), '5': (192, 135),
         '1C': (210, 153), '7': (300, 131), '6': (300, 178),
         '3': (203, 183), '2A': (228, 194), '2B': (228, 207),
         '4A': (259, 194), '4B': (259, 207)}
DIGCAM = {'1': 0, '2': 1, '3': 2, '4': 3, '5': 4, '6': 5, '7': 6,
          '8': 7, '9': 8, '0': 10, 'ALPHA': 9}
HRS = ['12 AM', '1 AM', '2 AM', '3 AM', '4 AM', '5 AM', '6 AM']

# AI levels per night: (Freddy, Bonnie, Chica, Foxy)  range 0..20
AI = [(0, 0, 0, 0), (0, 3, 1, 1), (1, 0, 5, 2), (2, 2, 4, 6), (3, 5, 7, 5)]
# extra passive drain per second (before speed-up) for nights 1..5
EXTRA = [0.0, 0.02, 0.03, 0.04, 0.05]

P_B = {'1A': ['1B'], '1B': ['5', '2A', '3'], '5': ['1B', '2A'],
       '2A': ['2B', '3', '1B'], '3': ['2A', '2B'], '2B': ['LD', 'LD', '3']}
P_C = {'1A': ['1B'], '1B': ['7', '6', '4A'], '7': ['1B', '6', '4A'],
       '6': ['4A', '7', '1B'], '4A': ['4B', '6', '1B'],
       '4B': ['RD', 'RD', '4A']}
P_F = {'1A': ['1B'], '1B': ['7'], '7': ['6'], '6': ['4A'], '4A': ['4B'],
       '4B': ['4B']}
PATH = {0: P_F, 1: P_B, 2: P_C}
DOORLOC = {1: 'LD', 2: 'RD'}

CALLS = {
    1: ["Hello? Welcome to your new job!",
        "Doors and lights drain the power.",
        "Check the cams. Watch Pirate Cove.",
        "If they get in, it's over. Good luck!"],
    2: ["Night two. They are more active.",
        "Close a door when you see them.",
        "Don't waste power on lights."],
    3: ["Freddy starts moving tonight.",
        "He only moves while unseen.",
        "Keep the right door in mind."],
    4: ["Foxy is getting quicker now.",
        "Look in on him often. Stay sharp."],
    5: ["Last night. You're almost done.",
        "Ration your power. Good luck!"],
}

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 30, 30)
GREEN = (0, 200, 0)
YELLOW = (230, 200, 0)

# ----------------------------- clock / keys --------------------------
_tick = 0.0


def now():
    global _tick
    try:
        return time.monotonic()
    except Exception:
        try:
            return time.ticks_ms() / 1000.0
        except Exception:
            _tick += 0.06
            return _tick


def delay(sec):
    t = now()
    while now() - t < sec:
        pass


def rawkey():
    try:
        return S.get_key()
    except Exception:
        return None


def key():
    r = rawkey()
    if r is None or r == "" or r == 0 or r == -1:
        return ""
    if isinstance(r, int):
        return IK.get(r, "?")
    r = str(r).lower()
    return SK.get(r, r)


_lk = ""
_lt = 0.0


def getk():
    """Edge-triggered key read: a held key fires once."""
    global _lk, _lt
    k = key()
    if k == "":
        return ""
    t = now()
    if k == _lk and t - _lt < 0.18:
        _lt = t
        return ""
    _lk = k
    _lt = t
    return k


# ------------------------------ drawing ------------------------------
try:
    D.use_buffer()
except Exception:
    pass
_FC = getattr(D, 'fill_circle', None)


def paint():
    try:
        D.paint_buffer()
    except Exception:
        pass


def col(c):
    D.set_color(c[0], c[1], c[2])


def sc(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k))


def gs(v):
    return (v, v, v + 4)


def fr(x, y, w, h, c):
    w = int(w)
    h = int(h)
    if w < 1:
        w = 1
    if h < 1:
        h = 1
    col(c)
    D.fill_rect(int(x), int(y), w, h)


def box(x, y, w, h, c):
    col(c)
    D.draw_rect(int(x), int(y), int(w), int(h))


def ln(x1, y1, x2, y2, c):
    col(c)
    D.draw_line(int(x1), int(y1), int(x2), int(y2))


def txt(x, y, s, c=WHITE):
    col(c)
    D.draw_text(int(x), int(y) + TXT_Y, s)


def txtb(x, y, s, c=WHITE):
    txt(x, y, s, c)
    txt(x + 1, y, s, c)


def circ(x, y, r, c):
    global _FC
    r = int(r)
    if r < 1:
        r = 1
    x = int(x)
    y = int(y)
    col(c)
    if _FC:
        try:
            _FC(x, y, r)
            return
        except Exception:
            _FC = None
    for j in range(-r, r + 1):
        w = int((r * r - j * j) ** 0.5)
        D.fill_rect(x - w, y + j, 2 * w + 1, 1)


def tri(x1, y1, x2, y2, x3, y3, c):
    col(c)
    n = int(max(abs(x3 - x2), abs(y3 - y2))) + 1
    if n > 90:
        n = 90
    for i in range(n + 1):
        D.draw_line(int(x1), int(y1), int(x2 + (x3 - x2) * i / n),
                    int(y2 + (y3 - y2) * i / n))


def static(n):
    for _ in range(n):
        v = random.randint(70, 200)
        fr(random.randint(0, W - 10), random.randint(0, H - 2),
           random.randint(2, 9), 1, (v, v, v))


# --------------------------- animatronic art -------------------------
BODY = {0: (100, 60, 26), 1: (80, 60, 140), 2: (200, 170, 40),
        3: (140, 40, 25)}


def face(w, cx, cy, s, k=1.0, op=False):
    """w: 0 Freddy, 1 Bonnie, 2 Chica, 3 Foxy.  s=scale, op=mouth open"""
    blk = sc((18, 14, 12), k)
    wht = sc((235, 235, 235), k)
    if w == 0:
        b = sc((120, 72, 32), k)
        circ(cx - 8 * s, cy - 9 * s, 4 * s, b)
        circ(cx + 8 * s, cy - 9 * s, 4 * s, b)
        circ(cx - 8 * s, cy - 9 * s, 2 * s, sc((70, 40, 18), k))
        circ(cx + 8 * s, cy - 9 * s, 2 * s, sc((70, 40, 18), k))
        circ(cx, cy, 10 * s, b)
        circ(cx, cy + 4 * s, 6 * s, sc((190, 150, 90), k))
        for e in (-4, 4):
            circ(cx + e * s, cy - 2 * s, 2.6 * s, wht)
            circ(cx + e * s, cy - 2 * s, 1.2 * s, BLACK)
        fr(cx - 2 * s, cy + 2 * s, 4 * s, 2 * s, blk)
        if op:
            fr(cx - 4 * s, cy + 6 * s, 8 * s, 3 * s, (40, 0, 0))
            fr(cx - 4 * s, cy + 6 * s, 8 * s, 1 * s, wht)
        else:
            fr(cx - 4 * s, cy + 7 * s, 8 * s, 1, blk)
        fr(cx - 5 * s, cy - 18 * s, 10 * s, 7 * s, sc((22, 22, 22), k))
        fr(cx - 7 * s, cy - 12 * s, 14 * s, 2 * s, sc((22, 22, 22), k))
    elif w == 1:
        b = sc((105, 78, 170), k)
        fr(cx - 9 * s, cy - 27 * s, 4 * s, 17 * s, b)
        fr(cx + 5 * s, cy - 27 * s, 4 * s, 17 * s, b)
        fr(cx - 8 * s, cy - 25 * s, 2 * s, 13 * s, sc((150, 110, 200), k))
        fr(cx + 6 * s, cy - 25 * s, 2 * s, 13 * s, sc((150, 110, 200), k))
        circ(cx, cy, 10 * s, b)
        circ(cx, cy + 5 * s, 5.5 * s, sc((85, 60, 150), k))
        for e in (-4, 4):
            circ(cx + e * s, cy - 3 * s, 2.6 * s, wht)
            circ(cx + e * s, cy - 3 * s, 1.3 * s, sc((200, 20, 40), k))
        ln(cx - 7 * s, cy - 7 * s, cx - 2 * s, cy - 5 * s, blk)
        ln(cx + 7 * s, cy - 7 * s, cx + 2 * s, cy - 5 * s, blk)
        fr(cx - 1.5 * s, cy + 3 * s, 3 * s, 2 * s, sc((40, 20, 60), k))
        if op:
            fr(cx - 4 * s, cy + 8 * s, 8 * s, 3 * s, (30, 0, 10))
            fr(cx - 4 * s, cy + 8 * s, 8 * s, 1 * s, wht)
        else:
            fr(cx - 4 * s, cy + 9 * s, 8 * s, 1, blk)
        fr(cx - 4 * s, cy + 13 * s, 8 * s, 3 * s, sc((200, 20, 40), k))
    elif w == 2:
        y = sc((235, 205, 45), k)
        fr(cx - 3 * s, cy - 16 * s, 2 * s, 7 * s, y)
        fr(cx + 1 * s, cy - 17 * s, 2 * s, 8 * s, y)
        circ(cx, cy, 10 * s, y)
        for e in (-4, 4):
            circ(cx + e * s, cy - 3 * s, 3 * s, wht)
            circ(cx + e * s, cy - 3 * s, 1.4 * s, sc((170, 40, 170), k))
        fr(cx - 6 * s, cy + 1 * s, 12 * s, 3 * s, sc((240, 140, 30), k))
        if op:
            fr(cx - 5 * s, cy + 4 * s, 10 * s, 4 * s, (40, 0, 0))
            fr(cx - 5 * s, cy + 4 * s, 10 * s, 1 * s, wht)
        else:
            fr(cx - 5 * s, cy + 4 * s, 10 * s, 2 * s, sc((220, 120, 20), k))
        fr(cx - 6 * s, cy + 12 * s, 12 * s, 2 * s, sc((250, 250, 250), k))
    else:
        r = sc((165, 52, 30), k)
        tri(cx - 10 * s, cy - 6 * s, cx - 7 * s, cy - 19 * s,
            cx - 2 * s, cy - 9 * s, r)
        tri(cx + 10 * s, cy - 6 * s, cx + 7 * s, cy - 19 * s,
            cx + 2 * s, cy - 9 * s, r)
        circ(cx, cy, 9 * s, r)
        fr(cx - 5 * s, cy + 1 * s, 10 * s, 8 * s, sc((180, 70, 40), k))
        if op:
            fr(cx - 5 * s, cy + 9 * s, 10 * s, 5 * s, (40, 0, 0))
            fr(cx - 5 * s, cy + 9 * s, 10 * s, 1 * s, wht)
        else:
            fr(cx - 5 * s, cy + 9 * s, 10 * s, 3 * s, sc((150, 45, 28), k))
        for e in (-4, 4):
            circ(cx + e * s, cy - 3 * s, 2.4 * s, sc((245, 215, 40), k))
            circ(cx + e * s, cy - 3 * s, 1.0 * s, BLACK)
        circ(cx + 4 * s, cy - 3 * s, 3.6 * s, BLACK)
        ln(cx - 9 * s, cy - 6 * s, cx + 9 * s, cy - 1 * s, BLACK)
        circ(cx, cy + 2 * s, 1.3 * s, BLACK)


def bot(w, cx, cy, s, k=1.0, op=False):
    fr(cx - 8 * s, cy + 10 * s, 16 * s, 24 * s, sc(BODY[w], k))
    if w == 2:
        fr(cx - 6 * s, cy + 12 * s, 12 * s, 8 * s, sc((240, 240, 240), k))
    if w == 3:
        ln(cx + 8 * s, cy + 14 * s, cx + 13 * s, cy + 24 * s, WHITE)
    face(w, cx, cy, s, k, op)


# ------------------------------ game state ---------------------------
class Game:
    pass


def new_night(n):
    g = Game()
    g.n = n
    g.t = 0.0
    g.hr = 0
    g.power = 100.0
    g.dc = [False, False]          # doors closed (left, right)
    g.lt = [False, False]          # hall lights (left, right)
    g.mon = False
    g.cam = 0
    g.ai = list(AI[n - 1])         # Freddy, Bonnie, Chica, Foxy
    g.pos = ['1A', '1A', '1A']     # Freddy, Bonnie, Chica
    g.tmr = [3.02 / TS, 4.97 / TS, 4.98 / TS, 5.01 / TS]
    g.fs = 0                       # Foxy stage 0..3
    g.frun = False
    g.frt = 0.0
    g.ffz = 0.0
    g.fhit = 0
    g.att = -1                     # animatronic waiting in the office
    g.attt = 0.0
    g.bo = 0                       # blackout stage
    g.bot = 0.0
    g.call = True
    g.callt = 0.0
    g.msg = ""
    g.mt = 0.0
    g.state = 0                    # 0 play, 1 win, 2 dead, 3 quit
    g.who = 0
    g.pause = False
    g.fr = 0
    return g


def usage(g):
    u = 1
    if g.dc[0]:
        u += 1
    if g.dc[1]:
        u += 1
    if g.lt[0]:
        u += 1
    if g.lt[1]:
        u += 1
    if g.mon:
        u += 1
    if u > 5:
        u = 5
    return u


def jump(g, who):
    g.state = 2
    g.who = who


def set_cam(g, i):
    g.cam = i % 11
    if CAMS[g.cam] == '1C':
        g.ffz = max(g.ffz, 1.0 + random.random() * 9.0)


def flip(g):
    if g.bo:
        return
    g.mon = not g.mon
    if g.mon:
        g.lt = [False, False]
        set_cam(g, g.cam)
    elif g.att >= 0:
        g.attt = 0.6


def handle(g, k):
    if k == "QUIT":
        g.state = 3
        return
    if g.pause:
        if k == "OK" or k == "PAUSE":
            g.pause = False
        return
    if k == "PAUSE":
        g.pause = True
        return
    if k == "MUTE":
        g.call = False
        return
    if k == "OK":
        flip(g)
        return
    if g.mon:
        if k == "L" or k == "U":
            set_cam(g, g.cam - 1)
        elif k == "R" or k == "D":
            set_cam(g, g.cam + 1)
        elif k in DIGCAM:
            set_cam(g, DIGCAM[k])
        return
    if g.bo:
        return
    if k == "L" or k == "4":
        g.dc[0] = not g.dc[0]
    elif k == "R" or k == "6":
        g.dc[1] = not g.dc[1]
    elif k == "1":
        g.lt[0] = not g.lt[0]
    elif k == "3":
        g.lt[1] = not g.lt[1]
    elif k == "U" or k == "5":
        flip(g)


def step_ai(g, w):
    p = g.pos[w]
    if w == 0:                               # Freddy
        if g.mon and CAMS[g.cam] == p:
            return
        if p == '4B':
            if not g.dc[1]:
                if g.mon:
                    g.att = 0
                    g.attt = 0.6
            elif random.randint(0, 1) == 0:
                g.pos[0] = '4A'
        else:
            g.pos[0] = PATH[0][p][0]
        return
    di = w - 1
    if p == DOORLOC[w]:
        if g.dc[di]:
            g.pos[w] = '1B'
        elif g.att < 0:
            g.att = w
            g.attt = 0.7
    else:
        nx = PATH[w][p]
        g.pos[w] = nx[random.randint(0, len(nx) - 1)]


def update(g, dt):
    g.t += dt
    h = int(g.t / HOUR)
    while g.hr < h:
        g.hr += 1
        if g.hr == 2:
            g.ai[1] += 1
        elif g.hr == 3 or g.hr == 4:
            g.ai[1] += 1
            g.ai[2] += 1
            g.ai[3] += 1
    if g.t >= 6 * HOUR:
        g.state = 1
        return
    if g.mt > 0:
        g.mt -= dt
    if g.call:
        g.callt += dt
        if g.callt > 2.5 + CALL_LINE * len(CALLS[g.n]) + 1.5:
            g.call = False
    if g.ffz > 0:
        g.ffz -= dt

    if g.bo == 0:
        # ---------------- power ----------------
        rate = (usage(g) / 9.6 + EXTRA[g.n - 1]) * TS
        g.power -= rate * dt

        # ---------------- Bonnie / Chica / Freddy ----------------
        for w in (1, 2, 0):
            g.tmr[w] -= dt
            if g.tmr[w] <= 0:
                g.tmr[w] += (3.02 if w == 0 else (4.97 if w == 1
                                                   else 4.98)) / TS
                if g.ai[w] > 0 and random.randint(1, 20) <= g.ai[w]:
                    step_ai(g, w)

        # ---------------- Foxy ----------------
        watching = g.mon and CAMS[g.cam] == '1C'
        g.tmr[3] -= dt
        if g.tmr[3] <= 0:
            g.tmr[3] += 5.01 / TS
            if (g.ai[3] > 0 and not g.frun and g.ffz <= 0 and not watching
                    and random.randint(1, 20) <= g.ai[3]):
                if g.fs < 3:
                    g.fs += 1
                else:
                    g.frun = True
                    g.frt = FOXY_RUN
        if g.fs == 3 and not g.frun and g.ai[3] > 0 and g.mon \
                and CAMS[g.cam] == '2A':
            g.frun = True
            g.frt = 2.2
        if g.frun:
            if g.mon and CAMS[g.cam] == '2A' and g.frt > 2.2:
                g.frt = 2.2
            g.frt -= dt
            if g.frt <= 0:
                g.frun = False
                if g.dc[0]:
                    g.power -= 1 + 5 * g.fhit
                    g.fhit += 1
                    g.msg = "BANG!"
                    g.mt = 1.2
                    g.fs = random.randint(1, 2)
                    g.ffz = 2.0
                else:
                    jump(g, 3)
                    return

        # ---------------- attacker inside office ----------------
        if g.att >= 0 and not g.mon:
            g.attt -= dt
            if g.attt <= 0:
                jump(g, g.att)
                return

        # ---------------- power out ----------------
        if g.power <= 0:
            g.power = 0.0
            g.dc = [False, False]
            g.lt = [False, False]
            g.mon = False
            g.att = -1
            g.bo = 1
            g.bot = 4.0 + random.random() * 4.0
    else:
        g.bot -= dt
        if g.bot <= 0:
            if g.bo == 1:
                g.bo = 2
                g.bot = 5.0 + random.random() * 9.0
            elif g.bo == 2:
                g.bo = 3
                g.bot = 2.0 + random.random() * 4.0
            else:
                jump(g, 0)


# ------------------------------- office ------------------------------
def door_side(g, i):
    x0 = 0 if i == 0 else 258
    cx = x0 + 31
    fr(x0, 10, 62, 192, (4, 4, 7))
    if g.dc[i]:
        fr(x0 + 4, 30, 54, 140, (58, 62, 72))
        for y in range(40, 170, 14):
            ln(x0 + 4, y, x0 + 58, y, (36, 38, 46))
        fr(x0 + 4, 30, 54, 3, (95, 100, 110))
    elif g.lt[i]:
        fr(x0 + 6, 44, 50, 118, (88, 82, 66))
        fr(x0 + 20, 66, 22, 76, (60, 56, 44))
        ln(x0 + 6, 44, x0 + 20, 66, (60, 56, 44))
        ln(x0 + 56, 44, x0 + 42, 66, (60, 56, 44))
        w = 1 + i
        if g.pos[w] == DOORLOC[w]:
            bot(w, cx, 98, 1.5, 0.95)
    else:
        fr(x0 + 6, 44, 50, 118, (10, 10, 14))
    px = 2 if i == 0 else 304
    fr(px, 86, 14, 56, (36, 36, 42))
    box(px, 86, 14, 56, (70, 70, 78))
    circ(px + 7, 100, 4, (230, 30, 30) if g.dc[i] else (110, 20, 20))
    circ(px + 7, 124, 4, WHITE if g.lt[i] else (130, 130, 130))


def grain(n):
    for _ in range(n):
        a = random.randint(10, 46)
        fr(random.randint(0, W - 3), random.randint(0, H - 3),
           random.randint(1, 3), 1, (a, a - a // 3, a - a // 2))


def draw_office(g):
    fr(0, 0, W, H, (4, 3, 4))
    if g.bo == 3:
        return
    lit = g.bo == 0 or (g.bo == 2 and g.fr % 6 < 2)
    if lit:
        fr(56, 22, 208, 132, (30, 20, 16))
        for x in range(60, 264, 12):
            ln(x, 26, x, 150, (38, 26, 20))
        fr(56, 22, 208, 10, (18, 12, 10))
        for i in range(0, 208, 16):
            ln(56 + i, 26, 62 + i, 33, (84, 30, 24))
        circ(160, 20, 18, (46, 26, 10))
        circ(160, 20, 12, (120, 74, 22))
        circ(160, 20, 7, (215, 170, 90))
        circ(160, 20, 3, (255, 240, 200))
        fr(144, 6, 32, 6, (70, 34, 22))
        txt(90, 76, "CELEBRATE!", (205, 58, 28))
        fr(196, 56, 36, 46, (78, 54, 34))
        fr(200, 60, 28, 22, (130, 94, 56))
        fr(200, 86, 28, 3, (150, 110, 70))
        fr(238, 60, 8, 40, (60, 40, 40))
        fr(70, 70, 20, 38, (54, 36, 30))
        fr(50, 148, 220, 36, (26, 20, 22))
        fr(50, 148, 220, 3, (74, 54, 48))
        fr(84, 124, 34, 26, (10, 10, 14))
        fr(88, 128, 26, 16, (16, 44, 34))
        fr(124, 132, 30, 18, (10, 10, 14))
        fr(128, 136, 22, 10, (24, 30, 60))
        circ(198, 132, 14, (50, 52, 56))
        circ(198, 132, 10, (34, 36, 40))
        circ(198, 132, 3, (90, 90, 96))
        ln(186, 132, 210, 132, (70, 70, 76))
        ln(198, 120, 198, 144, (70, 70, 76))
        fr(194, 146, 8, 6, (44, 44, 48))
        fr(160, 146, 16, 4, (190, 190, 180))
        fr(214, 146, 12, 4, (170, 170, 160))
        fr(236, 138, 8, 10, (190, 60, 70))
        for i in range(5):
            ln(268, 150, 292 + i * 6, 200 + i * 8, (44, 44, 50))
    door_side(g, 0)
    door_side(g, 1)
    if g.bo == 1:
        face(0, 31, 96, 1.8, 0.35)
        circ(24, 94, 2, (240, 240, 255))
        circ(38, 94, 2, (240, 240, 255))
    elif g.bo == 2 and g.fr % 5 < 2:
        face(0, 31, 96, 1.8, 0.8)
    grain(90)


# ------------------------------- cameras -----------------------------
def who_at(g, loc):
    r = []
    for w in (1, 0, 2):
        if g.pos[w] == loc:
            r.append(w)
    return r


def hall_bg():
    fr(0, 0, W, H, gs(22))
    fr(120, 60, 80, 120, gs(8))
    fr(136, 84, 48, 62, gs(44))
    ln(0, 0, 120, 60, gs(60))
    ln(0, 240, 120, 180, gs(60))
    ln(320, 0, 200, 60, gs(60))
    ln(320, 240, 200, 180, gs(60))
    fr(0, 190, 120, 50, gs(14))
    fr(200, 190, 120, 50, gs(14))


def corner_bg():
    fr(0, 0, W, H, gs(26))
    fr(0, 130, W, 110, gs(14))
    fr(200, 0, 120, 130, gs(34))
    fr(20, 40, 70, 110, gs(10))
    ln(200, 0, 200, 130, gs(60))


def scene(g, c):
    k = 0.85
    if c == '1A':
        fr(0, 0, W, H, gs(24))
        fr(0, 0, 28, 170, (66, 22, 44))
        fr(292, 0, 28, 170, (66, 22, 44))
        fr(0, 168, W, 72, gs(16))
        fr(0, 160, W, 10, gs(58))
        xs = {1: 50, 0: 100, 2: 150}
        for w in who_at(g, '1A'):
            bot(w, xs[w], 96, 2, k)
        if not who_at(g, '1A'):
            txt(70, 100, "(stage empty)", gs(110))
    elif c == '1B':
        fr(0, 0, W, H, gs(30))
        fr(0, 160, W, 80, gs(18))
        for tx in (40, 120, 200):
            circ(tx, 170, 20, gs(70))
        for i in range(0, W, 24):
            tri(i, 10, i + 12, 30, i + 24, 10, gs(55))
        xs = {1: 40, 0: 100, 2: 160}
        for w in who_at(g, '1B'):
            bot(w, xs[w], 92, 1.7, k)
    elif c == '1C':
        fr(0, 0, W, H, gs(20))
        ow = (0, 26, 56, 90)[g.fs]
        fr(100 - ow // 2, 10, ow, 170, gs(6))
        if g.fs == 3:
            fr(50, 150, 100, 20, (60, 40, 26))
            fr(62, 110, 76, 22, gs(110))
            txt(66, 112, "Out of order", gs(10))
        elif g.fs >= 1:
            face(3, 100, 92, 1.0 if g.fs == 1 else 1.7, 0.8, g.fs == 2)
        lw = 70 - ow // 2
        fr(30, 10, lw, 170, (74, 22, 44))
        fr(100 + ow // 2, 10, lw, 170, (74, 22, 44))
        for x in range(30, 170, 14):
            ln(x, 10, x, 180, (100, 38, 62))
        if g.fs == 0:
            circ(100, 60, 8, (200, 180, 60))
            txt(60, 90, "Pirate Cove", (220, 200, 90))
    elif c == '2A':
        hall_bg()
        if g.frun and g.frt <= 2.2:
            p = 1.0 - g.frt / 2.2
            bot(3, 160, 80 + int(30 * p), 1.0 + 2.2 * p, k, True)
        elif g.pos[1] == '2A':
            bot(1, 160, 100, 1.4, k)
    elif c == '2B':
        corner_bg()
        if g.pos[1] == '2B':
            bot(1, 100, 96, 2.6, k, True)
    elif c == '3':
        fr(0, 0, W, H, gs(22))
        fr(10, 30, 60, 160, gs(40))
        for y in (60, 100, 140):
            fr(10, y, 60, 4, gs(70))
        fr(240, 40, 12, 150, gs(70))
        fr(232, 180, 28, 20, gs(50))
        if g.pos[1] == '3':
            bot(1, 130, 96, 2.4, k, True)
    elif c == '4A':
        hall_bg()
        xs = {0: 135, 2: 185}
        for w in (0, 2):
            if g.pos[w] == '4A':
                bot(w, xs[w], 100, 1.4, k)
    elif c == '4B':
        corner_bg()
        xs = {0: 130, 2: 85}
        for w in (0, 2):
            if g.pos[w] == '4B':
                bot(w, xs[w], 96, 2.4, k, True)
    elif c == '5':
        fr(0, 0, W, H, gs(24))
        fr(0, 170, W, 70, gs(14))
        circ(40, 150, 16, gs(60))
        circ(80, 160, 14, gs(54))
        fr(20, 60, 80, 6, gs(70))
        fr(120, 40, 50, 6, gs(50))
        if g.pos[1] == '5':
            bot(1, 135, 98, 2.4, k, True)
    elif c == '6':
        fr(0, 0, W, H, BLACK)
        txt(50, 80, "- - AUDIO  ONLY - -", gs(150))
        if g.pos[2] == '6' or g.pos[0] == '6':
            txt(30, 110, "*pots and pans clatter*", gs(120))
    else:
        fr(0, 0, W, H, gs(26))
        fr(0, 170, W, 70, gs(14))
        for x in (20, 70, 120):
            fr(x, 30, 36, 130, gs(12))
            fr(x, 30, 36, 3, gs(70))
        xs = {0: 150, 2: 100}
        for w in (0, 2):
            if g.pos[w] == '7':
                bot(w, xs[w], 96, 2.0, k)


def draw_map(g):
    wl = (230, 230, 230)
    box(204, 119, 80, 48, wl)
    ln(237, 106, 260, 106, wl)
    ln(260, 106, 260, 119, wl)
    ln(200, 125, 204, 125, wl)
    box(197, 141, 14, 30, wl)
    box(286, 124, 12, 12, wl)
    box(304, 142, 8, 8, wl)
    box(306, 157, 8, 8, wl)
    box(274, 168, 38, 26, wl)
    box(194, 176, 26, 18, wl)
    ln(222, 167, 222, 188, wl)
    ln(236, 167, 236, 188, wl)
    ln(252, 167, 252, 188, wl)
    ln(266, 167, 266, 188, wl)
    for i in range(11):
        c = CAMS[i]
        x, y = CAMXY[c]
        if i == g.cam:
            fr(x - 9, y - 5, 18, 11, (70, 230, 70))
            txt(x - 7, y - 5, c, BLACK)
        else:
            fr(x - 9, y - 5, 18, 11, (110, 110, 110))
            box(x - 9, y - 5, 18, 11, wl)
            txt(x - 7, y - 5, c, WHITE)
    circ(244, 205, 3, wl)
    fr(242, 208, 5, 4, wl)


def draw_cam(g):
    c = CAMS[g.cam]
    scene(g, c)
    static(46)
    fr(0, (g.fr * 9) % H, W, 2, gs(70))
    txt(186, 74, NAMES[c], WHITE)
    draw_map(g)


# -------------------------------- HUD --------------------------------
def tbb(x, y, t, c=WHITE):
    txt(x, y, t, c)
    txt(x + 1, y, t, c)
    txt(x, y + 1, t, c)
    txt(x + 1, y + 1, t, c)


def draw_hud(g):
    if g.call:
        box(6, 6, 68, 16, WHITE)
        txt(10, 8, "MUTE CALL")
        if g.callt < 2.5:
            cap = "*phone ringing*"
        else:
            i = int((g.callt - 2.5) / CALL_LINE)
            cap = CALLS[g.n][i] if i < len(CALLS[g.n]) else ""
        if cap:
            fr(0, 46, W, 18, (28, 24, 24))
            x = 160 - 4 * len(cap)
            txt(x if x > 4 else 4, 49, cap, (235, 235, 170))
    tbb(250, 4, HRS[g.hr])
    tbb(262, 26, "Night %d" % g.n)
    txt(6, 208, "Power left:")
    p = "%d" % int(g.power)
    tbb(92, 206, p)
    txt(92 + 9 * len(p) + 3, 208, "%")
    txt(6, 224, "Usage:")
    u = usage(g)
    bc = GREEN if u <= 2 else (YELLOW if u == 3 else RED)
    for i in range(u):
        fr(56 + i * 8, 224, 6, 12, bc)
    if not g.bo:
        fr(120, 228, 84, 12, (50, 50, 56))
        fr(120, 228, 84, 2, (110, 110, 120))
        txt(150, 228, "^^^", (200, 200, 210))
    if g.mt > 0 and g.msg:
        fr(110, 96, 100, 28, BLACK)
        box(110, 96, 100, 28, RED)
        txtb(140, 102, g.msg, RED)
    if g.pause:
        fr(70, 90, 180, 52, BLACK)
        box(70, 90, 180, 52, WHITE)
        txtb(136, 96, "PAUSED")
        txt(78, 116, "ENTER resume  CLEAR quit")


def render(g):
    if g.mon:
        draw_cam(g)
    else:
        draw_office(g)
    draw_hud(g)
    paint()


# ------------------------------ screens ------------------------------
STARS = [(random.randint(0, W - 1), random.randint(0, H - 1),
          random.randint(60, 200)) for _ in range(70)]
MENU = ["New Game", "Continue", "Key Test", "Quit"]


def draw_menu(sel):
    fr(0, 0, W, H, BLACK)
    for s in STARS:
        fr(s[0], s[1], 1, 1, (s[2], s[2], s[2]))
    face(0, 245, 130, 8.0, 0.16)
    circ(262, 102, 9, (232, 234, 255))
    circ(266, 100, 8, (12, 10, 12))
    ln(0, 72, W, 72, (110, 110, 110))
    ln(0, 75, W, 75, (60, 60, 60))
    ln(0, 78, W, 78, (110, 110, 110))
    y = 12
    for t in ("Five", "Nights", "at", "Freddy's"):
        txtb(18, y, t)
        y += 28
    for i in range(4):
        yy = 148 + 18 * i
        if sel == i:
            txt(14, yy, ">>")
        txt(46, yy, MENU[i])
    grain(60)
    paint()


SAVE_NIGHT = 1


def save_night(n):
    global SAVE_NIGHT
    SAVE_NIGHT = n
    try:
        f = open("fnaf1.sav", "w")
        f.write(str(n))
        f.close()
    except Exception:
        pass


def load_night():
    n = SAVE_NIGHT
    try:
        f = open("fnaf1.sav", "r")
        n = int(f.read())
        f.close()
    except Exception:
        pass
    if n < 1 or n > 5:
        n = 1
    return n


def keytest():
    t0 = now()
    last = "-"
    while now() - t0 < 90:
        r = rawkey()
        if r is not None and r != "" and r != 0 and r != -1:
            last = "raw=" + repr(r) + " act=" + key()
            if key() == "QUIT":
                return
        fr(0, 0, W, H, BLACK)
        txt(10, 10, "KEY TEST (CLEAR exits)")
        txt(10, 40, "Press keys. Last key:")
        txt(10, 64, last)
        txt(10, 100, "'?' = unmapped. Edit SK/IK")
        txt(10, 118, "tables at top of file.")
        paint()


def intro(n):
    fr(0, 0, W, H, BLACK)
    txtb(128, 94, "12:00 AM")
    txtb(136, 120, "Night %d" % n)
    paint()
    delay(2.5)


def win(n):
    for lab in ("5 AM", "6 AM"):
        fr(0, 0, W, H, BLACK)
        txtb(140, 108, lab)
        paint()
        delay(1.8)
    fr(0, 0, W, H, BLACK)
    txtb(100, 108, "Night %d complete!" % n)
    paint()
    delay(2.5)


def jumpscare(who):
    for i in range(26):
        if i % 2:
            fr(0, 0, W, H, (random.randint(0, 120), 0, 0))
        else:
            fr(0, 0, W, H, (random.randint(0, 40),) * 3)
        face(who, 160 + random.randint(-10, 10), 128 + random.randint(-8, 8),
             7.5 + (i % 3) * 0.6, 1.0, True)
        static(20)
        paint()
        delay(0.05)


def gameover():
    fr(0, 0, W, H, BLACK)
    static(300)
    txtb(116, 100, "GAME OVER", WHITE)
    txt(92, 130, "Press ENTER for menu", WHITE)
    paint()
    while True:
        if getk() == "OK":
            return


def ending():
    fr(0, 0, W, H, BLACK)
    txtb(60, 80, "YOU SURVIVED 5 NIGHTS!", (240, 220, 80))
    txt(76, 110, "Thanks for playing.")
    txt(76, 130, "Press ENTER for menu")
    paint()
    while True:
        if getk() == "OK":
            return


# ------------------------------- main loop ---------------------------
def play(n):
    g = new_night(n)
    intro(n)
    last = now()
    while g.state == 0:
        t = now()
        dt = t - last
        last = t
        if dt > 0.3:
            dt = 0.3
        k = getk()
        if k:
            handle(g, k)
        if not g.pause:
            update(g, dt)
        g.fr += 1
        render(g)
    if g.state == 1:
        win(n)
        return 'win'
    if g.state == 2:
        jumpscare(g.who)
        gameover()
        return 'dead'
    return 'quit'


def run_game(n):
    while n <= 5:
        save_night(n)
        r = play(n)
        if r != 'win':
            return
        n += 1
    save_night(1)
    ending()


def main():
    sel = 0
    while True:
        draw_menu(sel)
        k = getk()
        if k == "U":
            sel = (sel - 1) % 4
        elif k == "D":
            sel = (sel + 1) % 4
        elif k == "OK":
            if sel == 0:
                run_game(1)
            elif sel == 1:
                run_game(load_night())
            elif sel == 2:
                keytest()
            else:
                return


try:
    _TEST
except NameError:
    main()
