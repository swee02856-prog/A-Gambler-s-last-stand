import pygame
import random
import math

pygame.init()

window = pygame.display.set_mode((800, 600))
window.fill((0, 0, 0))
pygame.display.set_caption("Cranked to the Max")
clock = pygame.time.Clock()

PlayerFrameLeft = pygame.image.load("assets/HakariLeft.png").convert_alpha()
PlayerFrameRight = pygame.image.load("assets/HakariRight.png").convert_alpha()

current_frame = PlayerFrameLeft
PlayerFrame = pygame.transform.scale(current_frame, (100, 100))

CursedSpirit1 = pygame.image.load("assets/CursedSpirit1.png").convert_alpha()
CursedSpirit2 = pygame.image.load("assets/CursedSpirit2.png").convert_alpha()
CursedSpirit3 = pygame.image.load("assets/CursedSpirit3.png").convert_alpha()
CursedSpirit4 = pygame.image.load("assets/CursedSpirit4.png").convert_alpha()
CursedSpirit5 = pygame.image.load("assets/CursedSpirit5.png").convert_alpha()

WORLD_HEIGHT = 2000
WORLD_WIDTH = 2000

PLAYER_X = 300
PLAYER_VEL_X = 0
PLAYER_Y = 400
PLAYER_VEL_Y = 0

TILE = 128
tile_img = pygame.image.load("assets/Tile.png").convert()
tile_img = pygame.transform.scale(tile_img, (TILE, TILE))

player_hitbox = pygame.Rect(PLAYER_X, PLAYER_Y, 100, 100)

# Enemy system
enemies = []
spawn_timer = 2
ENEMY_SPEED = 2
MAX_ENEMIES = 50
enemy_imgs = [
    pygame.transform.scale(CursedSpirit1, (60, 60)),
    pygame.transform.scale(CursedSpirit2, (60, 60)),
    pygame.transform.scale(CursedSpirit3, (60, 60)),
    pygame.transform.scale(CursedSpirit4, (60, 60)),
    pygame.transform.scale(CursedSpirit5, (60, 60)),
]

game_running = True
while game_running:
    # Events (only quitting happens here)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game_running = False

    # Input (runs every frame)
    keys = pygame.key.get_pressed()

    if keys[pygame.K_a]:
        PLAYER_VEL_X = -5
        current_frame = PlayerFrameRight
    elif keys[pygame.K_d]:
        PLAYER_VEL_X = 5
        current_frame = PlayerFrameLeft
    else:
        PLAYER_VEL_X = 0

    if keys[pygame.K_w]:
        PLAYER_VEL_Y = -4
    elif keys[pygame.K_s]:
        PLAYER_VEL_Y = 4
    else:
        PLAYER_VEL_Y = 0

    # Move player
    PLAYER_X += PLAYER_VEL_X
    PLAYER_Y += PLAYER_VEL_Y

    # Borders
    if PLAYER_X < 0:
        PLAYER_X = 0
    if PLAYER_X > WORLD_WIDTH - 100:
        PLAYER_X = WORLD_WIDTH - 100
    if PLAYER_Y < 0:
        PLAYER_Y = 0
    if PLAYER_Y > WORLD_HEIGHT - 100:
        PLAYER_Y = WORLD_HEIGHT - 100

    player_hitbox.x = PLAYER_X
    player_hitbox.y = PLAYER_Y
    cam_x = PLAYER_X - 400 + 50
    cam_y = PLAYER_Y - 300 + 50
    start_x = -(cam_x % TILE)
    start_y = -(cam_y % TILE)

    spawn_timer += 1
    if spawn_timer >= 60 and len(enemies) < MAX_ENEMIES:
        spawn_timer = 0
        angle = random.uniform(0, 2 * math.pi)
        spawn_x = PLAYER_X + math.cos(angle) * 500
        spawn_y = PLAYER_Y + math.sin(angle) * 500
        enemies.append([spawn_x, spawn_y, random.choice(enemy_imgs)])


    # Chase the player
    for enemy in enemies:
        dx = PLAYER_X - enemy[0]
        dy = PLAYER_Y - enemy[1]
        distance = math.hypot(dx, dy)
        if distance != 0:
            enemy[0] += dx / distance * ENEMY_SPEED
            enemy[1] += dy / distance * ENEMY_SPEED

    for x in range(int(start_x), 800, TILE):
        for y in range(int(start_y), 600, TILE):
            window.blit(tile_img, (x, y))

    for enemy in enemies:
        window.blit(enemy[2], (enemy[0] - cam_x, enemy[1] - cam_y))

    PlayerFrame = pygame.transform.scale(current_frame, (100, 100))
    window.blit(PlayerFrame, (PLAYER_X - cam_x, PLAYER_Y - cam_y))

    clock.tick(60)
    pygame.display.flip()