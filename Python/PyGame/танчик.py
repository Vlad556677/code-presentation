import pygame
import sys

# Инициализация
pygame.init()

# Настройки экрана
WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Танчики на двоих")
clock = pygame.time.Clock()

# Цвета
BG_COLOR = (30, 30, 30)
WALL_COLOR = (100, 100, 100)       # Железная стена (неразрушимая)
BRICK_COLOR = (180, 80, 50)       # Кирпич (разрушаемый)
P1_COLOR = (50, 200, 50)          # Зеленый танк
P2_COLOR = (200, 150, 50)         # Желтый танк
BULLET_COLOR = (255, 255, 255)

# Размер одной плитки на карте
TILE_SIZE = 50

# Карта уровня (W - стена, B - кирпич, . - пусто)
MAP = [
    "WWWWWWWWWWWWWWWWWW",
    "W.B............B.W",
    "W.B.WW.BBBB.WW.B.W",
    "W....B..WW..B....W",
    "W.WW.B..WW..B.WW.W",
    "W.BB....BB....BB.W",
    "W....WW....WW....W",
    "W.BB....BB....BB.W",
    "W.WW.B..WW..B.WW.W",
    "W....B..WW..B....W",
    "W.B.WW.BBBB.WW.B.W",
    "W.B............B.W",
    "WWWWWWWWWWWWWWWWWW"
]

class Wall(pygame.sprite.Sprite):
    def __init__(self, x, y, is_destroyable):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill(BRICK_COLOR if is_destroyable else WALL_COLOR)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.is_destroyable = is_destroyable

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx, dy, owner):
        super().__init__()
        self.image = pygame.Surface((8, 8))
        self.image.fill(BULLET_COLOR)
        self.rect = self.image.get_rect(center=(x, y))
        self.dx = dx
        self.dy = dy
        self.speed = 7
        self.owner = owner

    def update(self):
        self.rect.x += self.dx * self.speed
        self.rect.y += self.dy * self.speed
        
        # Удаление пули при выходе за границы экрана
        if self.rect.right < 0 or self.rect.left > WIDTH or self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.kill()

class Tank(pygame.sprite.Sprite):
    def __init__(self, x, y, color, controls):
        super().__init__()
        self.color = color
        self.controls = controls
        
        self.image = pygame.Surface((TILE_SIZE - 6, TILE_SIZE - 6))
        self.image.fill(color)
        self.rect = self.image.get_rect(topleft=(x, y))
        
        # Начальное направление (вверх)
        self.dx = 0
        self.dy = -1
        self.speed = 3
        
        # Задержка между выстрелами (в миллисекундах)
        self.shoot_cooldown = 500 
        self.last_shot = pygame.time.get_ticks()

    def update(self, keys, walls, other_tank):
        # Движение и разворот башни
        move_x, move_y = 0, 0
        if keys[self.controls['up']]:
            move_y = -self.speed
            self.dx, self.dy = 0, -1
        elif keys[self.controls['down']]:
            move_y = self.speed
            self.dx, self.dy = 0, 1
        elif keys[self.controls['left']]:
            move_x = -self.speed
            self.dx, self.dy = -1, 0
        elif keys[self.controls['right']]:
            move_x = self.speed
            self.dx, self.dy = 1, 0

        # Движение по X с проверкой столкновений
        if move_x != 0:
            self.rect.x += move_x
            if pygame.sprite.spritecollideany(self, walls) or self.rect.colliderect(other_tank.rect):
                self.rect.x -= move_x

        # Движение по Y с проверкой столкновений
        if move_y != 0:
            self.rect.y += move_y
            if pygame.sprite.spritecollideany(self, walls) or self.rect.colliderect(other_tank.rect):
                self.rect.y -= move_y

    def shoot(self, bullets_group):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_cooldown:
            self.last_shot = now
            # Создаем пулю перед танком в направлении его ствола
            bullet_x = self.rect.centerx + self.dx * 25
            bullet_y = self.rect.centery + self.dy * 25
            bullet = Bullet(bullet_x, bullet_y, self.dx, self.dy, self)
            bullets_group.add(bullet)

    def draw_barrel(self, surface):
        # Отрисовка дула танка
        barrel_end_x = self.rect.centerx + self.dx * 22
        barrel_end_y = self.rect.centery + self.dy * 22
        pygame.draw.line(surface, (255, 255, 255), self.rect.center, (barrel_end_x, barrel_end_y), 6)


# Создание карты
walls = pygame.sprite.Group()
for row_idx, row in enumerate(MAP):
    for col_idx, cell in enumerate(row):
        if cell == 'W':
            walls.add(Wall(col_idx * TILE_SIZE, row_idx * TILE_SIZE, is_destroyable=False))
        elif cell == 'B':
            walls.add(Wall(col_idx * TILE_SIZE, row_idx * TILE_SIZE, is_destroyable=True))

# Раскладка управления
p1_controls = {'up': pygame.K_w, 'down': pygame.K_s, 'left': pygame.K_a, 'right': pygame.K_d, 'shoot': pygame.K_SPACE}
p2_controls = {'up': pygame.K_UP, 'down': pygame.K_DOWN, 'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'shoot': pygame.K_KP_ENTER}

# Создание танков (в противоположных углах карты)
tank1 = Tank(TILE_SIZE + 3, TILE_SIZE + 3, P1_COLOR, p1_controls)
tank2 = Tank(WIDTH - TILE_SIZE * 2 + 3, HEIGHT - TILE_SIZE * 2 + 3, P2_COLOR, p2_controls)

bullets = pygame.sprite.Group()
font = pygame.font.SysFont("Arial", 22, bold=True)

# Счет игры
score_p1 = 0
score_p2 = 0

# Замените создание танков (перед главным циклом) на эти строки:
tank1 = Tank(TILE_SIZE + 3, TILE_SIZE + 3, P1_COLOR, p1_controls)
tank2 = Tank((WIDTH - TILE_SIZE * 3) + 3, (HEIGHT - TILE_SIZE * 2) + 3, P2_COLOR, p2_controls)

# И замените саму функцию reset_positions():
def reset_positions():
    # Левый верхний угол (плитка 1, 1)
    tank1.rect.topleft = (TILE_SIZE + 3, TILE_SIZE + 3)
    
    # Правый нижний угол, но на одну плитку левее (плитка 15, 11), где точно пусто
    tank2.rect.topleft = ((WIDTH - TILE_SIZE * 3) + 3, (HEIGHT - TILE_SIZE * 2) + 3)
    
    tank1.dx, tank1.dy = 0, 1
    tank2.dx, tank2.dy = 0, -1
    bullets.empty()

# Главный цикл
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.KEYDOWN:
            if event.key == tank1.controls['shoot']:
                tank1.shoot(bullets)
            if event.key == tank2.controls['shoot']:
                tank2.shoot(bullets)

    keys = pygame.key.get_pressed()
    
    # Обновление танков и пуль
    tank1.update(keys, walls, tank2)
    tank2.update(keys, walls, tank1)
    bullets.update()

    # --- Обработка столкновений пуль ---
    for bullet in list(bullets):
        # Попадание в стены
        hit_walls = pygame.sprite.spritecollide(bullet, walls, False)
        if hit_walls:
            bullet.kill()
            for wall in hit_walls:
                if wall.is_destroyable:
                    wall.kill() # Разрушаем кирпич
            continue

        # Попадание пули Танка 2 в Танк 1
        if bullet.owner == tank2 and bullet.rect.colliderect(tank1.rect):
            bullet.kill()
            score_p2 += 1
            reset_positions()
            
        # Попадание пули Танка 1 в Танк 2
        elif bullet.owner == tank1 and bullet.rect.colliderect(tank2.rect):
            bullet.kill()
            score_p1 += 1
            reset_positions()

    # --- Отрисовка графики ---
    screen.fill(BG_COLOR)
    walls.draw(screen)
    bullets.draw(screen)
    
    # Рисуем танки и их дула отдельной функцией
    screen.blit(tank1.image, tank1.rect)
    tank1.draw_barrel(screen)
    screen.blit(tank2.image, tank2.rect)
    tank2.draw_barrel(screen)

    # Вывод счета на экран
    score_text = font.render(f"Игрок 1 (Зеленый): {score_p1}   |   Игрок 2 (Желтый): {score_p2}", True, BULLET_COLOR)
    screen.blit(score_text, (20, HEIGHT - 40))

    pygame.display.flip()
