import pygame
import random
import time

pygame.init()

# Окно
WIDTH, HEIGHT = 800, 600
FPS = 60

# Игра
TILE_SIZE = 40
GRID_WIDTH = WIDTH // TILE_SIZE
GRID_HEIGHT = HEIGHT // TILE_SIZE
NUM_KEYS = 5
BOMB_TIMER = 2000
EXPLOSION_RADIUS = 2

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (50, 50, 50)
RED = (255, 0, 0)

# Ресы
player_img = pygame.image.load('player.png')
enemy_img = pygame.image.load('enemy.png')
item_img = pygame.image.load('key.png')
heart_img = pygame.image.load('heart.png')
bomb_img = pygame.image.load('bomb.png')
damage_sound = pygame.mixer.Sound('damage_sound.wav')
pickup_sound = pygame.mixer.Sound('pickup_sound.wav')
set_bomb_sound = pygame.mixer.Sound('set_bomb.wav')
explosion_sound = pygame.mixer.Sound('explosion.wav')
pygame.mixer.music.load('background_music.mp3')

# Масштабирование
player_img = pygame.transform.scale(player_img, (TILE_SIZE, TILE_SIZE))
enemy_img = pygame.transform.scale(enemy_img, (TILE_SIZE, TILE_SIZE))
item_img = pygame.transform.scale(item_img, (TILE_SIZE, TILE_SIZE))
heart_img = pygame.transform.scale(heart_img, (TILE_SIZE, TILE_SIZE))
bomb_img = pygame.transform.scale(bomb_img, (TILE_SIZE, TILE_SIZE))

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pixel RPG")
clock = pygame.time.Clock()

# Лабиринт
def generate_maze(grid_width, grid_height):
    maze = [[1 for _ in range(grid_width)] for _ in range(grid_height)]
    stack = []
    start_x, start_y = random.randint(0, grid_width - 1), random.randint(0, grid_height - 1)
    maze[start_y][start_x] = 0
    stack.append((start_x, start_y))

    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    while stack:
        x, y = stack[-1]
        random.shuffle(directions)
        found = False
        for dx, dy in directions:
            nx, ny = x + dx * 2, y + dy * 2
            if 0 <= nx < grid_width and 0 <= ny < grid_height and maze[ny][nx] == 1:
                maze[ny][nx] = 0
                maze[y + dy][x + dx] = 0
                stack.append((nx, ny))
                found = True
                break
        if not found:
            stack.pop()

    return maze, (start_x, start_y)

# Создание уровня
maze, start_position = generate_maze(GRID_WIDTH, GRID_HEIGHT)
exit_position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
while maze[exit_position[1]][exit_position[0]] == 1 or exit_position == start_position:
    exit_position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))

exit_unlocked = False

# Отрисовка лабиринта
def draw_maze(surface, maze):
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            if cell == 1:
                pygame.draw.rect(surface, GRAY, (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    
    # Отрисовка рамки выхода
    exit_x, exit_y = exit_position
    if exit_unlocked:
        color = (0, 255, 0)
    else:
        color = (0, 191, 255)
    pygame.draw.rect(surface, color,
                     (exit_x * TILE_SIZE, exit_y * TILE_SIZE, TILE_SIZE, TILE_SIZE),
                     3)

def check_exit(player):
    global exit_unlocked, running
    if player.keys_collected == NUM_KEYS:
        exit_unlocked = True
    if exit_unlocked and (player.rect.topleft == (exit_position[0] * TILE_SIZE, exit_position[1] * TILE_SIZE)):
        print("Вы выиграли!")
        running = False


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = player_img
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.keys_collected = 0
        self.health = 3
        self.move_timer = 0
        self.move_delay = 200
        self.has_bomb = False

    def move(self, dx, dy, maze, current_time):
        if current_time - self.move_timer > self.move_delay:
            nx, ny = (self.rect.x // TILE_SIZE + dx, self.rect.y // TILE_SIZE + dy)
            if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT and maze[ny][nx] == 0:
                self.rect.x += dx * TILE_SIZE
                self.rect.y += dy * TILE_SIZE
            self.move_timer = current_time

    def place_bomb(self, current_time):
        if not self.has_bomb:
            self.has_bomb = True
            bomb = Bomb(self.rect.centerx, self.rect.centery, current_time)
            set_bomb_sound.play()
            return bomb
        return None


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = enemy_img
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.health = 1
        self.direction = random.choice([(0, 1), (1, 0), (0, -1), (-1, 0)])
        self.move_timer = 0
        self.move_delay = 500

    def update(self, maze, current_time):
        if current_time - self.move_timer > self.move_delay:
            dx, dy = self.direction
            nx, ny = (self.rect.x // TILE_SIZE + dx, self.rect.y // TILE_SIZE + dy)
            if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT and maze[ny][nx] == 0:
                self.rect.x += dx * TILE_SIZE
                self.rect.y += dy * TILE_SIZE
            else:
                self.direction = random.choice([(0, 1), (1, 0), (0, -1), (-1, 0)])
            self.move_timer = current_time



class Bomb(pygame.sprite.Sprite):
    def __init__(self, x, y, start_time):
        super().__init__()
        self.image = bomb_img
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.timer = start_time

    def explode(self):
        explosion_sound.play()
        print("Бомба взорвалась!")

# Предмет
class Item(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = item_img
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

# Игровой цикл
running = True
start_time = pygame.time.get_ticks()

# Создание объектов
player = Player(start_position[0] * TILE_SIZE, start_position[1] * TILE_SIZE)
all_sprites = pygame.sprite.Group()
all_sprites.add(player)

enemies = pygame.sprite.Group()
for _ in range(5):
    x, y = random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)
    if maze[y][x] == 0:
        enemy = Enemy(x * TILE_SIZE, y * TILE_SIZE)
        all_sprites.add(enemy)
        enemies.add(enemy)

items = pygame.sprite.Group()
keys_spawned = 0
while keys_spawned < NUM_KEYS:
    x, y = random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)
    if maze[y][x] == 0 and not any(item.rect.topleft == (x * TILE_SIZE, y * TILE_SIZE) for item in items):
        item = Item(x * TILE_SIZE, y * TILE_SIZE)
        all_sprites.add(item)
        items.add(item)
        keys_spawned += 1

bombs = pygame.sprite.Group()

# Музон
pygame.mixer.music.play(-1)

while running:
    clock.tick(FPS)
    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Движение игрока
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        player.move(0, -1, maze, current_time)
    if keys[pygame.K_DOWN]:
        player.move(0, 1, maze, current_time)
    if keys[pygame.K_LEFT]:
        player.move(-1, 0, maze, current_time)
    if keys[pygame.K_RIGHT]:
        player.move(1, 0, maze, current_time)

    # Установка бомбы
    if keys[pygame.K_SPACE]:
        bomb = player.place_bomb(current_time)
        if bomb:
            bombs.add(bomb)
            all_sprites.add(bomb)

    # Проверка бомбы
    for bomb in bombs.copy():
        if current_time - bomb.timer >= BOMB_TIMER:
            bomb.explode()
            bombs.remove(bomb)
            all_sprites.remove(bomb)
            player.has_bomb = False
            for enemy in enemies:
                if abs(bomb.rect.centerx - enemy.rect.centerx) < TILE_SIZE * EXPLOSION_RADIUS and \
                        abs(bomb.rect.centery - enemy.rect.centery) < TILE_SIZE * EXPLOSION_RADIUS:
                    enemy.health -= 1
                    if enemy.health <= 0:
                        enemy.kill()

    # Проверка ключей
    for item in items.copy():
        if player.rect.colliderect(item.rect):
            pickup_sound.play()
            items.remove(item)
            all_sprites.remove(item)
            player.keys_collected += 1
            print(f"Ключи собраны: {player.keys_collected}/{NUM_KEYS}")

    check_exit(player)

    for enemy in enemies:
        enemy.update(maze, current_time)

    screen.fill(BLACK)
    draw_maze(screen, maze)
    all_sprites.draw(screen)

    # Отрисовка интерфейса
    for i in range(player.health):
        screen.blit(heart_img, (WIDTH - (i + 1) * TILE_SIZE, 10))

    pygame.display.flip()

pygame.quit()