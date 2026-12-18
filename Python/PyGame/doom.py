import pygame
import math
import sys

# --- НАСТРОЙКИ ---
WIDTH, HEIGHT = 800, 600
HALF_HEIGHT = HEIGHT // 2
FPS = 60
FOV = math.pi / 3
HALF_FOV = FOV / 2
NUM_RAYS = WIDTH // 2
MAX_DEPTH = 20
SCALE = WIDTH // NUM_RAYS
TILE_SIZE = 64

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DOOM Python")
clock = pygame.time.Clock()
font = pygame.font.SysFont('Impact', 36)

# --- ГЕНЕРАЦИЯ ТЕКСТУР ---
def create_texture(type_):
    surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
    if type_ == 1: # Кирпич
        surf.fill((90, 20, 20))
        for y in range(0, TILE_SIZE, 16):
            offset = 8 if (y // 16) % 2 == 0 else 0
            for x in range(-16, TILE_SIZE, 32):
                pygame.draw.rect(surf, (140, 30, 30), (x + offset, y, 30, 14))
                pygame.draw.rect(surf, (180, 50, 50), (x + offset, y, 30, 2))
    elif type_ == 2: # Камень
        surf.fill((80, 80, 80))
        for _ in range(200):
            px, py = pygame.time.get_ticks() % 64, (pygame.time.get_ticks() * 3) % 64
            c = 60 + (px * py) % 80
            pygame.draw.rect(surf, (c, c, c), (px, py, 2, 2))
        for y in range(0, TILE_SIZE, 16):
            pygame.draw.line(surf, (40, 40, 40), (0, y), (TILE_SIZE, y), 2)
    else: # Металл
        surf.fill((50, 60, 80))
        pygame.draw.rect(surf, (30, 40, 60), (0, 0, TILE_SIZE, TILE_SIZE), 4)
        pygame.draw.line(surf, (100, 110, 130), (0, 32), (TILE_SIZE, 32), 2)
        for i in range(4):
            for j in range(4):
                pygame.draw.circle(surf, (150, 160, 180), (i*16+8, j*16+8), 2)
    return surf

textures = [create_texture(1), create_texture(2), create_texture(3)]

# --- КАРТА ---
MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,2,2,0,0,3,3,3,0,0,0,0,2,0,1],
    [1,0,2,0,0,0,3,0,3,0,0,0,0,0,0,1],
    [1,0,2,2,0,0,3,3,3,0,0,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,0,1,0,1],
    [1,0,0,0,0,1,1,0,1,1,0,1,0,1,0,1],
    [1,1,1,1,0,1,0,0,0,1,0,1,0,1,0,1],
    [1,0,0,1,0,1,0,0,0,1,0,1,0,0,0,1],
    [1,0,0,1,0,1,1,1,1,1,0,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]
MAP_H = len(MAP)
MAP_W = len(MAP[0])

# --- ИГРОК И ВРАГИ ---
class Player:
    def __init__(self):
        # ИСПРАВЛЕНО: Игрок появляется в пустой клетке (1.5, 1.5), а не внутри стены
        self.x, self.y = 1.5, 1.5
        self.angle = 0
        self.hp = 100
        self.ammo = 50

class Enemy:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.hp = 30
        self.alive = True
        self.hit_flash = 0

player = Player()
# ИСПРАВЛЕНО: Позиции врагов скорректированы, чтобы они не застряли в стенах
enemies = [Enemy(5.5, 2.5), Enemy(10.5, 10.5), Enemy(2.5, 8.5), Enemy(12.5, 5.5)]

# --- УПРАВЛЕНИЕ ---
mouse_locked = False
shoot_timer = 0 # ИСПРАВЛЕНО: Таймер для отображения вспышки выстрела

def check_wall(x, y):
    ix, iy = int(x), int(y)
    if ix < 0 or ix >= MAP_W or iy < 0 or iy >= MAP_H: return True
    return MAP[iy][ix] > 0

def cast_ray(px, py, angle, max_dist=20):
    sin_a = math.sin(angle)
    cos_a = math.cos(angle)
    for dist in range(1, int(max_dist * 20)):
        d = dist / 20
        tx, ty = px + cos_a * d, py + sin_a * d
        if check_wall(tx, ty):
            return d
    return max_dist

# --- ОТРИСОВКА СТЕН (DDA) ---
def draw_walls():
    depth_buffer = [MAX_DEPTH] * NUM_RAYS
    
    for ray in range(NUM_RAYS):
        ray_angle = player.angle - HALF_FOV + (ray / NUM_RAYS) * FOV
        sin_a = math.sin(ray_angle)
        cos_a = math.cos(ray_angle)
        
        map_x, map_y = int(player.x), int(player.y)
        delta_dist_x = abs(1 / cos_a) if cos_a != 0 else 1e30
        delta_dist_y = abs(1 / sin_a) if sin_a != 0 else 1e30
        
        if cos_a < 0:
            step_x = -1
            side_dist_x = (player.x - map_x) * delta_dist_x
        else:
            step_x = 1
            side_dist_x = (map_x + 1.0 - player.x) * delta_dist_x
            
        if sin_a < 0:
            step_y = -1
            side_dist_y = (player.y - map_y) * delta_dist_y
        else:
            step_y = 1
            side_dist_y = (map_y + 1.0 - player.y) * delta_dist_y
            
        side = 0
        while True:
            if side_dist_x < side_dist_y:
                side_dist_x += delta_dist_x
                map_x += step_x
                side = 0
            else:
                side_dist_y += delta_dist_y
                map_y += step_y
                side = 1
                
            if map_x < 0 or map_x >= MAP_W or map_y < 0 or map_y >= MAP_H:
                break
            if MAP[map_y][map_x] > 0:
                break
                
        if side == 0:
            perp_wall_dist = (map_x - player.x + (1 - step_x) / 2) / cos_a
        else:
            perp_wall_dist = (map_y - player.y + (1 - step_y) / 2) / sin_a
            
        perp_wall_dist = max(0.0001, perp_wall_dist)
        depth_buffer[ray] = perp_wall_dist
        
        line_height = int(HEIGHT / perp_wall_dist)
        draw_start = -line_height // 2 + HALF_HEIGHT
        
        if side == 0:
            wall_x = player.y + perp_wall_dist * sin_a
        else:
            wall_x = player.x + perp_wall_dist * cos_a
        wall_x -= math.floor(wall_x)
        
        tex_x = int(wall_x * TILE_SIZE)
        if (side == 0 and cos_a > 0) or (side == 1 and sin_a < 0):
            tex_x = TILE_SIZE - tex_x - 1
            
        tex_x = max(0, min(TILE_SIZE - 1, tex_x))
            
        tex_type = MAP[map_y][map_x] - 1
        if tex_type >= len(textures): tex_type = 0
        texture = textures[tex_type]
        
        shade = 1.0 if side == 0 else 0.6
        shade *= max(0.2, 1.0 - perp_wall_dist / 15)
        
        col_surf = pygame.Surface((1, TILE_SIZE))
        col_surf.blit(texture, (0, 0), (tex_x, 0, 1, TILE_SIZE))
        
        scaled_col = pygame.transform.scale(col_surf, (SCALE, line_height))
        
        if shade < 0.95:
            dark_surf = pygame.Surface((SCALE, line_height), pygame.SRCALPHA)
            dark_surf.fill((0, 0, 0, int(255 * (1 - shade))))
            scaled_col.blit(dark_surf, (0, 0))
            
        screen.blit(scaled_col, (ray * SCALE, draw_start))
        
    return depth_buffer

# --- ОТРИСОВКА СПРАЙТОВ (ВРАГИ) ---
def draw_sprites(depth_buffer):
    alive_enemies = [e for e in enemies if e.alive]
    alive_enemies.sort(key=lambda e: (e.x - player.x)**2 + (e.y - player.y)**2, reverse=True)
    
    for enemy in alive_enemies:
        dx = enemy.x - player.x
        dy = enemy.y - player.y
        dist = math.hypot(dx, dy)
        
        angle_to_enemy = math.atan2(dy, dx)
        delta_angle = (angle_to_enemy - player.angle + math.pi) % (2 * math.pi) - math.pi
        
        if abs(delta_angle) < HALF_FOV + 0.3 and dist > 0.5:
            screen_x = int((delta_angle / FOV + 0.5) * WIDTH)
            
            sprite_h = int(HEIGHT / dist * 0.6)
            sprite_w = int(sprite_h * 0.7)
            
            draw_start_y = HALF_HEIGHT - sprite_h // 2
            
            ray_idx = int((screen_x / WIDTH) * NUM_RAYS)
            ray_idx = max(0, min(NUM_RAYS - 1, ray_idx))
            
            if dist < depth_buffer[ray_idx]:
                demon_surf = pygame.Surface((sprite_w, sprite_h), pygame.SRCALPHA)
                
                color = (200, 30, 30) if enemy.hit_flash <= 0 else (255, 200, 200)
                pygame.draw.ellipse(demon_surf, color, (0, sprite_h//4, sprite_w, sprite_h*3//4))
                pygame.draw.circle(demon_surf, color, (sprite_w//2, sprite_h//4), sprite_w//3)
                
                eye_size = max(2, sprite_w // 10)
                pygame.draw.circle(demon_surf, (255, 255, 0), (sprite_w//3, sprite_h//4), eye_size)
                pygame.draw.circle(demon_surf, (255, 255, 0), (sprite_w*2//3, sprite_h//4), eye_size)
                
                pygame.draw.rect(demon_surf, (50, 0, 0), (sprite_w//3, sprite_h//2, sprite_w//3, sprite_h//6))
                
                screen.blit(demon_surf, (screen_x - sprite_w // 2, draw_start_y))

# --- ОТРИСОВКА HUD ---
def draw_hud(shoot_timer):
    pygame.draw.rect(screen, (50, 50, 50), (0, HEIGHT - 60, WIDTH, 60))
    pygame.draw.line(screen, (150, 0, 0), (0, HEIGHT - 60), (WIDTH, HEIGHT - 60), 3)
    
    hp_text = font.render(f"HP: {max(0, int(player.hp))}", True, (255, 0, 0))
    ammo_text = font.render(f"AMMO: {player.ammo}", True, (255, 0, 0))
    
    screen.blit(hp_text, (20, HEIGHT - 50))
    screen.blit(ammo_text, (WIDTH - 180, HEIGHT - 50))
    
    # Оружие
    gun_color = (30, 30, 30)
    pygame.draw.rect(screen, gun_color, (WIDTH//2 - 20, HEIGHT - 120, 40, 120))
    pygame.draw.rect(screen, (60, 60, 60), (WIDTH//2 - 10, HEIGHT - 150, 20, 50))
    
    # ИСПРАВЛЕНО: Визуальная вспышка при выстреле
    if shoot_timer > 0:
        pygame.draw.circle(screen, (255, 255, 200), (WIDTH//2, HEIGHT - 150), 35)
        pygame.draw.circle(screen, (255, 200, 0), (WIDTH//2, HEIGHT - 150), 20)
        pygame.draw.circle(screen, (255, 100, 0), (WIDTH//2, HEIGHT - 150), 10)

# --- ИГРОВОЙ ЦИКЛ ---
def main():
    global mouse_locked, shoot_timer
    running = True
    
    while running:
        dt = clock.tick(FPS) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if not mouse_locked:
                    pygame.mouse.set_visible(False)
                    pygame.event.set_grab(True)
                    mouse_locked = True
                elif event.button == 1: # ЛКМ Стрельба
                    if player.ammo > 0:
                        player.ammo -= 1
                        shoot_timer = 0.1 # Запуск вспышки
                        
                        # Проверка попадания
                        for e in enemies:
                            if not e.alive: continue
                            dx, dy = e.x - player.x, e.y - player.y
                            dist = math.hypot(dx, dy)
                            angle = math.atan2(dy, dx)
                            da = (angle - player.angle + math.pi) % (2 * math.pi) - math.pi
                            if abs(da) < 0.15 and dist < 15:
                                if cast_ray(player.x, player.y, player.angle, dist) >= dist - 0.2:
                                    e.hp -= 25
                                    e.hit_flash = 0.2
                                    if e.hp <= 0: e.alive = False
                                    break
                                    
            if event.type == pygame.MOUSEMOTION and mouse_locked:
                player.angle += event.rel[0] * 0.003

        # Таймеры
        if shoot_timer > 0: shoot_timer -= dt

        # Движение
        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            running = False
            
        new_x, new_y = player.x, player.y
        
        # ИСПРАВЛЕНО: Движение зависит от времени (dt), а не от FPS
        move_speed = 3.0 * dt
        if keys[pygame.K_LSHIFT]: move_speed *= 2
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            new_x += math.cos(player.angle) * move_speed
            new_y += math.sin(player.angle) * move_speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            new_x -= math.cos(player.angle) * move_speed
            new_y -= math.sin(player.angle) * move_speed
        if keys[pygame.K_a]:
            new_x += math.cos(player.angle - math.pi/2) * move_speed
            new_y += math.sin(player.angle - math.pi/2) * move_speed
        if keys[pygame.K_d]:
            new_x += math.cos(player.angle + math.pi/2) * move_speed
            new_y += math.sin(player.angle + math.pi/2) * move_speed
            
        # Коллизия со стенами
        if not check_wall(new_x, player.y): player.x = new_x
        if not check_wall(player.x, new_y): player.y = new_y

        # Обновление врагов
        for e in enemies:
            if not e.alive: continue
            if e.hit_flash > 0: e.hit_flash -= dt
            
            dx, dy = player.x - e.x, player.y - e.y
            dist = math.hypot(dx, dy)
            
            if dist < 6 and cast_ray(e.x, e.y, math.atan2(dy, dx), dist) >= dist - 0.2:
                if dist > 1.0:
                    # ИСПРАВЛЕНО: Враги двигаются с учетом стен и не проходят сквозь них
                    enemy_speed = 1.5 * dt
                    en_x = e.x + (dx / dist) * enemy_speed
                    en_y = e.y + (dy / dist) * enemy_speed
                    if not check_wall(en_x, e.y): e.x = en_x
                    if not check_wall(e.x, en_y): e.y = en_y
                else:
                    player.hp -= 10 * dt
            
        if player.hp <= 0:
            print("ВЫ ПОГИБЛИ")
            running = False

        # --- РЕНДЕР ---
        screen.fill((20, 20, 30))
        pygame.draw.rect(screen, (40, 30, 20), (0, HALF_HEIGHT, WIDTH, HALF_HEIGHT))
        
        z_buf = draw_walls()
        draw_sprites(z_buf)
        draw_hud(shoot_timer)
        
        # Прицел
        pygame.draw.line(screen, (255, 0, 0), (WIDTH//2 - 10, HALF_HEIGHT), (WIDTH//2 + 10, HALF_HEIGHT), 2)
        pygame.draw.line(screen, (255, 0, 0), (WIDTH//2, HALF_HEIGHT - 10), (WIDTH//2, HALF_HEIGHT + 10), 2)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()