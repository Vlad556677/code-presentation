
import pygame 
import random
import math

pygame.init()

# Настройки графики
RESOLUTIONS = [(800, 600), (1024, 768), (1280, 720), (1920, 1080)]
res_index = 0
WIDTH, HEIGHT = RESOLUTIONS[res_index]
FULLSCREEN = False
PARTICLES_ON = True

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("КИБЕР-ШУТЕР: ЭВОЛЮЦИЯ БОССОВ")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Impact", 22)
font_large = pygame.font.SysFont("Impact", 55)

game_state = "MENU"
score = 0
combo = 0
combo_timer = 0
game_difficulty = 1.0
current_level = 1

def update_screen_settings():
    global screen, WIDTH, HEIGHT
    WIDTH, HEIGHT = RESOLUTIONS[res_index]
    f = pygame.FULLSCREEN if FULLSCREEN else 0
    screen = pygame.display.set_mode((WIDTH, HEIGHT), f)

class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 100
        self.speed = 7
        self.cooldown = 0
        self.max_hp = 5
        self.hp = self.max_hp
        self.weapon_level = 1  
        self.shield_active = False
        self.shield_timer = 0
        
    def draw(self):
        pts = [(self.x, self.y - 22), (self.x - 25, self.y + 20), (self.x, self.y + 10), (self.x + 25, self.y + 20)]
        pygame.draw.polygon(screen, (0, 255, 255), pts)
        pygame.draw.polygon(screen, (0, 120, 255), pts, 2)
        
        if self.shield_active:
            pygame.draw.circle(screen, (0, 255, 150), (int(self.x), int(self.y)), 35, 2)
            
        if random.random() > 0.2:
            pygame.draw.circle(screen, (255, 120, 0), (int(self.x), int(self.y + 20)), random.randint(6, 12))

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]: self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: self.y += self.speed
        self.x = max(30, min(WIDTH - 30, self.x))
        self.y = max(30, min(HEIGHT - 30, self.y))
        
        if self.cooldown > 0: self.cooldown -= 1
        if self.shield_active:
            self.shield_timer -= 1
            if self.shield_timer <= 0: self.shield_active = False

    def shoot(self):
        if self.cooldown == 0:
            # Оружие 1 уровня
            if self.weapon_level == 1:
                self.cooldown = 12
                lasers.append(Laser(self.x, self.y - 20))
            # Оружие 2 уровня (Сдвоенный лазер)
            elif self.weapon_level == 2:
                self.cooldown = 10
                lasers.append(Laser(self.x - 12, self.y - 20))
                lasers.append(Laser(self.x + 12, self.y - 20))
            # Оружие 3 уровня (Тройной веер)
            elif self.weapon_level == 3:
                self.cooldown = 12
                lasers.append(Laser(self.x, self.y - 20))
                lasers.append(Laser(self.x - 15, self.y - 15, dx=-3))
                lasers.append(Laser(self.x + 15, self.y - 15, dx=3))
            # Оружие 4 уровня (Дробовик / Шотган)
            elif self.weapon_level == 4:
                self.cooldown = 18
                for dx in [-5, -2, 0, 2, 5]:
                    lasers.append(Laser(self.x, self.y - 20, dx=dx))
            # Оружие 5 уровня (Аннигилятор)
            elif self.weapon_level >= 5:
                self.cooldown = 7
                lasers.append(Laser(self.x - 20, self.y - 10, dx=-2))
                lasers.append(Laser(self.x - 5, self.y - 25, dx=0))
                lasers.append(Laser(self.x + 5, self.y - 25, dx=0))
                lasers.append(Laser(self.x + 20, self.y - 10, dx=2))

class Laser:
    def __init__(self, x, y, dx=0):
        self.x = x
        self.y = y
        self.dx = dx
        self.speed = 14
    def move(self):
        self.x += self.dx
        self.y -= self.speed
    def draw(self):
        pygame.draw.line(screen, (0, 255, 100), (int(self.x), int(self.y)), (int(self.x + self.dx), int(self.y - 15)), 4)

class EnemyLaser:
    def __init__(self, x, y, dx=0, dy=6):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
    def move(self):
        self.x += self.dx
        self.y += self.dy
    def draw(self):
        pygame.draw.circle(screen, (255, 50, 50), (int(self.x), int(self.y)), 5)

class Enemy:
    def __init__(self):
        self.x = random.randint(40, WIDTH - 40)
        self.y = -40
        self.speed = random.uniform(2, 4) * (1.0 + (game_difficulty * 0.1))
        self.hp = random.randint(1, int(3 + game_difficulty))
        self.size = min(60, self.hp * 14)
        self.shoot_delay = random.randint(40, 150)
    def move(self): 
        self.y += self.speed
        if self.shoot_delay > 0:
            self.shoot_delay -= 1
        else:
            enemy_lasers.append(EnemyLaser(self.x, self.y + self.size // 2, dy=int(5 + game_difficulty)))
            self.shoot_delay = random.randint(50, 160)
    def draw(self):
        pygame.draw.rect(screen, (255, 60, 60), (self.x - self.size//2, self.y - self.size//2, self.size, self.size))
        pygame.draw.rect(screen, (255, 255, 255), (self.x - self.size//2, self.y - self.size//2, self.size, self.size), 1)

class Boss:
    def __init__(self, level):
        self.x = WIDTH // 2
        self.y = -100
        self.target_y = HEIGHT // 5
        self.max_hp = 70 + (level * 40) # HP босса растет с каждым уровнем!
        self.hp = self.max_hp
        self.speed = 2
        self.shoot_timer = 0
        self.state = "INTRO" 
        self.angle = 0
        self.level = level
        
    def move(self):
        if self.state == "INTRO":
            if self.y < self.target_y: self.y += 2
            else: self.state = "BATTLE"
        elif self.state == "BATTLE":
            self.x += math.sin(self.angle) * (3 + self.level * 0.5)
            self.angle += 0.04
            self.shoot_timer += 1
            
            # Атака 1: Веерная (Базовая)
            if self.shoot_timer % max(15, 35 - self.level * 3) == 0:
                for i in range(-2, 3):
                    enemy_lasers.append(EnemyLaser(self.x, self.y + 40, dx=i*(1.5 + self.level*0.3), dy=5))
            
            # Атака 2: Круговая ульта (открывается со 2 уровня босса)
            if self.level >= 2 and self.shoot_timer % 120 == 0:
                for a in range(0, 360, 45):
                    rad = math.radians(a)
                    enemy_lasers.append(EnemyLaser(self.x, self.y + 10, dx=math.cos(rad)*4, dy=math.sin(rad)*4))

    def draw(self):
        # Внешний вид босса становится агрессивнее (краснее) на высоких уровнях
        color_shift = min(150, self.level * 30)
        pygame.draw.polygon(screen, (150 - color_shift, 0, 255), [(self.x, self.y + 60), (self.x - 90, self.y - 40), (self.x + 90, self.y - 40)])
        pygame.draw.circle(screen, (255, color_shift, 100), (int(self.x), int(self.y + 10)), 30)
        pygame.draw.circle(screen, (255, 255, 0), (int(self.x - 30), int(self.y - 10)), 8)
        pygame.draw.circle(screen, (255, 255, 0), (int(self.x + 30), int(self.y - 10)), 8)
        
        # Полоска здоровья босса
        pygame.draw.rect(screen, (100, 0, 0), (WIDTH // 2 - 200, 20, 400, 15))
        pygame.draw.rect(screen, (255, 0, 100), (WIDTH // 2 - 200, 20, int(400 * (self.hp / self.max_hp)), 15))

class Upgrade:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.type = random.choice(["WEAPON", "SHIELD", "HEAL"])
        self.color = (255, 255, 0) if self.type == "WEAPON" else (0, 255, 150) if self.type == "SHIELD" else (255, 50, 50)
    def move(self): self.y += 2
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 10)
        pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), 10, 1)

class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        self.color = color
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-5, 5)
        self.alpha = 255
    def move(self):
        self.x += self.vx; self.y += self.vy; self.alpha -= 8
    def draw(self):
        if self.alpha > 0:
            s = pygame.Surface((6, 6))
            s.set_alpha(self.alpha); s.fill(self.color)
            screen.blit(s, (self.x, self.y))

player = Player()
lasers, enemy_lasers, enemies, upgrades, particles, meteors = [], [], [], [], [], []

boss = None
stars = [{"x": random.randint(0, 1920), "y": random.randint(0, 1080), "s": random.uniform(1, 3)} for _ in range(70)]

def spawn_explosion(x, y, color=(255, 120, 0)):
    if PARTICLES_ON:
        for _ in range(12): particles.append(Particle(x, y, color))

def draw_text(text, font, color, x, y, center=False):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(x, y) if center else (x, y))
    screen.blit(surf, rect)

# Главный цикл
running = True
level_transition_timer = 0

while running:
    clock.tick(60)
    keys = pygame.key.get_pressed()
    
    # ФОН — Звездная бездна
    screen.fill((10, 8, 18))
    for star in stars:
        star["y"] += star["s"]
        if star["y"] > HEIGHT: star["y"] = 0; star["x"] = random.randint(0, WIDTH)
        pygame.draw.circle(screen, (220, 220, 255), (int(star["x"] % WIDTH), int(star["y"] % HEIGHT)), int(star["s"]))

    # ОБРАБОТКА ИВЕНТОВ
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT: running = False
        
        if game_state == "MENU" and ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_1: res_index = (res_index + 1) % len(RESOLUTIONS); update_screen_settings()
            if ev.key == pygame.K_2: FULLSCREEN = not FULLSCREEN; update_screen_settings()
            if ev.key == pygame.K_3: PARTICLES_ON = not PARTICLES_ON
            if ev.key == pygame.K_RETURN:
                game_state = "PLAYING"
                score, combo, game_difficulty, boss, current_level = 0, 0, 1.0, None, 1
                player.__init__()
                # Продолжение обработки ивентов (внутри цикла по pygame.event.get())
                enemies.clear(); lasers.clear(); enemy_lasers.clear(); upgrades.clear(); particles.clear()
        elif game_state == "GAME_OVER" and ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_SPACE: 
                game_state = "MENU"

    # ==========================================
    # ОПРЕДЕЛЕНИЕ ТЕМАТИЧЕСКИХ ЛОКАЦИЙ И БИОМОВ
    # ==========================================
    BIOMES = {
        1: {"name": "НЕОНОВАЯ ИНВЕКТИВА", "star_color": (0, 255, 255), "bg_tint": (5, 5, 15)},
        2: {"name": "РАДИАЦИОННЫЕ ПОЛЯ", "star_color": (0, 255, 100), "bg_tint": (5, 15, 5)},
        3: {"name": "КРОВАВАЯ ТУМАННОСТЬ", "star_color": (255, 50, 50), "bg_tint": (15, 5, 5)},
        4: {"name": "ПОРТ СМЕРТИ: ВЕРИТИ", "star_color": (255, 215, 0), "bg_tint": (15, 15, 15)}
    }
    current_biome = BIOMES.get(current_level, BIOMES[1])

    # Динамическая подкраска фона под текущую локацию
    screen.fill(current_biome["bg_tint"])
    for star in stars:
        star["y"] += star["s"]
        if star["y"] > HEIGHT: star["y"] = 0; star["x"] = random.randint(0, WIDTH)
        pygame.draw.circle(screen, current_biome["star_color"], (int(star["x"] % WIDTH), int(star["y"] % HEIGHT)), int(star["s"]))

    # ==========================================
    # ИГРОВОЙ ПРОЦЕСС (Отрисовка и логика кадров)
    # ==========================================
    if game_state == "MENU":
        draw_text("К И Б Е Р - Ш У Т Е Р: РЕВОЛЮЦИЯ", font_large, (0, 255, 255), WIDTH//2, HEIGHT//4, center=True)
        box_y = HEIGHT // 2 - 20
        pygame.draw.rect(screen, (25, 30, 50), (WIDTH//2 - 220, box_y - 20, 440, 240), border_radius=12)
        pygame.draw.rect(screen, (0, 255, 150), (WIDTH//2 - 220, box_y - 20, 440, 240), 2, border_radius=12)
        
        draw_text(f" Разрешение: {WIDTH}x{HEIGHT}", font, (255, 255, 255), WIDTH//2, box_y, center=True)
        draw_text(f" Экран: {'ПОЛНЫЙ' if FULLSCREEN else 'ОКОННЫЙ'}", font, (255, 255, 255), WIDTH//2, box_y + 40, center=True)
        draw_text(f" Эффекты частиц: {'ВКЛ' if PARTICLES_ON else 'ВЫКЛ'}", font, (255, 255, 255), WIDTH//2, box_y + 80, center=True)
        draw_text("Нажмите ENTER для старта!", font, (0, 255, 150), WIDTH//2, box_y + 140, center=True)

    elif game_state == "PLAYING":
        player.move(keys)
        if keys[pygame.K_SPACE]:
            player.shoot()

        # Механика таймера Комбо
        if combo_timer > 0:
            combo_timer -= 1
            if combo_timer == 0: 
                combo = 0

        # Спавн хардкорных тематических врагов до босса (лимит убийств: 30)
        score_needed_for_boss = current_level * 30
        if boss is None and random.random() < (0.025 * game_difficulty) and score < score_needed_for_boss and level_transition_timer == 0:
            # Генерация усложненных типов противников в зависимости от уровня
            enemy_type = random.choice(["SCOUT", "SUICIDE", "HEAVY", "SHIELD"])
            new_enemy = Enemy()
            new_enemy.hp = random.randint(2, 4) * current_level
            if enemy_type == "SUICIDE":
                new_enemy.speed = random.uniform(5, 7) * game_difficulty
                new_enemy.size = 20
            elif enemy_type == "HEAVY":
                new_enemy.hp *= 2
                new_enemy.size = 55
            enemies.append(new_enemy)

        # Спавн усложненного БОССА (С шансом 10% спавнится секретная Верити)
        if score >= score_needed_for_boss and boss is None and level_transition_timer == 0:
            if random.random() < 0.10:
                boss = Boss(current_level)
                boss.max_hp = 350 + (current_level * 150)
                boss.hp = boss.max_hp
                boss.state = "VERITY" # Особое состояние для секретного босса
            else:
                boss = Boss(current_level)
                boss.max_hp = 150 + (current_level * 80)
                boss.hp = boss.max_hp
            enemies.clear()

        # Постоянный спавн приспешников босса (Минёны), если идет битва
        if boss and random.random() < 0.04:
            minion = Enemy()
            minion.x = boss.x + random.randint(-60, 60)
            minion.y = boss.y + 40
            minion.speed = random.uniform(3, 5)
            minion.hp = 1 + current_level
            minion.size = 18
            enemies.append(minion)

        player.draw()

        # Лазеры игрока (7 уровней модернизации оружия)
        for l in lasers[:]:
            l.move()
            l.draw()
            if l.y < 0 or l.x < 0 or l.x > WIDTH:
                if l in lasers: 
                    lasers.remove(l)

        # Лазеры врагов и боссов (Критический урон)
        for el in enemy_lasers[:]:
            el.move()
            el.draw()
            if math.hypot(el.x - player.x, el.y - player.y) < 25:
                if not player.shield_active:
                    player.hp -= 1
                    spawn_explosion(player.x, player.y, (255, 0, 0))
                    if player.hp <= 0: 
                        game_state = "GAME_OVER"
                if el in enemy_lasers: 
                    enemy_lasers.remove(el)
            elif el.y > HEIGHT or el.y < -50 or el.x < -50 or el.x > WIDTH + 50:
                if el in enemy_lasers: 
                    enemy_lasers.remove(el)

        # Логика и коллизии врагов / приспешников
        for e in enemies[:]:
            e.move()
            e.draw()
            for l in lasers[:]:
                if (e.x - e.size//2 < l.x < e.x + e.size//2) and (e.y - e.size//2 < l.y < e.y + e.size//2):
                    e.hp -= 1
                    if l in lasers: 
                        lasers.remove(l)
                    if e.hp <= 0:
                        spawn_explosion(e.x, e.y, (0, 255, 255) if boss else (255, 100, 0))
                        combo += 1
                        combo_timer = 120
                        score += 1 * (2 if combo > 5 else 1)
                        if random.random() < 0.25:
                            upgrades.append(Upgrade(e.x, e.y))
                        if e in enemies: 
                            enemies.remove(e)
                        break
            
            if e in enemies and math.hypot(e.x - player.x, e.y - player.y) < (e.size//2 + 20):
                if not player.shield_active:
                    player.hp -= 2
                    if player.hp <= 0: 
                        game_state = "GAME_OVER"
                spawn_explosion(e.x, e.y, (255, 0, 0))
                if e in enemies:
                    enemies.remove(e)
            elif e.y > HEIGHT + 40:
                if e in enemies: 
                    enemies.remove(e)

        # Логика и Дизайн БОССОВ (У каждого своя уникальная моделька)
        if boss:
            boss.move()
            
            # РЕНДЕРИНГ КАСТОМНЫХ МОДЕЛЕК БОССОВ
            if getattr(boss, "state", "") == "VERITY":
                # Секретный босс ВЕРИТИ: Сложная бело-золотая фрактальная звезда
                pygame.draw.polygon(screen, (255, 215, 0), [(boss.x, boss.y - 60), (boss.x - 50, boss.y + 30), (boss.x + 50, boss.y + 30)])
                pygame.draw.polygon(screen, (255, 255, 255), [(boss.x, boss.y + 60), (boss.x - 50, boss.y - 30), (boss.x + 50, boss.y - 30)])
                pygame.draw.circle(screen, (200, 160, 0), (int(boss.x), int(boss.y)), 25, 4)
                # Адские ультимативные атаки Верити
                if pygame.time.get_ticks() % 20 == 0:
                    for a in range(0, 360, 30):
                        rad = math.radians(a + (pygame.time.get_ticks() // 10))
                        enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=math.cos(rad)*6, dy=math.sin(rad)*6))
            else:
                # Стандартные тематические боссы по уровням
                if current_level == 1: # Cyber Core
                    pygame.draw.polygon(screen, (150, 0, 255), [(boss.x, boss.y + 60), (boss.x - 90, boss.y - 40), (boss.x + 90, boss.y - 40)])
                elif current_level == 2: # Neon Kraken
                    pygame.draw.rect(screen, (0, 255, 100), (boss.x - 70, boss.y - 50, 140, 100), border_radius=20)
                    pygame.draw.line(screen, (0, 200, 80), (boss.x - 50, boss.y), (boss.x - 90, boss.y + 60), 5)
                    pygame.draw.line(screen, (0, 200, 80), (boss.x + 50, boss.y), (boss.x + 90, boss.y + 60), 5)
                else: # Doomsday Star
                    for i in range(5):
                        angle = i * (2 * math.pi / 5)
                        pts = [(boss.x + math.cos(angle)*80, boss.y + math.sin(angle)*80), (boss.x, boss.y)]
                        pygame.draw.polygon(screen, (255, 50, 50), pts, 4)
                pygame.draw.circle(screen, (255, 255, 255), (int(boss.x), int(boss.y)), 15)

            # Проверка попаданий по боссу
            for l in lasers[:]:
                if (boss.x - 85 < l.x < boss.x + 85) and (boss.y - 60 < l.y < boss.y + 65):
                    boss.hp -= 1
                    if l in lasers: 
                        lasers.remove(l)
                    spawn_explosion(l.x, l.y, (255, 215, 0) if getattr(boss, "state", "") == "VERITY" else (255, 255, 0))
                    
                    if boss.hp <= 0:
                        spawn_explosion(boss.x, boss.y, (255, 255, 255) if getattr(boss, "state", "") == "VERITY" else (255, 0, 255))
                        boss = None
                        level_transition_timer = 180 
                        break

        # Логика перехода на следующий уровень
        if level_transition_timer > 0:
            level_transition_timer -= 1
            lbl = "СЕКРЕТНЫЙ ЭТАП ПРЕОДОЛЕН!" if boss and getattr(boss, "state", "") == "VERITY" else f"ЛОКАЦИЯ {current_level} ОЧИЩЕНА!"
            draw_text(lbl, font_large, (0, 255, 150), WIDTH//2, HEIGHT//2, center=True)
                     # Окончание логики перехода на следующий уровень
            if level_transition_timer == 0:
                current_level += 1
                game_difficulty += 0.95  # С каждым уровнем мобы значительно сложнее, и их больше
                enemy_lasers.clear()
                lasers.clear()

        # ==========================================
        # МЕТЕОРИТЫ (Разрушаемые препятствия)
        # ==========================================
        if random.random() < 0.03:
            if 'meteors' not in globals(): 
                meteors = []
            meteors.append({
                "x": random.randint(0, WIDTH), 
                "y": -30, 
                "hp": random.randint(3, 7), 
                "size": random.randint(25, 50), 
                "speed": random.uniform(1.5, 4)
            })

        for m in meteors[:]:
            m["y"] += m["speed"]
            # Отрисовка метеорита (коричневый круг)
            pygame.draw.circle(screen, (110, 70, 45), (int(m["x"]), int(m["y"])), m["size"])
            pygame.draw.circle(screen, (70, 40, 20), (int(m["x"]), int(m["y"])), m["size"], 2)
            
            # Проверка попадания лазеров игрока в метеорит
            for l in lasers[:]:
                if math.hypot(l.x - m["x"], l.y - m["y"]) < m["size"]:
                    damage = 2 if getattr(player, "damage_boost_active", False) else 1
                    m["hp"] -= damage
                    if l in lasers: 
                        lasers.remove(l)
                    if m["hp"] <= 0:
                        spawn_explosion(m["x"], m["y"], (130, 80, 50))
                        score += 2
                        if m in meteors: 
                            meteors.remove(m)
                        break
            if m["y"] > HEIGHT + 50:
                if m in meteors: 
                    meteors.remove(m)

        # ==========================================
        # ЛОГИКА АПГРЕЙДОВ ПУШЕК, ЩИТОВ И ДВОЙНОГО УРОНА
        # ==========================================
        if getattr(player, "damage_boost_timer", 0) > 0:
            player.damage_boost_timer -= 1
            player.damage_boost_active = True
            if player.damage_boost_timer == 0: 
                player.damage_boost_active = False
        else:
            player.damage_boost_active = False

        for u in upgrades[:]:
            u.move()
            u.draw()
            if math.hypot(u.x - player.x, u.y - player.y) < 25:
                if u.type == "WEAPON":
                    player.weapon_level = min(17, player.weapon_level + 1)  # До 17 уровней оружия!
                elif u.type == "SHIELD":
                    player.shield_active, player.shield_timer = True, 600  # Щит на 10 секунд (600 кадров)
                elif u.type == "HEAL":
                    player.hp = min(player.max_hp, player.hp + 1)
                elif u.type == "DOUBLE_DAMAGE":
                    player.damage_boost_timer = 900  # Двойной урон на 15 секунд (900 кадров)
                upgrades.remove(u)
            elif u.y > HEIGHT:
                upgrades.remove(u)

        # Кастомный спавн баффа двойного урона в процессе игры
        if random.random() < 0.002:
            double_dmg_up = Upgrade(random.randint(50, WIDTH-50), -20)
            double_dmg_up.type = "DOUBLE_DAMAGE"
            double_dmg_up.color = (255, 69, 0)  # Ярко-оранжевый цвет
            upgrades.append(double_dmg_up)

        # Частицы эффектов
        for p in particles[:]:
            p.move()
            p.draw()
            if p.alpha <= 0:
                particles.remove(p)

        # ==========================================
        # HUD ИНТЕРФЕЙС И 17 ВИДОВ ОРУЖИЯ
        # ==========================================
        draw_text(f"SCORE: {score}", font, (0, 255, 255), 20, 20)
        draw_text(f"HP: {player.hp}/{player.max_hp}", font, (255, 50, 50), 20, 50)
        
        wpn_names = [
            "Single Laser", "Twin Laser", "Tri-Spread", "Plasma Shotgun", "ANNIHILATOR", 
            "Beam Launcher", "RAGNAROK SINGULARITY", "Vortex Flak", "Chrono Burst", "Pulse Wave",
            "Gravity Overload", "Neutron Star", "Hyperion Lance", "Omega Railgun", "Void Cascade",
            "Plasma Saw Launcher", "DOOMSDAY ARMAGEIDDON"
        ]
        wpn_idx = min(16, player.weapon_level - 1)
        
        wpn_color = (255, 69, 0) if player.damage_boost_active else (255, 255, 0)
        wpn_text = f"WEAPON: Lvl {player.weapon_level} ({wpn_names[wpn_idx]})"
        if player.damage_boost_active: 
            wpn_text += " [x2 DAMAGE!]"
        
        draw_text(wpn_text, font, wpn_color, 20, 80)
        draw_text(f"BIOME: {current_biome['name']}", font, (180, 100, 255), WIDTH - 260, 20)
        
        if combo > 1:
            draw_text(f"COMBO x{combo}!", font, (255, 150, 0), WIDTH - 140, 50)

        # ==========================================
        # ИНДИВИДУАЛЬНЫЕ ФАЗЫ И АТАКИ БОССОВ (50% / 10%)
        # ==========================================
        if boss:
            hp_pct = boss.hp / boss.max_hp
            
            # РЕНДЕРИНГ И АТАКИ КАСТОМНЫХ МОДЕЛЕК БОССОВ
            if getattr(boss, "state", "") == "VERITY":
                # СЕКРЕТНЫЙ БОСС ВЕРИТИ: ЖЕЛТЫЙ СМАЙЛИК СМЕРТИ :)
                pygame.draw.circle(screen, (255, 220, 0), (int(boss.x), int(boss.y)), 50)
                pygame.draw.circle(screen, (0, 0, 0), (int(boss.x - 18), int(boss.y - 12)), 6)
                pygame.draw.circle(screen, (0, 0, 0), (int(boss.x + 18), int(boss.y - 12)), 6)
                pygame.draw.arc(screen, (0, 0, 0), (boss.x - 25, boss.y - 10, 50, 40), math.pi, 0, 4)
                
                # Базовый паттерн Верити: Крестовые лучи во все стороны
                if pygame.time.get_ticks() % 15 == 0:
                    for a in range(0, 360, 30):
                        rad = math.radians(a + (pygame.time.get_ticks() // 8))
                        enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=math.cos(rad)*5, dy=math.sin(rad)*5))
                
                # ФАЗА 2 (< 50% HP): Добавляется хаотичный взрывной град
                if hp_pct < 0.50 and pygame.time.get_ticks() % 25 == 0:
                    for _ in range(4):
                        enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=random.uniform(-4, 4), dy=random.uniform(3, 7)))
                
                # ФАЗА 3 БЕРСЕРК (< 10% HP): Тотальный адский Bullet-hell
                if hp_pct < 0.10:
                    for a in range(0, 360, 20):
                        rad = math.radians(a + random.randint(-5, 5))
                        enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=math.cos(rad)*4, dy=math.sin(rad)*4))

            else:
                # Обычные тематические боссы по уровням
                if current_level == 1:  # Cyber Core
                    pygame.draw.polygon(screen, (150, 0, 255), [(boss.x, boss.y + 55), (boss.x - 80, boss.y - 45), (boss.x + 80, boss.y - 45)])
                    if pygame.time.get_ticks() % 30 == 0:
                        for i in range(-3, 4): 
                            enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=i*1.5, dy=4))
                    if hp_pct < 0.50 and pygame.time.get_ticks() % 20 == 0:
                        enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=random.choice([-5, 5]), dy=2))
                    
                elif current_level == 2:  # Neon Kraken
                    pygame.draw.rect(screen, (0, 255, 100), (boss.x - 65, boss.y - 45, 130, 90), border_radius=15)
                    if pygame.time.get_ticks() % 40 == 0:
                        for a in range(0, 360, 45):
                            rad = math.radians(a)
                            enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=math.cos(rad)*4, dy=math.sin(rad)*4))
                    if hp_pct < 0.50 and pygame.time.get_ticks() % 15 == 0:
                        enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=random.uniform(-3, 3), dy=6))

                else:  # Doomsday Star
                    for i in range(6):
                        angle = i * (2 * math.pi / 6)
                        pts = [(boss.x + math.cos(angle)*70, boss.y + math.sin(angle)*70), (boss.x, boss.y)]
                        pygame.draw.polygon(screen, (255, 50, 50), pts, 3)
                    if pygame.time.get_ticks() % 25 == 0:
                        angle_to_player = math.atan2(player.y - boss.y, player.x - boss.x)
                        enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=math.cos(angle_to_player)*7, dy=math.sin(angle_to_player)*7))

                # МЕГА БЕРСЕРК обычных боссов на < 10% HP
                if hp_pct < 0.10 and pygame.time.get_ticks() % 5 == 0:
                    enemy_lasers.append(EnemyLaser(boss.x, boss.y, dx=random.uniform(-7, 7), dy=random.uniform(4, 9)))

            # Здоровье босса (HUD полоска сверху экрана)
            b_color = (255, 215, 0) if getattr(boss, "state", "") == "VERITY" else (255, 0, 100)
            if hp_pct < 0.10: 
                b_color = (255, 255, 255)  # Белая мигающая полоса берсерка
            b_name = "VERITY (:) MODE ACTIVATED)" if getattr(boss, "state", "") == "VERITY" else f"BOSS STAGE {current_level}"
            if hp_pct < 0.10: 
                b_name += " [!!! CRITICAL BERSERK !!!]"
            
            pygame.draw.rect(screen, (100, 0, 0), (WIDTH // 2 - 200, 20, 400, 15))
            pygame.draw.rect(screen, b_color, (WIDTH // 2 - 200, 20, int(400 * hp_pct), 15))
            draw_text(b_name, font, (255, 255, 255), WIDTH // 2 - 120, 40)

    elif game_state == "GAME_OVER":
        draw_text("ИГРА ОКОНЧЕНА", font_large, (255, 0, 50), WIDTH//2, HEIGHT//3, center=True)
        draw_text(f"Сектор поражения: {current_biome['name']}. Счет: {score}", font, (255, 255, 255), WIDTH//2, HEIGHT//2, center=True)
        draw_text("Нажмите ПРОБЕЛ для возврата в меню", font, (0, 255, 150), WIDTH//2, HEIGHT//2 + 60, center=True)
    pygame.display.flip()
pygame.quit()