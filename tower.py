
# TOWERDEF.py - Tower Defense pre TI-84 Evo (CircuitPython)
# Styl: pixel-art (cierne pozadie, modre steny cesty, zlty kurzor)
# Povolene moduly: time + ti_draw + ti_system
import time
from ti_draw import *
from ti_system import *
 
# ---------------------------------------------------------------
# KONSTANTY DISPLEJA A MRIEZKY
# ---------------------------------------------------------------
SW = 319            # sirka grafickej plochy
SH = 209            # vyska grafickej plochy
COLS = 11           # stlpce mriezky
ROWS = 9            # riadky mriezky
CS = 20             # velkost policka v pixeloch
OY = 22             # y-posun mriezky (pod HUD)
PX = 221            # zaciatok praveho panelu
NCELL = COLS * ROWS
TOFF = 12           # posun pre draw_text (y = spodna hrana textu)
 
# ---------------------------------------------------------------
# FARBY (R,G,B)
# ---------------------------------------------------------------
BLACK = (0, 0, 0)
BG = (6, 6, 14)
NAVY = (10, 10, 50)
BLUE = (40, 40, 255)
WHITE = (255, 255, 255)
GRAY = (90, 90, 90)
LGRAY = (190, 190, 190)
YEL = (255, 220, 0)
GRN = (100, 255, 120)
RED = (255, 60, 60)
PEACH = (255, 190, 140)
PANEL = (24, 26, 36)
CYAN = (100, 230, 255)
GHOSTS = ((255, 40, 40), (255, 150, 200), (60, 230, 230), (255, 160, 40))
 
# ---------------------------------------------------------------
# VEZE: 0 = Gun, 1 = Snip, 2 = Ice
# ---------------------------------------------------------------
TNAME = ("Gun", "Snip", "Ice")
TCOST = (50, 100, 75)
TDMG = (5, 28, 2)
TRNG = (45, 100, 40)
TCD = (10, 45, 18)
BSPD = (7, 12, 6)
TCOL = ((80, 210, 100), (230, 60, 60), (100, 230, 255))
BCOL = (YEL, WHITE, CYAN)
 
# ---------------------------------------------------------------
# MAPY (waypointy v suradniciach policok)
# ---------------------------------------------------------------
MAPS = (
    ((0, 1), (8, 1), (8, 4), (2, 4), (2, 7), (10, 7)),
    ((0, 0), (10, 0), (10, 8), (2, 8), (2, 2), (8, 2), (8, 6), (4, 6), (4, 4), (6, 4)),
)
 
# ---------------------------------------------------------------
# HERNY STAV (globalne, aby sa nevytvarali nove objekty v slucke)
# ---------------------------------------------------------------
MAXE = 30
MAXB = 24
# nepriatel: [zivy, x, y, usek, hp, maxhp, rychlost, spomalenie, boss]
E = [[0, 0.0, 0.0, 0, 0, 0, 0.0, 0, 0] for i in range(MAXE)]
# strela: [zivy, x, y, cielIdx, dmg, druh]
B = [[0, 0.0, 0.0, 0, 0, 0] for i in range(MAXB)]
# veze: None alebo [typ, level, cooldown, investovane]
T = [None] * NCELL
PATHC = [0] * NCELL     # 1 = policko cesty
PR = []                 # obdlzniky cesty na kreslenie
PTS = []                # body cesty v pixeloch
NPTS = 0
 
money = 100
hp = 10
wave = 1
score = 0
hiscore = 0
speed = 1
curx = 0
cury = 0
wwait = 0
active = 0
qleft = 0
stimer = 0
msg = ""
msg_t = 0
 
 
# ---------------------------------------------------------------
# POMOCNE KRESLIACE FUNKCIE
# ---------------------------------------------------------------
def R(x, y, w, h, c):
    # vyplneny obdlznik danou farbou
    set_color(c[0], c[1], c[2])
    fill_rect(int(x), int(y), int(w), int(h))
 
 
def tx(x, y, s, c):
    # text; y = horna hrana textu (bez diakritiky!)
    set_color(c[0], c[1], c[2])
    draw_text(int(x), int(y) + TOFF, s)
 
 
def key():
    k = get_key()
    if k is None:
        return ""
    return k
 
 
def setmsg(s):
    global msg, msg_t
    msg = s
    msg_t = 45
 
 
def draw_ghost(x, y, c, big):
    # nepriatel v style Pac-Man duchov
    x = int(x)
    y = int(y)
    set_color(c[0], c[1], c[2])
    if big:
        fill_circle(x, y - 2, 8)
        fill_rect(x - 8, y - 2, 17, 11)
        R(x - 6, y + 7, 3, 3, BG)
        R(x - 1, y + 7, 3, 3, BG)
        R(x + 4, y + 7, 3, 3, BG)
        R(x - 6, y - 5, 4, 4, WHITE)
        R(x + 2, y - 5, 4, 4, WHITE)
        R(x - 5, y - 4, 2, 2, BLUE)
        R(x + 3, y - 4, 2, 2, BLUE)
    else:
        fill_circle(x, y - 1, 5)
        fill_rect(x - 5, y - 1, 11, 7)
        R(x - 3, y + 5, 2, 2, BG)
        R(x + 2, y + 5, 2, 2, BG)
        R(x - 3, y - 3, 3, 3, WHITE)
        R(x + 1, y - 3, 3, 3, WHITE)
        R(x - 2, y - 2, 1, 2, BLUE)
        R(x + 2, y - 2, 1, 2, BLUE)
 
 
def draw_tower(t, lvl, x, y):
    # pixel-art veza v policku s lavym hornym rohom (x,y)
    c = TCOL[t]
    if t == 0:
        R(x + 4, y + 7, 12, 9, c)
        R(x + 8, y + 2, 4, 6, WHITE)
        R(x + 4, y + 14, 12, 2, GRAY)
    elif t == 1:
        R(x + 5, y + 9, 10, 8, c)
        R(x + 9, y + 1, 2, 9, WHITE)
        R(x + 8, y + 11, 4, 2, YEL)
    else:
        R(x + 8, y + 3, 4, 14, c)
        R(x + 3, y + 8, 14, 4, c)
        R(x + 5, y + 5, 10, 10, c)
        R(x + 9, y + 9, 2, 2, WHITE)
    for i in range(lvl):
        R(x + 3 + i * 5, y + 17, 3, 2, YEL)
 
 
# ---------------------------------------------------------------
# STATISTIKY VEZ PODLA LEVELU
# ---------------------------------------------------------------
def t_dmg(t):
    return TDMG[t[0]] * (10 + 6 * (t[1] - 1)) // 10
 
 
def t_rng(t):
    return TRNG[t[0]] * (100 + 12 * (t[1] - 1)) // 100
 
 
def t_cd(t):
    c = TCD[t[0]] * (100 - 12 * (t[1] - 1)) // 100
    if c < 3:
        c = 3
    return c
 
 
def upg_cost(t):
    return TCOST[t[0]] * 12 // 10 * t[1]
 
 
# ---------------------------------------------------------------
# NASTAVENIE MAPY A NOVEJ HRY
# ---------------------------------------------------------------
def setup_map(mi):
    global PTS, NPTS, PR
    wp = MAPS[mi]
    PTS = [(-10, OY + wp[0][1] * CS + 10)]
    for p in wp:
        PTS.append((p[0] * CS + 10, OY + p[1] * CS + 10))
    NPTS = len(PTS)
    PR = []
    for i in range(NCELL):
        PATHC[i] = 0
    for i in range(len(wp) - 1):
        ax = wp[i][0]
        ay = wp[i][1]
        bx = wp[i + 1][0]
        by = wp[i + 1][1]
        x0 = min(ax, bx)
        y0 = min(ay, by)
        w = abs(ax - bx) + 1
        h = abs(ay - by) + 1
        PR.append((x0 * CS, OY + y0 * CS, w * CS, h * CS))
        for cy in range(y0, y0 + h):
            for cx in range(x0, x0 + w):
                PATHC[cy * COLS + cx] = 1
 
 
def reset_game():
    global money, hp, wave, score, speed, curx, cury
    global wwait, active, qleft, stimer, msg_t
    money = 100
    hp = 10
    wave = 1
    score = 0
    speed = 1
    curx = 5
    cury = 3
    wwait = 90
    active = 0
    qleft = 0
    stimer = 0
    msg_t = 0
    for e in E:
        e[0] = 0
    for b in B:
        b[0] = 0
    for i in range(NCELL):
        T[i] = None
 
 
# ---------------------------------------------------------------
# HERNA LOGIKA
# ---------------------------------------------------------------
def spawn():
    # vytvori nepriatela vo volnom slote; boss = posledny kazdej 5. vlny
    boss = 0
    if wave % 5 == 0 and qleft == 1:
        boss = 1
    h0 = 10 + wave * 6 + wave * wave // 2
    sp = 0.9 + 0.06 * wave
    if sp > 2.2:
        sp = 2.2
    if boss:
        h0 = h0 * 8
        sp = sp * 0.7
    for e in E:
        if e[0] == 0:
            e[0] = 1
            e[1] = float(PTS[0][0])
            e[2] = float(PTS[0][1])
            e[3] = 0
            e[4] = h0
            e[5] = h0
            e[6] = sp
            e[7] = 0
            e[8] = boss
            return True
    return False
 
 
def alive_count():
    n = 0
    for e in E:
        if e[0]:
            n += 1
    return n
 
 
def move_enemies():
    global hp
    for e in E:
        if e[0] == 0:
            continue
        sp = e[6]
        if e[7] > 0:
            e[7] -= 1
            sp = sp * 0.5
        nx = PTS[e[3] + 1][0]
        ny = PTS[e[3] + 1][1]
        dx = nx - e[1]
        dy = ny - e[2]
        d = abs(dx) + abs(dy)
        if d <= sp:
            e[1] = float(nx)
            e[2] = float(ny)
            e[3] += 1
            if e[3] >= NPTS - 1:
                # nepriatel presiel cestou -> strata zivota
                e[0] = 0
                if e[8]:
                    hp -= 3
                else:
                    hp -= 1
                setmsg("Leak! HP lost")
        else:
            e[1] += dx * sp / d
            e[2] += dy * sp / d
 
 
def hit(b, e):
    global money, score
    e[4] -= b[4]
    if b[5] == 2:
        e[7] = 60
    if e[4] <= 0 and e[0]:
        e[0] = 0
        if e[8]:
            money += 40
            score += 100
        else:
            money += 5 + wave // 3
            score += 10
    b[0] = 0
 
 
def move_bullets():
    for b in B:
        if b[0] == 0:
            continue
        e = E[b[3]]
        if e[0] == 0:
            b[0] = 0
            continue
        dx = e[1] - b[1]
        dy = e[2] - b[2]
        d = abs(dx) + abs(dy)
        s = BSPD[b[5]]
        if d <= s + 2:
            hit(b, e)
        else:
            b[1] += dx * s / d
            b[2] += dy * s / d
 
 
def fire(t, cx, cy, target):
    for b in B:
        if b[0] == 0:
            b[0] = 1
            b[1] = float(cx)
            b[2] = float(cy)
            b[3] = target
            b[4] = t_dmg(t)
            b[5] = t[0]
            return
 
 
def update_towers():
    for i in range(NCELL):
        t = T[i]
        if t is None:
            continue
        if t[2] > 0:
            t[2] -= 1
            continue
        cx = (i % COLS) * CS + 10
        cy = OY + (i // COLS) * CS + 10
        r = t_rng(t)
        r2 = r * r
        best = -1
        bp = -99999
        for j in range(MAXE):
            e = E[j]
            if e[0] == 0:
                continue
            dx = e[1] - cx
            dy = e[2] - cy
            if dx * dx + dy * dy <= r2:
                # cielime najdalej postupeneho nepriatela
                p = e[3] * 1000 - (abs(PTS[e[3] + 1][0] - e[1]) + abs(PTS[e[3] + 1][1] - e[2]))
                if p > bp:
                    bp = p
                    best = j
        if best >= 0:
            fire(t, cx, cy, best)
            t[2] = t_cd(t)
 
 
def step():
    # jeden logicky krok hry (pri 2x rychlosti sa vola dvakrat)
    global wwait, active, qleft, stimer, wave, money, score, hp
    if wwait > 0:
        wwait -= 1
        if wwait == 0:
            active = 1
            qleft = 5 + wave * 2
            if qleft > 36:
                qleft = 36
            stimer = 1
            if wave % 5 == 0:
                setmsg("BOSS wave!")
            else:
                setmsg("Wave " + str(wave))
    elif active and qleft > 0:
        stimer -= 1
        if stimer <= 0:
            if spawn():
                qleft -= 1
                stimer = 26 - wave
                if stimer < 10:
                    stimer = 10
    move_enemies()
    update_towers()
    move_bullets()
    if active and qleft == 0 and alive_count() == 0:
        # vlna dokoncena
        active = 0
        bonus = 10 + wave * 3
        money += bonus
        score += 50
        wave += 1
        wwait = 120
        setmsg("Clear! +$" + str(bonus))
    if hp < 0:
        hp = 0
 
 
# ---------------------------------------------------------------
# AKCIE HRACA
# ---------------------------------------------------------------
def do_build(t):
    global money
    i = cury * COLS + curx
    if PATHC[i]:
        setmsg("Road: no build")
    elif T[i] is not None:
        setmsg("Occupied")
    elif money < TCOST[t]:
        setmsg("Need $" + str(TCOST[t]))
    else:
        money -= TCOST[t]
        T[i] = [t, 1, 0, TCOST[t]]
 
 
def do_upgrade():
    global money
    t = T[cury * COLS + curx]
    if t is None:
        setmsg("No tower")
    elif t[1] >= 3:
        setmsg("Max level")
    else:
        c = upg_cost(t)
        if money < c:
            setmsg("Need $" + str(c))
        else:
            money -= c
            t[3] += c
            t[1] += 1
 
 
def do_sell():
    global money
    i = cury * COLS + curx
    t = T[i]
    if t is None:
        setmsg("No tower")
    else:
        money += t[3] * 7 // 10
        T[i] = None
 
 
# ---------------------------------------------------------------
# VYKRESLENIE HRY
# ---------------------------------------------------------------
def draw_panel():
    # pravy bocny panel: STORE / AKCIE / RYCHLOST / KONIEC
    R(PX - 1, 21, 1, 188, BLUE)
    R(PX, 21, SW - PX, 188, PANEL)
    i = cury * COLS + curx
    t = T[i]
    if t is not None:
        # kontextove akcie pre postavenu vezu
        tx(PX + 4, 24, TNAME[t[0]] + "  Lv " + str(t[1]), GRN)
        draw_tower(t[0], t[1], PX + 4, 42)
        tx(PX + 32, 42, "Dmg " + str(t_dmg(t)), WHITE)
        tx(PX + 32, 56, "Rng " + str(t_rng(t)), WHITE)
        if t[1] >= 3:
            tx(PX + 4, 90, "[ENT] Upg MAX", GRAY)
        else:
            c = upg_cost(t)
            if money >= c:
                tx(PX + 4, 90, "[ENT] Upg " + str(c) + "$", WHITE)
            else:
                tx(PX + 4, 90, "[ENT] Upg " + str(c) + "$", GRAY)
        tx(PX + 4, 108, "[DEL] Sell +" + str(t[3] * 7 // 10) + "$", YEL)
    elif PATHC[i]:
        tx(PX + 4, 24, "ROAD", GRN)
        tx(PX + 4, 44, "Enemies walk", LGRAY)
        tx(PX + 4, 58, "here. Move the", LGRAY)
        tx(PX + 4, 72, "cursor to an", LGRAY)
        tx(PX + 4, 86, "empty tile.", LGRAY)
    else:
        tx(PX + 4, 24, "STORE", GRN)
        for k in range(3):
            y0 = 38 + k * 38
            if money >= TCOST[k]:
                c = WHITE
            else:
                c = GRAY
            tx(PX + 4, y0, "[" + str(k + 1) + "] " + TNAME[k] + " " + str(TCOST[k]) + "$", c)
            if money >= TCOST[k]:
                draw_tower(k, 1, PX + 4, y0 + 14)
            else:
                R(PX + 8, y0 + 18, 12, 12, GRAY)
            tx(PX + 32, y0 + 14, "Dmg " + str(TDMG[k]), c)
            tx(PX + 32, y0 + 25, "Rng " + str(TRNG[k]), c)
    # sprava (chyby, vlny)
    if msg_t > 0:
        tx(PX + 4, 152, msg, RED)
    # spodok panelu
    R(PX, 168, SW - PX, 1, BLUE)
    tx(PX + 4, 172, "[+] Speed " + str(speed) + "x", YEL)
    tx(PX + 4, 188, "[ESC] Quit", LGRAY)
 
 
def draw_game():
    # --- mapa ---
    R(0, 21, PX - 1, 188, BG)
    for p in PR:
        R(max(0, p[0] - 2), p[1] - 2, p[2] + 4, p[3] + 4, BLUE)
    for p in PR:
        R(p[0], p[1], p[2], p[3], NAVY)
    # bodky na stavebnych polickach (ako pelety v Pac-Mane)
    set_color(PEACH[0], PEACH[1], PEACH[2])
    for i in range(NCELL):
        if PATHC[i] == 0 and T[i] is None:
            fill_rect((i % COLS) * CS + 9, OY + (i // COLS) * CS + 9, 2, 2)
    # --- veze ---
    for i in range(NCELL):
        t = T[i]
        if t is not None:
            draw_tower(t[0], t[1], (i % COLS) * CS, OY + (i // COLS) * CS)
    # --- nepriatelia + HP bary ---
    gc = GHOSTS[wave % 4]
    for e in E:
        if e[0] == 0:
            continue
        c = gc
        if e[7] > 0:
            c = CYAN
        draw_ghost(e[1], e[2], c, e[8])
        if e[8]:
            bw = 20
            by = int(e[2]) - 16
        else:
            bw = 12
            by = int(e[2]) - 10
        bx = int(e[1]) - bw // 2
        R(bx, by, bw, 2, RED)
        gw = bw * e[4] // e[5]
        if gw > 0:
            R(bx, by, gw, 2, GRN)
    # --- strely ---
    for b in B:
        if b[0]:
            c = BCOL[b[5]]
            R(b[1] - 1, b[2] - 1, 3, 3, c)
    # --- kurzor + dostrel ---
    kx = curx * CS
    ky = OY + cury * CS
    t = T[cury * COLS + curx]
    if t is not None:
        set_color(LGRAY[0], LGRAY[1], LGRAY[2])
        draw_circle(kx + 10, ky + 10, t_rng(t))
    set_color(YEL[0], YEL[1], YEL[2])
    draw_rect(kx, ky, CS, CS)
    draw_rect(kx + 1, ky + 1, CS - 2, CS - 2)
    # --- horny HUD ---
    R(0, 0, SW, 20, BLACK)
    R(0, 20, SW, 1, BLUE)
    tx(4, 4, "$: " + str(money), YEL)
    tx(66, 4, "HP: " + str(hp), RED)
    tx(124, 4, "W: " + str(wave), GRN)
    tx(172, 4, "S: " + str(score), WHITE)
    tx(250, 4, "HI " + str(hiscore), GRAY)
    # --- pravy panel ---
    draw_panel()
 
 
# ---------------------------------------------------------------
# UVODNE MENU
# ---------------------------------------------------------------
def menu():
    while True:
        R(0, 0, SW, SH, BG)
        set_color(BLUE[0], BLUE[1], BLUE[2])
        draw_rect(2, 2, SW - 5, SH - 5)
        draw_rect(4, 4, SW - 9, SH - 9)
        tx(96, 12, "TOWER DEFENSE", YEL)
        draw_ghost(70, 44, GHOSTS[0], 0)
        draw_ghost(110, 44, GHOSTS[1], 0)
        draw_ghost(150, 44, GHOSTS[2], 0)
        draw_ghost(190, 44, GHOSTS[3], 0)
        draw_ghost(240, 44, (180, 60, 230), 1)
        tx(70, 66, "[1] Klasicka zakruta", WHITE)
        tx(70, 84, "[2] Spirala", WHITE)
        tx(70, 102, "[ESC] Exit", GRAY)
        R(20, 122, 279, 1, BLUE)
        tx(20, 128, "Arrows: move cursor", GRN)
        tx(20, 142, "1 2 3: build Gun/Snip/Ice", GRN)
        tx(20, 156, "ENT: upgrade   DEL: sell", GRN)
        tx(20, 170, "+: speed 1x/2x  ESC: quit", GRN)
        tx(20, 186, "Boss every 5th wave!", YEL)
        paint_buffer()
        k = key()
        if k == "1":
            return 1
        if k == "2":
            return 2
        if k == "esc" or k == "clear":
            return 0
        time.sleep(0.05)
 
 
# ---------------------------------------------------------------
# HLAVNA HERNA SLUCKA
# ---------------------------------------------------------------
ACT = ("1", "2", "3", "enter", "del", "backspace", "+", "tab", "esc", "clear")
 
 
def game_over():
    # vrati 1 = restart, 0 = koniec
    global hiscore
    if score > hiscore:
        hiscore = score
    while True:
        draw_game()
        R(50, 60, 220, 96, BLACK)
        set_color(RED[0], RED[1], RED[2])
        draw_rect(50, 60, 220, 96)
        tx(116, 68, "GAME OVER", RED)
        tx(90, 92, "Wave reached: " + str(wave), WHITE)
        tx(90, 108, "Score: " + str(score), YEL)
        tx(90, 128, "[ENT] Restart", GRN)
        tx(90, 142, "[ESC] Exit", LGRAY)
        paint_buffer()
        k = key()
        if k == "enter":
            return 1
        if k == "esc" or k == "clear":
            return 0
        time.sleep(0.05)
 
 
def play(mi):
    global curx, cury, speed, msg_t
    setup_map(mi)
    reset_game()
    lastk = ""
    while True:
        raw = key()
        k = raw
        # akcie sa neopakuju pri drzani klavesu
        if k != "" and k == lastk and k in ACT:
            k = ""
        lastk = raw
        if k == "left" and curx > 0:
            curx -= 1
        elif k == "right" and curx < COLS - 1:
            curx += 1
        elif k == "up" and cury > 0:
            cury -= 1
        elif k == "down" and cury < ROWS - 1:
            cury += 1
        elif k == "1":
            do_build(0)
        elif k == "2":
            do_build(1)
        elif k == "3":
            do_build(2)
        elif k == "enter":
            do_upgrade()
        elif k == "del" or k == "backspace":
            do_sell()
        elif k == "+" or k == "tab":
            speed = 3 - speed
        elif k == "esc" or k == "clear":
            return 0
        for s in range(speed):
            step()
        if msg_t > 0:
            msg_t -= 1
        draw_game()
        paint_buffer()
        if hp <= 0:
            return game_over()
        time.sleep(0.03)
 
 
def main():
    use_buffer()
    try:
        set_pen("thin", "solid")
    except:
        pass
    m = menu()
    while m != 0:
        r = play(m - 1)
        if r == 0:
            break
    R(0, 0, SW, SH, BLACK)
    tx(100, 90, "Thanks for playing!", GRN)
    paint_buffer()
 
 
main()
 
