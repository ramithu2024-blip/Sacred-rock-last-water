import pygame
import random
import math
import sys
import json
import os

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

# ── DISPLAY ───────────────────────────────────────────────────────────────────
FULLSCREEN = True
if FULLSCREEN:
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
else:
    screen = pygame.display.set_mode((1280, 720))
W, H = screen.get_size()
pygame.display.set_caption("Sacred Rock: Last Water")
clock = pygame.time.Clock()

# ── SAVE FILE ─────────────────────────────────────────────────────────────────
SAVE_PATH = "savefile.json"

def save_game():
    data = {
        "day": day, "p_health": p_health, "p_hunger": p_hunger,
        "p_energy": p_energy, "p_water": p_water, "p_credits": p_credits,
        "p_trust": p_trust, "p_armor": p_armor, "p_weapon": p_weapon,
        "p_storage": p_storage, "water_stored": water_stored,
        "p_ammo": p_ammo, "p_walls": p_walls, "p_walls_r": p_walls_r,
        "difficulty": difficulty, "spring_water": spring_water,
        "px": px, "py": py
    }
    with open(SAVE_PATH, "w") as f:
        json.dump(data, f)
    set_msg("Game saved!", 120)

def load_game():
    global day, p_health, p_hunger, p_energy, p_water, p_credits
    global p_trust, p_armor, p_weapon, p_storage, water_stored
    global p_ammo, p_walls, p_walls_r, difficulty, spring_water, px, py
    if not os.path.exists(SAVE_PATH):
        return False
    with open(SAVE_PATH, "r") as f:
        data = json.load(f)
    day          = data.get("day", 1)
    p_health     = data.get("p_health", 100.0)
    p_hunger     = data.get("p_hunger", 100.0)
    p_energy     = data.get("p_energy", 100.0)
    p_water      = data.get("p_water", 0)
    p_credits    = data.get("p_credits", 20)
    p_trust      = data.get("p_trust", 60)
    p_armor      = data.get("p_armor", 0)
    p_weapon     = data.get("p_weapon", 0)
    p_storage    = data.get("p_storage", 10)
    water_stored = data.get("water_stored", 0)
    p_ammo       = data.get("p_ammo", 0)
    p_walls      = data.get("p_walls", 0)
    p_walls_r    = data.get("p_walls_r", 0)
    difficulty   = data.get("difficulty", "Normal")
    spring_water = data.get("spring_water", 100)
    px           = data.get("px", int(W*0.45))
    py           = data.get("py", int(H*0.42))
    return True

# ── SPRITES ───────────────────────────────────────────────────────────────────
def load_spr(path, size):
    try:
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (size, size))
    except:
        return None

def load_snd(path):
    try:
        return pygame.mixer.Sound(path)
    except:
        return None

SS   = 48
BASE = "assets/images/"
SPR_PLAYER     = load_spr(BASE + "player.png",          SS)
SPR_TRADER     = load_spr(BASE + "trader.png",          SS)
SPR_ALIEN      = load_spr(BASE + "alien.png",           SS)
SPR_ALIEN2     = load_spr(BASE + "alien2.png",          SS)
SPR_HUMANIFIED = load_spr(BASE + "alien_humanified.png",SS)
SPR_WALL       = load_spr(BASE + "wall.png",            48)
SPR_WALL_DMG   = load_spr(BASE + "wall_damaged.png",    48)
SPR_WALL_R     = load_spr(BASE + "wall_reinforced.png", 48)

SFX_HURT    = load_snd("assets/audio/sfx/hurt-e.ogg")
SFX_SHOOT   = load_snd("assets/audio/sfx/shoot-g.ogg")
SFX_COIN    = load_snd("assets/audio/sfx/coin-a.ogg")
SFX_ERROR   = load_snd("assets/audio/sfx/error-a.ogg")
SFX_SELECT  = load_snd("assets/audio/sfx/select-a.ogg")
SFX_EXPLODE = load_snd("assets/audio/sfx/explosion-a.ogg")
SFX_SIREN   = load_snd("assets/audio/sfx/siren.mp3")

for s in [SFX_HURT, SFX_SHOOT, SFX_COIN, SFX_ERROR, SFX_SELECT, SFX_EXPLODE]:
    if s: s.set_volume(0.5)
if SFX_SIREN: SFX_SIREN.set_volume(0.3)

def play(snd):
    if snd:
        try: snd.play()
        except: pass

# ── FONTS ─────────────────────────────────────────────────────────────────────
F_BIG  = pygame.font.SysFont("monospace", 32, bold=True)
F_MED  = pygame.font.SysFont("monospace", 20, bold=True)
F_SM   = pygame.font.SysFont("monospace", 15)
F_TINY = pygame.font.SysFont("monospace", 13)

# ── PALETTE ───────────────────────────────────────────────────────────────────
C = {
    "bg":       (15,  12,  20),
    "sand1":    (255, 224, 171),
    "sand2":    (218, 185, 132),
    "ocean1":   (29,  162, 216),
    "ocean2":   (4,   105, 151),
    "ocean3":   (0,   59,  97),
    "spring":   (180, 240, 255),
    "rock":     (110, 110, 110),
    "rock_d":   (46,  46,  46),
    "sacred":   (255, 240, 120),
    "leaf":     (46,  125,  50),
    "trunk":    (139,  90,  43),
    "player":   (240, 240, 240),
    "alien":    (80,  220,  80),
    "alien_d":  (30,  130,  30),
    "npc":      (255, 200,  80),
    "npc_d":    (180, 120,  20),
    "red":      (220,  50,  50),
    "green":    (50,  200,  50),
    "yellow":   (255, 220,  50),
    "blue":     (80,  160, 255),
    "purple":   (180,  80, 255),
    "white":    (255, 255, 255),
    "black":    (0,    0,   0),
    "grey":     (120, 120, 120),
    "dark":     (30,  25,  40),
    "panel":    (20,  16,  30),
    "trust_hi": (50,  200,  50),
    "trust_lo": (220,  50,  50),
    "water_c":  (80,  180, 255),
    "credits":  (255, 220,  80),
    "health":   (220,  50,  50),
    "hunger":   (220, 150,  50),
    "energy":   (80,  200, 255),
    "night":    (10,   5,  30),
    "rat":      (160, 120,  80),
    "wall_col": (140, 110,  70),
    "wall_r_col":(80,  80, 110),
}

# ── WORLD LAYOUT ──────────────────────────────────────────────────────────────
BEACH_TOP  = int(H * 0.12)
BEACH_END  = int(H * 0.68)
ROCK_X     = int(W * 0.45)
ROCK_Y     = int(H * 0.22)
STORAGE_X  = int(W * 0.72)
STORAGE_Y  = int(H * 0.45)
SHELTER_X  = int(W * 0.20)
SHELTER_Y  = int(H * 0.50)
TRADER_X   = int(W * 0.82)
TRADER_Y   = int(H * 0.60)

# ── GAME STATES ───────────────────────────────────────────────────────────────
STATE_TITLE    = 0
STATE_DIFF     = 1   # difficulty select
STATE_CUTSCENE = 2
STATE_PLAY     = 3
STATE_BUILD    = 4   # build mode
STATE_SHOP     = 5
STATE_INV      = 6   # inventory
STATE_PAUSE    = 7
STATE_GAMEOVER = 8
STATE_WIN      = 9

state = STATE_TITLE

# ── DIFFICULTY ────────────────────────────────────────────────────────────────
DIFFICULTIES = ["Easy", "Normal", "Hard", "Impossible"]
diff_sel     = 1
difficulty   = "Normal"

DIFF_SETTINGS = {
    "Easy":       {"alien_min":1,"alien_max":5, "wall_hp":200,"rat_rate":3600,"miss":0.05},
    "Normal":     {"alien_min":5,"alien_max":10,"wall_hp":120,"rat_rate":2400,"miss":0.15},
    "Hard":       {"alien_min":10,"alien_max":15,"wall_hp":70, "rat_rate":1800,"miss":0.25},
    "Impossible": {"alien_min":20,"alien_max":50,"wall_hp":20, "rat_rate":900, "miss":0.40},
}

def get_diff():
    return DIFF_SETTINGS[difficulty]

# ── PLAYER ────────────────────────────────────────────────────────────────────
px, py    = int(W * 0.45), int(H * 0.42)
PSPEED    = 4
PSIZE     = 11
p_health  = 100.0
p_hunger  = 100.0
p_energy  = 100.0
p_water   = 0
p_credits = 20
p_trust   = 60
p_armor   = 0
p_weapon  = 0        # 0=fists 1=knife 2=pistol
p_storage = 10
p_ammo    = 0        # pistol ammo
p_walls   = 0        # wall items in inventory
p_walls_r = 0        # reinforced wall items
water_stored = 0
tank_covered = False
COLLECT_RANGE  = 55
INTERACT_RANGE = 70

# ── HUNGER / ENERGY ───────────────────────────────────────────────────────────
hunger_tick = 0
energy_tick = 0
HUNGER_RATE = 1800
ENERGY_RATE = 900

# ── SPRING ────────────────────────────────────────────────────────────────────
spring_water   = 100
spring_regen   = 0
SPRING_REGEN   = 240
spring_damaged = False

# ── NPC ───────────────────────────────────────────────────────────────────────
npc_active  = False
npc_x       = TRADER_X
npc_y       = TRADER_Y
npc_timer   = 0
npc_arrive  = 600
NPC_STAY    = 1200
# Random price multiplier per visit
npc_price_mult = 1.0

# ── ALIENS ────────────────────────────────────────────────────────────────────
aliens            = []
alien_spawn_timer = 0
alien_wave        = 1
humanified_allies = []  # converted aliens that fight for you

# ── WALLS ─────────────────────────────────────────────────────────────────────
# Each wall: {x, y, hp, max_hp, reinforced}
placed_walls = []
WALL_SIZE    = 48
build_sel    = 0   # 0=wall 1=reinforced wall
BUILD_ITEMS  = ["Wall (5 CR)", "Reinforced Wall (15 CR)"]

# ── RATS ──────────────────────────────────────────────────────────────────────
rats        = []   # {x, y, vx, vy, timer}
rat_timer   = 0
RAT_SIZE    = 10

# ── TIME / DAY-NIGHT ──────────────────────────────────────────────────────────
game_time   = 0
day_length  = 7200
day         = 1
night_alpha = 0
launch_day  = 7

# ── MISSION ───────────────────────────────────────────────────────────────────
mission_msg   = ""
mission_timer = 0

# ── ANIMATIONS ────────────────────────────────────────────────────────────────
wave_time   = 0.0
flow_offset = 0.0
particles   = []
float_texts = []

# ── TREES ─────────────────────────────────────────────────────────────────────
random.seed(42)
trees = [(random.randint(60,W-60), random.randint(BEACH_TOP+20,BEACH_END-40))
         for _ in range(16)]
trees = [(tx,ty) for tx,ty in trees
         if math.hypot(tx-ROCK_X,ty-ROCK_Y)>90
         and math.hypot(tx-STORAGE_X,ty-STORAGE_Y)>70
         and math.hypot(tx-SHELTER_X,ty-SHELTER_Y)>70]
random.seed()

# ── SHOP ──────────────────────────────────────────────────────────────────────
BASE_SHOP = [
    {"name": "Cloth Armor",      "cost": 15,  "tag": "armor1",    "desc": "Reduces damage by 2"},
    {"name": "Light Armor",      "cost": 35,  "tag": "armor2",    "desc": "Reduces damage by 4"},
    {"name": "Knife",            "cost": 10,  "tag": "weapon1",   "desc": "Melee +1 damage"},
    {"name": "Pistol",           "cost": 30,  "tag": "weapon2",   "desc": "Ranged, needs ammo"},
    {"name": "Ammo x10",         "cost": 8,   "tag": "ammo",      "desc": "10 pistol rounds"},
    {"name": "Med Kit",          "cost": 12,  "tag": "medkit",    "desc": "Restores 40 HP"},
    {"name": "Food Pack",        "cost": 8,   "tag": "food",      "desc": "Restores 50 hunger"},
    {"name": "Storage Tank",     "cost": 20,  "tag": "storage_up","desc": "+10 storage capacity"},
    {"name": "Tank Cover",       "cost": 25,  "tag": "tank_cover","desc": "Stops rat contamination"},
    {"name": "Filter Kit",       "cost": 18,  "tag": "filter",    "desc": "Purify ocean water"},
    {"name": "Wall x3",          "cost": 15,  "tag": "buy_wall",  "desc": "3 placeable walls"},
    {"name": "Reinforced Wall x2","cost":25,  "tag": "buy_wall_r","desc": "2 strong walls"},
]
SHOP = []
shop_sel = 0

# ── CUTSCENE ──────────────────────────────────────────────────────────────────
CUTSCENE_SLIDES = [
    {
        "bg": (5, 5, 15),
        "title": "SCENE 1 — EARTH UNDER ATTACK",
        "lines": ["The planet has fallen into chaos.", "Alien forces have poisoned cities,",
                  "destroyed supply lines, and left", "humanity fighting for survival."],
        "speaker": "NARRATOR",
        "voice": "assets/audio/voice/narrator.mp3",
        "sfx":   "assets/audio/sfx/siren.mp3",
        "duration": 6000,
    },
    {
        "bg": (15, 5, 5),
        "title": "SCENE 2 — PRESIDENT'S BROADCAST",
        "lines": ["If you are hearing this,", "the world is already in its darkest hour.",
                  "NASA discovered a new Earth-like planet.", "It may become our last refuge."],
        "speaker": "PRESIDENT",
        "voice": "assets/audio/voice/president.mp3",
        "sfx": None,
        "duration": 7000,
    },
    {
        "bg": (5, 10, 20),
        "title": "SCENE 3 — MISSION BEGINS",
        "lines": ["Defend the spring.", "Collect water. Trade wisely.",
                  "Upgrade your gear.", "Survive until the launch window opens."],
        "speaker": "NASA OFFICER",
        "voice": "assets/audio/voice/nasa_officer.mp3",
        "sfx": None,
        "duration": 6000,
    },
]
cut_idx     = 0
cut_timer   = 0
cut_text_t  = 0   # for typewriter effect

# ── TITLE / INTRO ─────────────────────────────────────────────────────────────
title_pulse  = 0
intro_idx    = 0

# ── INVENTORY ─────────────────────────────────────────────────────────────────
inv_sel = 0

# ─────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def dist(ax, ay, bx, by):
    return math.hypot(ax-bx, ay-by)

def add_particle(x, y, col, count=6, speed=2.5):
    for _ in range(count):
        a = random.uniform(0, math.pi*2)
        v = random.uniform(0.5, speed)
        particles.append({"x":x,"y":y,"vx":math.cos(a)*v,"vy":math.sin(a)*v,
                           "life":random.randint(20,45),"col":col})

def add_float(x, y, text, col):
    float_texts.append({"x":x,"y":y,"vy":-1.2,"text":text,"col":col,"life":70})

def set_msg(msg, duration=200):
    global mission_msg, mission_timer
    mission_msg   = msg
    mission_timer = duration

def trust_change(amount, reason=""):
    global p_trust
    p_trust = max(0, min(100, p_trust + amount))
    if amount != 0:
        col = C["green"] if amount > 0 else C["red"]
        add_float(int(W*0.5), int(H*0.08),
                  f"Trust {'+'if amount>0 else ''}{amount} {reason}", col)

def get_alien_count_range():
    d = get_diff()
    mn = d["alien_min"]
    mx = d["alien_max"]
    progress = min(day / launch_day, 1.0)
    cur_max = int(mn + (mx - mn) * progress)
    return mn, cur_max

def spawn_alien():
    if difficulty == "Impossible":
        count = random.randint(3, 8)
    else:
        count = 1
    for _ in range(count):
        side = random.choice(["left","right","top"])
        if side == "left":   ax, ay = -20, random.randint(BEACH_TOP, BEACH_END)
        elif side == "right": ax, ay = W+20, random.randint(BEACH_TOP, BEACH_END)
        else:                ax, ay = random.randint(0,W), BEACH_TOP-20
        speed = 1.0 + alien_wave * 0.25
        if difficulty == "Impossible": speed *= 2.5
        hp = 2 + alien_wave
        if difficulty == "Impossible": hp = 999  # invincible on impossible
        aliens.append({"x":float(ax),"y":float(ay),"hp":hp,"max_hp":hp,
                        "speed":speed,"atk_timer":0,"stunned":0,
                        "type2": random.random() < 0.3,
                        "invincible": difficulty == "Impossible"})

def spawn_rat():
    rx = random.choice([random.randint(0,100), random.randint(W-100,W)])
    ry = random.randint(BEACH_TOP, BEACH_END)
    angle = math.atan2(STORAGE_Y - ry, STORAGE_X - rx)
    speed = random.uniform(1.5, 2.5)
    rats.append({"x":float(rx),"y":float(ry),
                 "vx":math.cos(angle)*speed,
                 "vy":math.sin(angle)*speed,
                 "timer":0})

def apply_item(tag):
    global p_armor, p_weapon, p_health, p_hunger, p_storage
    global p_ammo, p_walls, p_walls_r, tank_covered
    if tag == "armor1":     p_armor    = max(p_armor, 1)
    elif tag == "armor2":   p_armor    = max(p_armor, 2)
    elif tag == "weapon1":  p_weapon   = max(p_weapon, 1)
    elif tag == "weapon2":  p_weapon   = max(p_weapon, 2)
    elif tag == "ammo":     p_ammo    += 10; add_float(px,py,"Ammo +10",C["yellow"])
    elif tag == "medkit":
        p_health = min(100, p_health + 40)
        add_float(px,py,"HP +40",C["health"])
    elif tag == "food":
        p_hunger = min(100, p_hunger + 50)
        add_float(px,py,"Hunger +50",C["hunger"])
    elif tag == "storage_up":
        p_storage = min(p_storage+10, 50)
        add_float(px,py,"Storage +10",C["water_c"])
    elif tag == "tank_cover":
        tank_covered = True
        add_float(STORAGE_X,STORAGE_Y,"Tank covered!",C["green"])
    elif tag == "buy_wall":
        p_walls += 3
        add_float(px,py,"Walls +3",C["wall_col"])
    elif tag == "buy_wall_r":
        p_walls_r += 2
        add_float(px,py,"Reinforced +2",C["wall_r_col"])

def randomize_shop_prices():
    global SHOP
    SHOP = []
    for item in BASE_SHOP:
        mult = random.uniform(0.7, 1.4)
        new_cost = max(1, int(item["cost"] * mult))
        SHOP.append({**item, "cost": new_cost})

def try_place_wall(mx, my):
    global p_walls, p_walls_r
    gx = (mx // WALL_SIZE) * WALL_SIZE
    gy = (my // WALL_SIZE) * WALL_SIZE
    # Check not already placed there
    for w in placed_walls:
        if w["x"] == gx and w["y"] == gy:
            play(SFX_ERROR)
            return
    if build_sel == 0 and p_walls > 0:
        d    = get_diff()
        hp   = d["wall_hp"]
        placed_walls.append({"x":gx,"y":gy,"hp":hp,"max_hp":hp,"reinforced":False})
        p_walls -= 1
        play(SFX_COIN)
    elif build_sel == 1 and p_walls_r > 0:
        d    = get_diff()
        hp   = d["wall_hp"] * 3
        placed_walls.append({"x":gx,"y":gy,"hp":hp,"max_hp":hp,"reinforced":True})
        p_walls_r -= 1
        play(SFX_COIN)
    else:
        play(SFX_ERROR)
        set_msg("No walls in inventory! Buy from trader.", 150)

def try_fire_gun(mx, my):
    global p_ammo
    if p_weapon < 2:
        play(SFX_ERROR)
        set_msg("No gun equipped!", 100)
        return
    if p_ammo <= 0:
        play(SFX_ERROR)
        set_msg("Out of ammo!", 100)
        return
    miss_chance = get_diff()["miss"]
    p_ammo -= 1
    play(SFX_SHOOT)
    # Find nearest alien to mouse
    best = None
    best_d = 999999
    for a in aliens:
        d = dist(mx, my, a["x"], a["y"])
        if d < best_d:
            best_d = d
            best = a
    if best and best_d < 200:
        if random.random() < miss_chance:
            add_float(int(best["x"]),int(best["y"]),"MISS!",C["grey"])
            return
        if not best.get("invincible"):
            best["hp"] -= 3 + p_weapon
            add_particle(int(best["x"]),int(best["y"]),C["green"],4)
            add_float(int(best["x"]),int(best["y"]),f"-{3+p_weapon}",C["red"])
            if best["hp"] <= 0:
                aliens.remove(best)
                p_credits += 3
                trust_change(2,"(defended)")
                add_float(int(best["x"]),int(best["y"]),"CR +3",C["credits"])
                play(SFX_EXPLODE)
        else:
            add_float(int(best["x"]),int(best["y"]),"INVINCIBLE!",C["purple"])

# ─────────────────────────────────────────────────────────────────────────────
# DRAW WORLD
# ─────────────────────────────────────────────────────────────────────────────

def draw_background():
    sky_top = C["night"] if night_alpha > 180 else C["bg"]
    screen.fill(sky_top, (0, 0, W, BEACH_TOP))
    band = (BEACH_END - BEACH_TOP) // 2
    pygame.draw.rect(screen, C["sand1"], (0, BEACH_TOP,      W, band))
    pygame.draw.rect(screen, C["sand2"], (0, BEACH_TOP+band, W, band+4))
    ow = H - BEACH_END
    pygame.draw.rect(screen, (29,162,216), (0, BEACH_END,        W, ow//3))
    pygame.draw.rect(screen, (4,105,151),  (0, BEACH_END+ow//3,  W, ow//3))
    pygame.draw.rect(screen, (0,59,97),    (0, BEACH_END+2*ow//3,W, ow//3+4))
    for wx in range(0, W, 20):
        wy = BEACH_END + int(5 * math.sin(wx*0.03 + wave_time))
        pygame.draw.circle(screen, C["spring"], (wx, wy), 2)

def draw_trees():
    for tx, ty in trees:
        pygame.draw.line(screen, C["trunk"], (tx, ty), (tx, ty-38), 5)
        for angle in range(0, 360, 60):
            r = math.radians(angle + wave_time*8)
            lx = tx + int(math.cos(r)*26)
            ly = (ty-36) + int(math.sin(r)*10)
            pygame.draw.ellipse(screen, C["leaf"], (lx-11,ly-5,22,11))

def draw_sacred_rock():
    glow_r = 38 + int(4*math.sin(wave_time*2))
    glow_surf = pygame.Surface((glow_r*2, glow_r*2), pygame.SRCALPHA)
    pygame.draw.circle(glow_surf, (255,240,120,40), (glow_r,glow_r), glow_r)
    screen.blit(glow_surf, (ROCK_X-glow_r, ROCK_Y-glow_r))
    pygame.draw.ellipse(screen, C["rock_d"], (ROCK_X-26,ROCK_Y-14,52,30))
    pygame.draw.ellipse(screen, C["rock"],   (ROCK_X-24,ROCK_Y-16,48,28))
    r_anim = int(flow_offset)%3
    pygame.draw.ellipse(screen, (29,162,216), (ROCK_X-14,ROCK_Y-6+r_anim,28,14))
    pygame.draw.ellipse(screen, C["spring"],  (ROCK_X-10,ROCK_Y-4+r_anim,20,10))
    lbl = F_TINY.render("SACRED ROCK", True, C["sacred"])
    screen.blit(lbl, (ROCK_X - lbl.get_width()//2, ROCK_Y-32))
    sw_lbl = F_TINY.render(f"Spring: {spring_water}", True, C["spring"])
    screen.blit(sw_lbl, (ROCK_X - sw_lbl.get_width()//2, ROCK_Y+20))
    if spring_damaged:
        dmg = F_TINY.render("DAMAGED!", True, C["red"])
        screen.blit(dmg, (ROCK_X - dmg.get_width()//2, ROCK_Y+34))

def draw_storage():
    col = C["grey"] if not tank_covered else (80,180,80)
    pygame.draw.rect(screen, C["rock_d"], (STORAGE_X-22,STORAGE_Y-28,44,56), border_radius=4)
    pygame.draw.rect(screen, col,         (STORAGE_X-20,STORAGE_Y-26,40,52), border_radius=4)
    fill_h = int(48 * (water_stored / max(p_storage,1)))
    if fill_h > 0:
        pygame.draw.rect(screen, C["water_c"],
                         (STORAGE_X-18, STORAGE_Y+24-fill_h, 36, fill_h), border_radius=2)
    lbl = F_TINY.render(f"STORAGE {water_stored}/{p_storage}", True, C["white"])
    screen.blit(lbl, (STORAGE_X - lbl.get_width()//2, STORAGE_Y+32))
    if tank_covered:
        cv = F_TINY.render("COVERED", True, C["green"])
        screen.blit(cv, (STORAGE_X - cv.get_width()//2, STORAGE_Y+44))

def draw_shelter():
    pts = [(SHELTER_X-35,SHELTER_Y+20),(SHELTER_X,SHELTER_Y-20),(SHELTER_X+35,SHELTER_Y+20)]
    pygame.draw.polygon(screen, C["rock_d"], pts)
    pygame.draw.polygon(screen, C["grey"],
                        [(SHELTER_X-32,SHELTER_Y+18),(SHELTER_X,SHELTER_Y-16),(SHELTER_X+32,SHELTER_Y+18)])
    pygame.draw.rect(screen, C["rock_d"], (SHELTER_X-10,SHELTER_Y+4,20,16))
    lbl = F_TINY.render("SHELTER", True, C["white"])
    screen.blit(lbl, (SHELTER_X - lbl.get_width()//2, SHELTER_Y+24))

def draw_walls():
    for w in placed_walls:
        spr = SPR_WALL_R if w["reinforced"] else (SPR_WALL_DMG if w["hp"] < w["max_hp"]*0.4 else SPR_WALL)
        if spr:
            screen.blit(spr, (w["x"], w["y"]))
        else:
            col = C["wall_r_col"] if w["reinforced"] else C["wall_col"]
            if w["hp"] < w["max_hp"]*0.4: col = C["red"]
            pygame.draw.rect(screen, col, (w["x"],w["y"],WALL_SIZE,WALL_SIZE), border_radius=4)
        # HP bar
        bw = WALL_SIZE
        hf = int(bw * w["hp"] / w["max_hp"])
        pygame.draw.rect(screen, C["red"],   (w["x"], w["y"]-6, bw, 4))
        pygame.draw.rect(screen, C["green"], (w["x"], w["y"]-6, hf, 4))

def draw_npc():
    if not npc_active: return
    half = SS // 2
    if SPR_TRADER:
        screen.blit(SPR_TRADER, (npc_x-half, npc_y-half))
    else:
        pygame.draw.circle(screen, C["npc_d"], (npc_x,npc_y), 14)
        pygame.draw.circle(screen, C["npc"],   (npc_x,npc_y), 12)
    lbl = F_TINY.render("TRADER", True, C["npc"])
    screen.blit(lbl, (npc_x - lbl.get_width()//2, npc_y-half-14))
    pr = half + 4 + int(3*math.sin(wave_time*3))
    pygame.draw.circle(screen, C["npc"], (npc_x,npc_y), pr, 1)
    if dist(px,py,npc_x,npc_y) < INTERACT_RANGE:
        hint = F_SM.render("[E] Trade", True, C["yellow"])
        screen.blit(hint, (npc_x - hint.get_width()//2, npc_y-half-28))

def draw_rats():
    for r in rats:
        rx, ry = int(r["x"]), int(r["y"])
        pygame.draw.ellipse(screen, C["rat"], (rx-RAT_SIZE, ry-RAT_SIZE//2, RAT_SIZE*2, RAT_SIZE))
        pygame.draw.circle(screen, (80,40,20), (rx+RAT_SIZE-2, ry-2), 3)
        # Tail
        pygame.draw.line(screen, C["rat"], (rx-RAT_SIZE, ry), (rx-RAT_SIZE-8, ry+4), 2)
        # Warning indicator
        warn = F_TINY.render("RAT!", True, C["yellow"])
        screen.blit(warn, (rx - warn.get_width()//2, ry-18))

def draw_humanified():
    half = SS//2
    for a in humanified_allies:
        ax, ay = int(a["x"]), int(a["y"])
        if SPR_HUMANIFIED:
            screen.blit(SPR_HUMANIFIED, (ax-half, ay-half))
        else:
            pygame.draw.circle(screen, C["blue"], (ax,ay), 14)
        lbl = F_TINY.render("ALLY", True, C["blue"])
        screen.blit(lbl, (ax - lbl.get_width()//2, ay-half-14))

def draw_player():
    half = SS//2
    if SPR_PLAYER:
        screen.blit(SPR_PLAYER, (int(px)-half, int(py)-half))
    else:
        col = C["player"] if p_health > 30 else C["red"]
        pygame.draw.circle(screen, C["rock_d"], (int(px),int(py)), PSIZE+2)
        pygame.draw.circle(screen, col,         (int(px),int(py)), PSIZE)
    if p_health < 30 and int(wave_time*6) % 2 == 0:
        pygame.draw.circle(screen, C["red"], (int(px),int(py)), half+3, 2)
    if p_water > 0:
        pygame.draw.rect(screen, C["water_c"],
                         (int(px)+half-4, int(py)-10, 8, 14), border_radius=2)
    if p_weapon == 2:
        pygame.draw.line(screen, C["grey"],
                         (int(px), int(py)), (int(px)+half+4, int(py)-8), 3)

def draw_aliens():
    half = SS//2
    for a in aliens:
        ax, ay = int(a["x"]), int(a["y"])
        spr = SPR_ALIEN2 if a.get("type2") else SPR_ALIEN
        if spr:
            screen.blit(spr, (ax-half, ay-half))
        else:
            pygame.draw.circle(screen, C["alien_d"], (ax,ay), 12)
            pygame.draw.circle(screen, C["alien"],   (ax,ay), 10)
        if a.get("invincible"):
            ir = half + 4 + int(3*math.sin(wave_time*4))
            pygame.draw.circle(screen, C["purple"], (ax,ay), ir, 2)
        bw   = 32
        hfill = int(bw * max(0, a["hp"]) / max(a["max_hp"],1))
        if not a.get("invincible"):
            pygame.draw.rect(screen, C["red"],   (ax-bw//2, ay-half-8, bw, 5))
            pygame.draw.rect(screen, C["green"], (ax-bw//2, ay-half-8, hfill, 5))

def draw_particles():
    for p2 in particles:
        pygame.draw.circle(screen, p2["col"], (int(p2["x"]),int(p2["y"])), 3)

def draw_float_texts():
    for ft in float_texts:
        s = F_SM.render(ft["text"], True, ft["col"])
        screen.blit(s, (int(ft["x"]) - s.get_width()//2, int(ft["y"])))

def draw_night_overlay():
    if night_alpha > 0:
        overlay = pygame.Surface((W,H), pygame.SRCALPHA)
        overlay.fill((10,5,30,min(night_alpha,160)))
        screen.blit(overlay,(0,0))

def draw_crosshair(mx, my):
    if p_weapon == 2:
        pygame.draw.circle(screen, C["red"], (mx,my), 12, 1)
        pygame.draw.line(screen, C["red"], (mx-6,my),(mx+6,my),1)
        pygame.draw.line(screen, C["red"], (mx,my-6),(mx,my+6),1)

def draw_build_overlay(mx, my):
    gx = (mx // WALL_SIZE) * WALL_SIZE
    gy = (my // WALL_SIZE) * WALL_SIZE
    col = C["wall_r_col"] if build_sel == 1 else C["wall_col"]
    s = pygame.Surface((WALL_SIZE,WALL_SIZE), pygame.SRCALPHA)
    s.fill((*col, 100))
    screen.blit(s, (gx,gy))
    pygame.draw.rect(screen, col, (gx,gy,WALL_SIZE,WALL_SIZE), 2)

def draw_ui():
    pygame.draw.rect(screen, C["panel"], (0,0,W,52))
    pygame.draw.line(screen, C["grey"], (0,52),(W,52),1)

    BAR_W = 100
    def bar(x, y, val, mx, col, label):
        pygame.draw.rect(screen, C["rock_d"], (x,y,BAR_W,14), border_radius=3)
        fill = int(BAR_W * max(0,min(val,mx)) / max(mx,1))
        pygame.draw.rect(screen, col, (x,y,fill,14), border_radius=3)
        lbl = F_TINY.render(label, True, C["white"])
        screen.blit(lbl, (x,y-14))

    bar(10,  30, p_health, 100, C["health"],  "HEALTH")
    bar(130, 30, p_hunger, 100, C["hunger"],  "HUNGER")
    bar(250, 30, p_energy, 100, C["energy"],  "ENERGY")
    bar(370, 30, p_trust,  100,
        C["trust_hi"] if p_trust > 50 else C["trust_lo"], "TRUST")

    w_lbl = F_MED.render(f"💧{p_water}", True, C["water_c"])
    screen.blit(w_lbl, (490, 16))

    c_lbl = F_MED.render(f"CR:{p_credits}", True, C["credits"])
    screen.blit(c_lbl, (580, 16))

    ammo_lbl = F_MED.render(f"AMO:{p_ammo}", True, C["yellow"])
    screen.blit(ammo_lbl, (680, 16))

    wall_lbl = F_TINY.render(f"W:{p_walls} RW:{p_walls_r}", True, C["wall_col"])
    screen.blit(wall_lbl, (790, 20))

    d_lbl = F_MED.render(f"DAY {day}/{launch_day}", True, C["white"])
    screen.blit(d_lbl, (W-160, 16))

    # Difficulty badge
    dcol = {"Easy":C["green"],"Normal":C["yellow"],"Hard":C["red"],"Impossible":C["purple"]}[difficulty]
    dl = F_TINY.render(difficulty.upper(), True, dcol)
    screen.blit(dl, (W-160, 4))

    # Interaction hints
    if dist(px,py,ROCK_X,ROCK_Y) < COLLECT_RANGE and spring_water > 0:
        h = F_SM.render("[E] Collect water", True, C["spring"])
        screen.blit(h, (ROCK_X - h.get_width()//2, ROCK_Y+42))
    if dist(px,py,STORAGE_X,STORAGE_Y) < INTERACT_RANGE:
        h = F_SM.render("[E] Store water", True, C["water_c"])
        screen.blit(h, (STORAGE_X - h.get_width()//2, STORAGE_Y+50))

    # Mission message
    if mission_timer > 0:
        msg_s = F_MED.render(mission_msg, True, C["yellow"])
        screen.blit(msg_s, (W//2 - msg_s.get_width()//2, int(H*0.88)))

    # Bottom hints
    wnames = ["FISTS","KNIFE","PISTOL"]
    anames = ["NONE","CLOTH","LIGHT","HEAVY"]
    wi = F_TINY.render(f"WPN:{wnames[p_weapon]}  ARM:{anames[p_armor]}  [B]Build  [TAB]Inv  [F5]Save  [ESC]Pause", True, C["grey"])
    screen.blit(wi, (W//2 - wi.get_width()//2, H-18))

    # Build mode indicator
    if state == STATE_BUILD:
        bm = F_MED.render(f"BUILD MODE — {BUILD_ITEMS[build_sel]}  [1/2] select  [ESC] exit", True, C["sacred"])
        screen.blit(bm, (W//2 - bm.get_width()//2, int(H*0.92)))

# ─────────────────────────────────────────────────────────────────────────────
# SCREENS
# ─────────────────────────────────────────────────────────────────────────────

def draw_title():
    screen.fill(C["bg"])
    random.seed(7)
    for _ in range(80):
        sx = random.randint(0,W)
        sy = random.randint(0, int(H*0.6))
        br = int(180 + 60*math.sin(wave_time + sx*0.1))
        pygame.draw.circle(screen,(br,br,br),(sx,sy),1)
    random.seed()
    for bx in range(0,W,3):
        by = int(H*0.65) + int(8*math.sin(bx*0.02+wave_time))
        pygame.draw.line(screen,(4,105,151),(bx,by),(bx,H),1)

    pulse = 1 + 0.05*math.sin(title_pulse*0.05)
    t1 = F_BIG.render("SACRED ROCK", True, C["sacred"])
    t2 = F_BIG.render("LAST WATER",  True, C["water_c"])
    screen.blit(t1, (W//2 - int(t1.get_width()*pulse)//2, int(H*0.28)))
    screen.blit(t2, (W//2 - int(t2.get_width()*pulse)//2, int(H*0.38)))

    sub = F_SM.render("A survival game about humanity's last pure water", True, C["grey"])
    screen.blit(sub, (W//2-sub.get_width()//2, int(H*0.50)))

    blink = int(wave_time*2) % 2
    if blink:
        start = F_MED.render("[ PRESS ENTER TO BEGIN ]", True, C["white"])
        screen.blit(start, (W//2-start.get_width()//2, int(H*0.60)))

    # Save file indicator
    if os.path.exists(SAVE_PATH):
        sv = F_TINY.render("[ L ] Load saved game", True, C["green"])
        screen.blit(sv, (W//2-sv.get_width()//2, int(H*0.68)))

    ctrl = F_TINY.render("ESC = quit", True, C["grey"])
    screen.blit(ctrl, (W//2-ctrl.get_width()//2, int(H*0.90)))


def draw_difficulty():
    screen.fill(C["dark"])
    t = F_BIG.render("SELECT DIFFICULTY", True, C["white"])
    screen.blit(t, (W//2-t.get_width()//2, int(H*0.15)))

    descs = {
        "Easy":       "Aliens: 1→5  |  Walls: Strong  |  Rats: Rare  |  Miss: 5%",
        "Normal":     "Aliens: 5→10 |  Walls: Medium  |  Rats: Normal|  Miss: 15%",
        "Hard":       "Aliens: 10→15|  Walls: Weak    |  Rats: Often |  Miss: 25%",
        "Impossible": "SWARMS  |  INVINCIBLE ALIENS  |  ONE TOUCH = DEATH",
    }
    cols = [C["green"], C["yellow"], C["red"], C["purple"]]

    for i, d in enumerate(DIFFICULTIES):
        iy = int(H*0.32) + i*90
        selected = i == diff_sel
        bg = (40,35,60) if selected else C["panel"]
        pygame.draw.rect(screen, bg, (W//2-280, iy-10, 560, 75), border_radius=8)
        if selected:
            pygame.draw.rect(screen, cols[i], (W//2-280, iy-10, 560, 75), 2, border_radius=8)
        name_s = F_MED.render(f"{'> ' if selected else '  '}{d}", True, cols[i])
        screen.blit(name_s, (W//2-260, iy+2))
        desc_s = F_TINY.render(descs[d], True, C["grey"])
        screen.blit(desc_s, (W//2-260, iy+28))

    hint = F_SM.render("UP/DOWN select  |  ENTER confirm", True, C["grey"])
    screen.blit(hint, (W//2-hint.get_width()//2, int(H*0.88)))


def draw_cutscene():
    if cut_idx >= len(CUTSCENE_SLIDES): return
    slide = CUTSCENE_SLIDES[cut_idx]
    screen.fill(slide["bg"])

    # Vignette
    ov = pygame.Surface((W,H), pygame.SRCALPHA)
    for i in range(80):
        alpha = int(i * 1.5)
        pygame.draw.rect(ov, (0,0,0,alpha), (i,i,W-2*i,H-2*i), 2)
    screen.blit(ov,(0,0))

    # Speaker label
    spk = F_SM.render(f"[ {slide['speaker']} ]", True, C["sacred"])
    screen.blit(spk, (80, int(H*0.55)))

    # Typewriter text
    all_text = " ".join(slide["lines"])
    shown = all_text[:cut_text_t//3]
    y = int(H*0.62)
    for line in slide["lines"]:
        chars_shown = min(len(line), max(0, cut_text_t//3 - sum(len(l)+1 for l in slide["lines"][:slide["lines"].index(line)])))
        shown_line = line[:chars_shown]
        s = F_MED.render(shown_line, True, C["white"])
        screen.blit(s, (80, y))
        y += 36

    # Progress
    prog = cut_timer / slide["duration"]
    pygame.draw.rect(screen, C["grey"],  (80, H-40, W-160, 4))
    pygame.draw.rect(screen, C["sacred"],(80, H-40, int((W-160)*prog), 4))

    num = F_TINY.render(f"{cut_idx+1}/{len(CUTSCENE_SLIDES)}  ENTER=skip  ESC=skip all", True, C["grey"])
    screen.blit(num, (W//2-num.get_width()//2, H-24))


def draw_shop():
    ov = pygame.Surface((W,H), pygame.SRCALPHA)
    ov.fill((0,0,0,170))
    screen.blit(ov,(0,0))

    pw, ph = 600, 500
    px2 = W//2 - pw//2
    py2 = H//2 - ph//2
    pygame.draw.rect(screen, C["panel"],  (px2,py2,pw,ph), border_radius=10)
    pygame.draw.rect(screen, C["npc"],    (px2,py2,pw,ph), 2, border_radius=10)

    title_s = F_MED.render("TRADER SHOP", True, C["npc"])
    screen.blit(title_s, (W//2-title_s.get_width()//2, py2+12))

    # Price notice
    pm = npc_price_mult
    pcol = C["green"] if pm < 1.0 else (C["red"] if pm > 1.2 else C["yellow"])
    pnotice = F_TINY.render(f"Market: {'CHEAP' if pm<1.0 else 'EXPENSIVE' if pm>1.2 else 'NORMAL'} ({int(pm*100)}%)", True, pcol)
    screen.blit(pnotice, (px2+16, py2+38))

    cred_s = F_SM.render(f"Credits: {p_credits}  |  Bottle: {p_water}  |  Stored: {water_stored}", True, C["credits"])
    screen.blit(cred_s, (px2+16, py2+56))

    for i, item in enumerate(SHOP):
        iy = py2 + 82 + i*32
        if iy > py2+ph-50: break
        col = C["white"] if i != shop_sel else C["sacred"]
        bg  = C["dark"] if i != shop_sel else (50,40,10)
        pygame.draw.rect(screen, bg, (px2+8,iy-2,pw-16,28), border_radius=3)
        name_s = F_SM.render(f"{'>' if i==shop_sel else ' '} {item['name']:22s}  {item['cost']:3d} CR", True, col)
        screen.blit(name_s, (px2+16, iy))
        desc_s = F_TINY.render(item["desc"], True, C["grey"])
        screen.blit(desc_s, (px2+370, iy+4))

    hint = F_TINY.render("UP/DOWN  ENTER:buy  S:sell water(+5CR)  E:close", True, C["grey"])
    screen.blit(hint, (W//2-hint.get_width()//2, py2+ph-24))


def draw_inventory():
    ov = pygame.Surface((W,H), pygame.SRCALPHA)
    ov.fill((0,0,0,170))
    screen.blit(ov,(0,0))

    pw, ph = 500, 420
    px2 = W//2 - pw//2
    py2 = H//2 - ph//2
    pygame.draw.rect(screen, C["panel"], (px2,py2,pw,ph), border_radius=10)
    pygame.draw.rect(screen, C["blue"],  (px2,py2,pw,ph), 2, border_radius=10)

    t = F_MED.render("INVENTORY", True, C["blue"])
    screen.blit(t, (W//2-t.get_width()//2, py2+12))

    items = [
        ("Health",         f"{int(p_health)}/100",  C["health"]),
        ("Hunger",         f"{int(p_hunger)}/100",  C["hunger"]),
        ("Energy",         f"{int(p_energy)}/100",  C["energy"]),
        ("Trust",          f"{int(p_trust)}/100",   C["trust_hi"] if p_trust>50 else C["trust_lo"]),
        ("Water (bottle)", f"{p_water}/5",           C["water_c"]),
        ("Water (stored)", f"{water_stored}/{p_storage}", C["water_c"]),
        ("Credits",        f"{p_credits} CR",        C["credits"]),
        ("Ammo",           f"{p_ammo} rounds",       C["yellow"]),
        ("Walls",          f"{p_walls}",             C["wall_col"]),
        ("Reinforced Walls",f"{p_walls_r}",          C["wall_r_col"]),
        ("Weapon",         ["FISTS","KNIFE","PISTOL"][p_weapon], C["white"]),
        ("Armor",          ["NONE","CLOTH","LIGHT","HEAVY"][p_armor], C["white"]),
        ("Tank Cover",     "YES" if tank_covered else "NO", C["green"] if tank_covered else C["red"]),
        ("Day",            f"{day}/{launch_day}",    C["white"]),
        ("Difficulty",     difficulty,               C["purple"]),
    ]

    for i, (name, val, col) in enumerate(items):
        iy = py2 + 48 + i*23
        ns = F_SM.render(f"{name}:", True, C["grey"])
        vs = F_SM.render(str(val),   True, col)
        screen.blit(ns, (px2+20, iy))
        screen.blit(vs, (px2+pw-vs.get_width()-20, iy))

    hint = F_TINY.render("TAB or ESC = close", True, C["grey"])
    screen.blit(hint, (W//2-hint.get_width()//2, py2+ph-24))


def draw_pause():
    ov = pygame.Surface((W,H), pygame.SRCALPHA)
    ov.fill((0,0,0,150))
    screen.blit(ov,(0,0))
    s = F_BIG.render("PAUSED", True, C["white"])
    screen.blit(s, (W//2-s.get_width()//2, H//2-60))

    options = [
        "ESC = resume",
        "F5  = save game",
        "F   = toggle fullscreen",
        "Q   = quit to title",
    ]
    for i, opt in enumerate(options):
        os2 = F_SM.render(opt, True, C["grey"])
        screen.blit(os2, (W//2-os2.get_width()//2, H//2 + i*28))


def draw_gameover():
    screen.fill(C["dark"])
    s1 = F_BIG.render("MISSION FAILED", True, C["red"])
    screen.blit(s1, (W//2-s1.get_width()//2, int(H*0.28)))
    reason = "The sacred rock fell silent." if spring_damaged else \
             "Humanity's last defender has fallen."
    s2 = F_SM.render(reason, True, C["white"])
    screen.blit(s2, (W//2-s2.get_width()//2, int(H*0.42)))
    s3 = F_SM.render(f"Days: {day}  Water stored: {water_stored}  Trust: {int(p_trust)}", True, C["grey"])
    screen.blit(s3, (W//2-s3.get_width()//2, int(H*0.52)))
    s4 = F_SM.render("ENTER = play again   ESC = quit", True, C["grey"])
    screen.blit(s4, (W//2-s4.get_width()//2, int(H*0.68)))


def draw_win():
    screen.fill((5, 10, 30))
    s1 = F_BIG.render("LAUNCH DAY!", True, C["sacred"])
    screen.blit(s1, (W//2-s1.get_width()//2, int(H*0.20)))
    if p_trust >= 70:
        ending, ecol, etxt = "GOOD ENDING", C["green"], "High trust. The colony departs well prepared."
    elif p_trust >= 40:
        ending, ecol, etxt = "MEDIUM ENDING", C["yellow"], "Trust held. The colony struggles, but survives."
    else:
        ending, ecol, etxt = "BAD ENDING", C["red"], "Trust collapsed. The mission barely made it."
    s2 = F_MED.render(ending, True, ecol)
    screen.blit(s2, (W//2-s2.get_width()//2, int(H*0.36)))
    s3 = F_SM.render(etxt, True, C["white"])
    screen.blit(s3, (W//2-s3.get_width()//2, int(H*0.46)))
    stats = f"Days: {day}  Water: {water_stored}  Credits: {p_credits}  Trust: {int(p_trust)}"
    s4 = F_SM.render(stats, True, C["grey"])
    screen.blit(s4, (W//2-s4.get_width()//2, int(H*0.56)))
    s5 = F_SM.render("ENTER = play again   ESC = quit", True, C["grey"])
    screen.blit(s5, (W//2-s5.get_width()//2, int(H*0.72)))

# ─────────────────────────────────────────────────────────────────────────────
# RESET
# ─────────────────────────────────────────────────────────────────────────────

def reset_game():
    global px, py, p_health, p_hunger, p_energy, p_water, p_credits, p_trust
    global p_armor, p_weapon, p_storage, water_stored, p_ammo, p_walls, p_walls_r
    global spring_water, spring_damaged, spring_regen, tank_covered
    global npc_active, npc_timer, npc_arrive, npc_price_mult
    global aliens, alien_spawn_timer, alien_wave, humanified_allies
    global placed_walls, rats, rat_timer
    global game_time, day, night_alpha
    global mission_msg, mission_timer, particles, float_texts
    global shop_sel, cut_idx, cut_timer, cut_text_t

    px, py       = int(W*0.45), int(H*0.42)
    p_health     = 100.0
    p_hunger     = 100.0
    p_energy     = 100.0
    p_water      = 0
    p_credits    = 20
    p_trust      = 60
    p_armor      = 0
    p_weapon     = 0
    p_storage    = 10
    water_stored = 0
    p_ammo       = 0
    p_walls      = 0
    p_walls_r    = 0
    tank_covered = False
    spring_water  = 100
    spring_damaged= False
    spring_regen  = 0
    npc_active   = False
    npc_timer    = 0
    npc_arrive   = 600
    npc_price_mult = 1.0
    aliens.clear()
    humanified_allies.clear()
    placed_walls.clear()
    rats.clear()
    rat_timer    = 0
    alien_spawn_timer = 0
    alien_wave   = 1
    game_time    = 0
    day          = 1
    night_alpha  = 0
    mission_msg  = ""
    mission_timer= 0
    particles.clear()
    float_texts.clear()
    shop_sel     = 0
    cut_idx      = 0
    cut_timer    = 0
    cut_text_t   = 0
    randomize_shop_prices()

def toggle_fullscreen():
    global screen, W, H, FULLSCREEN
    FULLSCREEN = not FULLSCREEN
    if FULLSCREEN:
        screen = pygame.display.set_mode((0,0), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((1280,720))
    W, H = screen.get_size()

# ─────────────────────────────────────────────────────────────────────────────
# CUTSCENE AUDIO
# ─────────────────────────────────────────────────────────────────────────────

def start_cutscene_slide(idx):
    global cut_timer, cut_text_t
    cut_timer  = 0
    cut_text_t = 0
    pygame.mixer.music.stop()
    if idx < len(CUTSCENE_SLIDES):
        slide = CUTSCENE_SLIDES[idx]
        # Play sfx
        if slide.get("sfx"):
            try:
                sfx = pygame.mixer.Sound(slide["sfx"])
                sfx.set_volume(0.4)
                sfx.play()
            except: pass
        # Play voice
        if slide.get("voice"):
            try:
                pygame.mixer.music.load(slide["voice"])
                pygame.mixer.music.set_volume(0.8)
                pygame.mixer.music.play()
            except: pass

# ─────────────────────────────────────────────────────────────────────────────
# MAIN LOOP
# ─────────────────────────────────────────────────────────────────────────────

randomize_shop_prices()
running = True

while running:
    dt = clock.tick(60)
    mx, my = pygame.mouse.get_pos()

    # ── EVENTS ──────────────────────────────────────────────────────────────
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # ── TITLE ──
            if state == STATE_TITLE:
                if event.key == pygame.K_RETURN:
                    state = STATE_DIFF
                    play(SFX_SELECT)
                if event.key == pygame.K_l and os.path.exists(SAVE_PATH):
                    reset_game()
                    if load_game():
                        state = STATE_PLAY
                        set_msg("Game loaded!", 180)
                if event.key == pygame.K_ESCAPE:
                    running = False

            # ── DIFFICULTY ──
            elif state == STATE_DIFF:
                if event.key == pygame.K_UP:
                    diff_sel = (diff_sel - 1) % len(DIFFICULTIES)
                    play(SFX_SELECT)
                if event.key == pygame.K_DOWN:
                    diff_sel = (diff_sel + 1) % len(DIFFICULTIES)
                    play(SFX_SELECT)
                if event.key == pygame.K_RETURN:
                    difficulty = DIFFICULTIES[diff_sel]
                    reset_game()
                    state = STATE_CUTSCENE
                    start_cutscene_slide(0)
                if event.key == pygame.K_ESCAPE:
                    state = STATE_TITLE

            # ── CUTSCENE ──
            elif state == STATE_CUTSCENE:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    cut_idx += 1
                    if cut_idx >= len(CUTSCENE_SLIDES):
                        pygame.mixer.music.stop()
                        state = STATE_PLAY
                        set_msg("Protect the Sacred Rock. Survive.", 300)
                    else:
                        start_cutscene_slide(cut_idx)
                if event.key == pygame.K_ESCAPE:
                    pygame.mixer.music.stop()
                    cut_idx = len(CUTSCENE_SLIDES)
                    state = STATE_PLAY
                    set_msg("Protect the Sacred Rock. Survive.", 300)

            # ── PLAY ──
            elif state == STATE_PLAY:
                if event.key == pygame.K_ESCAPE:
                    state = STATE_PAUSE
                if event.key == pygame.K_F5:
                    save_game()
                if event.key == pygame.K_b:
                    state = STATE_BUILD
                    set_msg("Build mode — click to place walls", 120)
                if event.key == pygame.K_TAB:
                    state = STATE_INV

                if event.key == pygame.K_e:
                    # Context sensitive interact
                    if dist(px,py,ROCK_X,ROCK_Y) < COLLECT_RANGE:
                        if spring_water > 0 and p_water < 5:
                            spring_water -= 1
                            p_water += 1
                            add_particle(ROCK_X,ROCK_Y,C["spring"])
                            add_float(ROCK_X,ROCK_Y,"Water +1",C["spring"])
                            play(SFX_COIN)
                    elif dist(px,py,STORAGE_X,STORAGE_Y) < INTERACT_RANGE:
                        if p_water > 0 and water_stored < p_storage:
                            amt = min(p_water, p_storage - water_stored)
                            water_stored += amt
                            p_water -= amt
                            trust_change(1,"(stored)")
                            add_float(STORAGE_X,STORAGE_Y,f"+{amt} stored",C["water_c"])
                            play(SFX_COIN)
                    elif npc_active and dist(px,py,npc_x,npc_y) < INTERACT_RANGE:
                        state = STATE_SHOP
                        play(SFX_SELECT)
                    else:
                        # Melee attack nearest alien/rat
                        dmg = 1 + p_weapon if p_weapon < 2 else 1
                        hit = False
                        for a in aliens[:]:
                            if dist(px,py,a["x"],a["y"]) < 60:
                                if not a.get("invincible"):
                                    a["hp"] -= dmg
                                    add_float(int(a["x"]),int(a["y"]),f"-{dmg}",C["red"])
                                    add_particle(int(a["x"]),int(a["y"]),C["green"],4)
                                    play(SFX_HURT)
                                    hit = True
                                    if a["hp"] <= 0:
                                        # Chance to humanify
                                        if random.random() < 0.15 and p_weapon >= 1:
                                            humanified_allies.append({"x":a["x"],"y":a["y"]})
                                            add_float(int(a["x"]),int(a["y"]),"HUMANIFIED!",C["blue"])
                                        aliens.remove(a)
                                        p_credits += 3
                                        trust_change(2,"(defended)")
                                        play(SFX_EXPLODE)
                        for r in rats[:]:
                            if dist(px,py,r["x"],r["y"]) < 50:
                                rats.remove(r)
                                add_float(int(r["x"]),int(r["y"]),"RAT killed!",C["yellow"])
                                play(SFX_EXPLODE)
                                hit = True
                        if not hit:
                            play(SFX_ERROR)

                if event.key == pygame.K_SPACE:
                    # Medkit quick use if poisoned / low health
                    pass  # reserved

            # ── BUILD MODE ──
            elif state == STATE_BUILD:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_b:
                    state = STATE_PLAY
                if event.key == pygame.K_1:
                    build_sel = 0
                if event.key == pygame.K_2:
                    build_sel = 1
                if event.key == pygame.K_TAB:
                    state = STATE_INV

            # ── SHOP ──
            elif state == STATE_SHOP:
                if event.key in (pygame.K_ESCAPE, pygame.K_e):
                    state = STATE_PLAY
                if event.key == pygame.K_UP:
                    shop_sel = (shop_sel - 1) % len(SHOP)
                    play(SFX_SELECT)
                if event.key == pygame.K_DOWN:
                    shop_sel = (shop_sel + 1) % len(SHOP)
                    play(SFX_SELECT)
                if event.key == pygame.K_RETURN:
                    item = SHOP[shop_sel]
                    if p_credits >= item["cost"]:
                        p_credits -= item["cost"]
                        apply_item(item["tag"])
                        play(SFX_COIN)
                        npc_timer = max(npc_timer, 300)  # trader stays after purchase
                        trust_change(1,"(traded)")
                    else:
                        set_msg("Not enough credits!", 120)
                        play(SFX_ERROR)
                if event.key == pygame.K_s:
                    if water_stored > 0:
                        water_stored -= 1
                        p_credits    += 5
                        trust_change(1,"(sold)")
                        add_float(W//2,H//2,"Sold water! CR +5",C["credits"])
                        play(SFX_COIN)
                    else:
                        set_msg("No stored water to sell!", 120)
                        play(SFX_ERROR)

            # ── INVENTORY ──
            elif state == STATE_INV:
                if event.key in (pygame.K_TAB, pygame.K_ESCAPE):
                    state = STATE_PLAY if state != STATE_BUILD else STATE_BUILD

            # ── PAUSE ──
            elif state == STATE_PAUSE:
                if event.key == pygame.K_ESCAPE:
                    state = STATE_PLAY
                if event.key == pygame.K_F5:
                    save_game()
                if event.key == pygame.K_f:
                    toggle_fullscreen()
                if event.key == pygame.K_q:
                    state = STATE_TITLE

            # ── GAME OVER / WIN ──
            elif state in (STATE_GAMEOVER, STATE_WIN):
                if event.key == pygame.K_RETURN:
                    state = STATE_DIFF
                if event.key == pygame.K_ESCAPE:
                    running = False

        # ── MOUSE CLICK ──
        if event.type == pygame.MOUSEBUTTONDOWN:
            if state == STATE_BUILD and event.button == 1:
                try_place_wall(mx, my)
            if state == STATE_PLAY and event.button == 1:
                if p_weapon == 2:
                    try_fire_gun(mx, my)

    # ── UPDATE ──────────────────────────────────────────────────────────────

    if state == STATE_CUTSCENE:
        cut_timer  += dt
        cut_text_t += 1
        if cut_timer >= CUTSCENE_SLIDES[cut_idx]["duration"]:
            cut_idx += 1
            if cut_idx >= len(CUTSCENE_SLIDES):
                pygame.mixer.music.stop()
                state = STATE_PLAY
                set_msg("Protect the Sacred Rock. Survive.", 300)
            else:
                start_cutscene_slide(cut_idx)

    if state in (STATE_PLAY, STATE_BUILD, STATE_SHOP, STATE_INV):
        game_time += 1

        # Movement (only in PLAY/BUILD)
        if state in (STATE_PLAY, STATE_BUILD) and p_health > 0:
            keys = pygame.key.get_pressed()
            moved = False
            if keys[pygame.K_w]: py -= PSPEED; moved = True
            if keys[pygame.K_s]: py += PSPEED; moved = True
            if keys[pygame.K_a]: px -= PSPEED; moved = True
            if keys[pygame.K_d]: px += PSPEED; moved = True
            px = max(PSIZE, min(W-PSIZE, px))
            py = max(BEACH_TOP, min(H-PSIZE, py))
            if moved and p_energy > 0:
                p_energy = max(0, p_energy - 0.03)

        # Hunger / energy
        hunger_tick += 1
        if hunger_tick >= HUNGER_RATE:
            hunger_tick = 0
            p_hunger = max(0, p_hunger - 1)
        if p_hunger == 0:
            p_health = max(0, p_health - 0.05)
        energy_tick += 1
        if energy_tick >= ENERGY_RATE:
            energy_tick = 0
            p_energy = min(100, p_energy + 2)

        # Day/night
        phase = (game_time % day_length) / day_length
        night_alpha = int(160 * abs(math.sin(phase * math.pi)))
        if game_time % day_length == 0 and game_time > 0:
            day += 1
            alien_wave = min(alien_wave + 1, 5)
            trust_change(-1,"(new day)")
            set_msg(f"Day {day} — Alien threat increasing!", 240)
            if day > launch_day:
                state = STATE_WIN

        # Spring regen
        spring_regen += 1
        if spring_regen >= SPRING_REGEN:
            spring_regen = 0
            spring_water = min(100, spring_water + 1)

        # NPC arrivals
        if not npc_active:
            npc_arrive -= 1
            if npc_arrive <= 0:
                npc_active = True
                npc_timer  = NPC_STAY
                npc_arrive = random.randint(600, 1200)
                npc_price_mult = random.uniform(0.6, 1.5)
                randomize_shop_prices()
                set_msg("A trader has arrived!", 180)
        else:
            npc_timer -= 1
            if npc_timer <= 0:
                npc_active = False
                trust_change(-2,"(trader left)")

        # Alien spawning
        alien_spawn_timer += 1
        spawn_rate = max(120, 500 - day*40)
        if alien_spawn_timer >= spawn_rate:
            alien_spawn_timer = 0
            spawn_alien()

        # Alien AI
        for a in aliens[:]:
            if a["stunned"] > 0:
                a["stunned"] -= 1
                continue

            # On impossible — target player directly
            if difficulty == "Impossible":
                target_x, target_y = px, py
            else:
                target_x = ROCK_X if random.random() < 0.5 else px
                target_y = ROCK_Y if random.random() < 0.5 else py

            # Check if wall is in path — attack it
            wall_hit = None
            for w in placed_walls:
                wx, wy = w["x"] + WALL_SIZE//2, w["y"] + WALL_SIZE//2
                if dist(a["x"],a["y"],wx,wy) < WALL_SIZE:
                    wall_hit = w
                    break
            if wall_hit:
                a["atk_timer"] += 1
                if a["atk_timer"] >= 30:
                    a["atk_timer"] = 0
                    wall_dmg = 5 if not difficulty == "Impossible" else 999
                    if difficulty == "Hard": wall_dmg = 10
                    wall_hit["hp"] -= wall_dmg
                    add_particle(wall_hit["x"]+WALL_SIZE//2, wall_hit["y"]+WALL_SIZE//2, C["red"], 3)
                    if wall_hit["hp"] <= 0:
                        placed_walls.remove(wall_hit)
                        set_msg("Wall destroyed!", 120)
                continue

            dx = target_x - a["x"]
            dy = target_y - a["y"]
            length = math.hypot(dx,dy) or 1
            a["x"] += (dx/length) * a["speed"]
            a["y"] += (dy/length) * a["speed"]

            # Attack sacred rock
            if dist(a["x"],a["y"],ROCK_X,ROCK_Y) < 30:
                a["atk_timer"] += 1
                if a["atk_timer"] >= 60:
                    a["atk_timer"] = 0
                    spring_water = max(0, spring_water - 3)
                    trust_change(-3,"(spring attacked!)")
                    add_particle(ROCK_X,ROCK_Y,C["red"],8)
                    if spring_water == 0: spring_damaged = True
                    if a in aliens: aliens.remove(a)
                    continue

            # Attack player
            if dist(a["x"],a["y"],px,py) < 22:
                a["atk_timer"] += 1
                atk_rate = 30 if difficulty == "Impossible" else 90
                if a["atk_timer"] >= atk_rate:
                    a["atk_timer"] = 0
                    if difficulty == "Impossible":
                        p_health = 0  # one touch = death
                    else:
                        dmg = max(1, 5 - p_armor*2)
                        p_health = max(0, p_health - dmg)
                        add_float(int(px),int(py),f"HP -{dmg}",C["red"])
                        play(SFX_HURT)

        # Humanified allies attack aliens
        for ally in humanified_allies:
            for a in aliens[:]:
                if dist(ally["x"],ally["y"],a["x"],a["y"]) < 80:
                    if not a.get("invincible"):
                        a["hp"] -= 0.5
                        if a["hp"] <= 0:
                            aliens.remove(a)
                            add_float(int(a["x"]),int(a["y"]),"ALLY KILL",C["blue"])

        # Rats
        rat_tick = get_diff()["rat_rate"]
        rat_timer += 1
        if rat_timer >= rat_tick:
            rat_timer = 0
            spawn_rat()
            set_msg("RATS spotted heading for the tank!", 200)

        for r in rats[:]:
            r["x"] += r["vx"]
            r["y"] += r["vy"]
            r["timer"] += 1
            # Reached storage?
            if dist(r["x"],r["y"],STORAGE_X,STORAGE_Y) < 30:
                rats.remove(r)
                if not tank_covered and water_stored > 0:
                    contaminated = random.randint(1,3)
                    water_stored = max(0, water_stored - contaminated)
                    trust_change(-2,"(rats!)")
                    set_msg(f"Rats contaminated {contaminated} water units!", 240)
                    add_particle(STORAGE_X, STORAGE_Y, C["rat"], 10)
                else:
                    set_msg("Rats repelled by tank cover!", 180)
                continue
            # Timeout
            if r["timer"] > 600:
                if r in rats: rats.remove(r)

        # Death check
        if p_health <= 0 or p_trust <= 0:
            state = STATE_GAMEOVER

        # Animations
        wave_time   += 0.04
        flow_offset  = (flow_offset + 1.2) % 20
        title_pulse += 1

        for p2 in particles[:]:
            p2["x"] += p2["vx"]; p2["y"] += p2["vy"]; p2["life"] -= 1
            if p2["life"] <= 0: particles.remove(p2)

        for ft in float_texts[:]:
            ft["y"] += ft["vy"]; ft["life"] -= 1
            if ft["life"] <= 0: float_texts.remove(ft)

        if mission_timer > 0: mission_timer -= 1

    else:
        wave_time  += 0.03
        title_pulse+= 1

    # ── DRAW ────────────────────────────────────────────────────────────────
    if state == STATE_TITLE:
        draw_title()
    elif state == STATE_DIFF:
        draw_difficulty()
    elif state == STATE_CUTSCENE:
        draw_cutscene()
    elif state in (STATE_PLAY, STATE_BUILD, STATE_SHOP, STATE_INV, STATE_PAUSE):
        draw_background()
        draw_trees()
        draw_walls()
        draw_sacred_rock()
        draw_storage()
        draw_shelter()
        draw_npc()
        draw_rats()
        draw_humanified()
        draw_aliens()
        draw_player()
        draw_particles()
        draw_float_texts()
        draw_night_overlay()
        draw_ui()
        if state == STATE_BUILD:
            draw_build_overlay(mx, my)
            draw_crosshair(mx, my)
        if state == STATE_PLAY and p_weapon == 2:
            draw_crosshair(mx, my)
        if state == STATE_SHOP:  draw_shop()
        if state == STATE_INV:   draw_inventory()
        if state == STATE_PAUSE: draw_pause()
    elif state == STATE_GAMEOVER:
        draw_gameover()
    elif state == STATE_WIN:
        draw_win()

    pygame.display.flip()

pygame.quit()
sys.exit()
