import pygame
import random
import math

pygame.init()

window = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Cranked to the Max")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 30)
small_font = pygame.font.Font(None, 22)

cream = (248, 241, 220)
red = (227, 80, 91)


def load_sprite(path, size):
    image = pygame.image.load(path).convert_alpha()
    bounds = image.get_bounding_rect()
    image = image.subsurface(bounds).copy()
    return pygame.transform.smoothscale(image, (size, size))


player_left = load_sprite("assets/HakariLeft.png", 96)
player_right = load_sprite("assets/HakariRight.png", 96)
player_frame = player_left

spirit_files = [
    "assets/CursedSpirit1.png",
    "assets/CursedSpirit2.png",
    "assets/CursedSpirit3.png",
    "assets/CursedSpirit4.png",
    "assets/CursedSpirit5.png",
]
spirit_images = [load_sprite(path, 64) for path in spirit_files]
boss_image = load_sprite("assets/kurourushi.png", 190)
tile_image = pygame.transform.scale(
    pygame.image.load("assets/Tile.png").convert(), (128, 128)
)

world_width = 2000
world_height = 2000
tile_size = 128
player_x = 300
player_y = 400
player_speed = 300

# Enemy system
enemies = []
projectiles = []
wave_sizes = [10, 25, 45, 70, 100]
wave = 1
spawned = 0
spawn_timer = 0
attack_timer = 0
break_timer = 0
game_over = False
won = False
player_health = 100
damage_timer = 0
hurt_timer = 0
held_keys = set()


def make_enemy(is_boss=False):
    angle = random.uniform(0, math.pi * 2)
    distance = random.randint(350, 500)
    x = max(30, min(world_width - 90, player_x + math.cos(angle) * distance))
    y = max(30, min(world_height - 90, player_y + math.sin(angle) * distance))
    if is_boss:
        return [x, y, boss_image, 1000, 1000, True]
    return [x, y, random.choice(spirit_images), 3, 3, False]


def start_wave():
    global spawned, spawn_timer
    spawned = 0
    spawn_timer = 0
    projectiles.clear()
    if wave == 5:
        enemies.append(make_enemy(True))


def reset_game():
    global player_x, player_y, wave, spawned, spawn_timer, attack_timer
    global break_timer, game_over, won, player_health, damage_timer, hurt_timer
    player_x = 300
    player_y = 400
    wave = 1
    spawned = 0
    spawn_timer = 0
    attack_timer = 0
    break_timer = 0
    game_over = False
    won = False
    player_health = 100
    damage_timer = 0
    hurt_timer = 0
    enemies.clear()
    projectiles.clear()
    start_wave()


def draw_health_bar(x, y, width, height, health, maximum):
    segments = 4
    gap = 2 if width > 80 else 1
    segment_width = (width - gap * (segments - 1)) // segments
    ratio = max(0, min(1, health / maximum))
    for i in range(segments):
        segment_x = x + i * (segment_width + gap)
        amount = max(0, min(1, ratio * segments - i))
        pygame.draw.rect(window, (20, 20, 20), (segment_x, y, segment_width, height))
        pygame.draw.rect(
            window,
            (255, 255, 255),
            (segment_x + 2, y + 2, segment_width - 4, height - 4),
        )
        fill_width = int((segment_width - 4) * amount)
        if fill_width > 0:
            pygame.draw.rect(
                window,
                (224, 35, 48),
                (segment_x + 2, y + 2, fill_width, height - 4),
            )
            if height >= 10:
                pygame.draw.rect(
                    window,
                    (174, 20, 35),
                    (segment_x + 2, y + height - 5, fill_width, 2),
                )

# This is the wave logic now ima make it a little hard for wave 1 etc
start_wave()
running = True
while running:
    dt = min(clock.tick(60) / 1000, 0.05)
    attack_timer = max(0, attack_timer - dt)
    damage_timer = max(0, damage_timer - dt)
    hurt_timer = max(0, hurt_timer - dt)

    # Events (only quitting happens here)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            held_keys.add(event.key)
            if game_over and event.key == pygame.K_r:
                reset_game()
        if event.type == pygame.KEYUP:
            held_keys.discard(event.key)
        if event.type == pygame.WINDOWFOCUSLOST:
            held_keys.clear()

    # Input (runs every frame)
    if not game_over and break_timer == 0:
        move_left = pygame.K_a in held_keys or pygame.K_LEFT in held_keys
        move_right = pygame.K_d in held_keys or pygame.K_RIGHT in held_keys
        move_up = pygame.K_w in held_keys or pygame.K_UP in held_keys
        move_down = pygame.K_s in held_keys or pygame.K_DOWN in held_keys
        move_x = int(move_right) - int(move_left)
        move_y = int(move_down) - int(move_up)

        # Move player
        if move_x and move_y:
            move_x *= 0.707
            move_y *= 0.707
        player_x += move_x * player_speed * dt
        player_y += move_y * player_speed * dt

        # Borders
        player_x = max(0, min(world_width - 96, player_x))
        player_y = max(0, min(world_height - 96, player_y))
        if move_x < 0:
            player_frame = player_right
        elif move_x > 0:
            player_frame = player_left

        if pygame.K_SPACE in held_keys and attack_timer == 0:
            target = None
            target_distance = 500
            for enemy in enemies:
                distance = math.hypot(
                    player_x + 48 - (enemy[0] + enemy[2].get_width() / 2),
                    player_y + 48 - (enemy[1] + enemy[2].get_height() / 2),
                )
                if distance < target_distance:
                    target = enemy
                    target_distance = distance
            if target:
                start_x = player_x + 48
                start_y = player_y + 48
                target_x = target[0] + target[2].get_width() / 2
                target_y = target[1] + target[2].get_height() / 2
                dx = target_x - start_x
                dy = target_y - start_y
                distance = math.hypot(dx, dy)
                projectiles.append(
                    [start_x, start_y, dx / distance * 650, dy / distance * 650, 20 if target[5] else 1, 1.2]
                )
                attack_timer = 0.22

        if spawned < wave_sizes[wave - 1]:
            spawn_timer += dt
            if spawn_timer >= 0.45:
                spawn_timer = 0
                enemies.append(make_enemy())
                spawned += 1

        # Chase the player
        for enemy in enemies:
            dx = player_x - enemy[0]
            dy = player_y - enemy[1]
            distance = math.hypot(dx, dy)
            if distance:
                speed = 45 if enemy[5] else 84
                enemy[0] += dx / distance * speed * dt
                enemy[1] += dy / distance * speed * dt

        player_rect = pygame.Rect(int(player_x), int(player_y), 96, 96)
        touching = None
        for enemy in enemies:
            enemy_rect = pygame.Rect(
                int(enemy[0]), int(enemy[1]), enemy[2].get_width(), enemy[2].get_height()
            )
            if player_rect.colliderect(enemy_rect):
                touching = enemy
                break
        if touching and damage_timer == 0:
            player_health = max(0, player_health - (20 if touching[5] else 10))
            damage_timer = 0.75
            hurt_timer = 0.25
            if player_health == 0:
                game_over = True

        for projectile in projectiles[:]:
            projectile[0] += projectile[2] * dt
            projectile[1] += projectile[3] * dt
            projectile[5] -= dt
            hit_enemy = None
            for enemy in enemies:
                hit_distance = math.hypot(
                    projectile[0] - (enemy[0] + enemy[2].get_width() / 2),
                    projectile[1] - (enemy[1] + enemy[2].get_height() / 2),
                )
                if hit_distance < enemy[2].get_width() / 2 + 9:
                    hit_enemy = enemy
                    break
            if hit_enemy:
                hit_enemy[3] -= projectile[4]
                projectiles.remove(projectile)
                if hit_enemy[3] <= 0:
                    enemies.remove(hit_enemy)
            elif projectile[5] <= 0:
                projectiles.remove(projectile)

    if not game_over and spawned == wave_sizes[wave - 1] and not enemies:
        if wave == 5:
            game_over = True
            won = True
        else:
            break_timer += dt
            if break_timer >= 2:
                wave += 1
                break_timer = 0
                start_wave()

    cam_x = player_x - 352
    cam_y = player_y - 252
    window.fill((31, 40, 43))
    start_x = -(cam_x % tile_size)
    start_y = -(cam_y % tile_size)
    for x in range(int(start_x), 800, tile_size):
        for y in range(int(start_y), 600, tile_size):
            window.blit(tile_image, (x, y))

    for enemy in enemies:
        image = enemy[2]
        screen_x = enemy[0] - cam_x
        screen_y = enemy[1] - cam_y
        window.blit(image, (screen_x, screen_y))
        if enemy[5]:
            bar_width = 160
            bar_x = screen_x + image.get_width() / 2 - bar_width / 2
            draw_health_bar(int(bar_x), int(screen_y - 13), bar_width, 10, enemy[3], enemy[4])
        else:
            bar_width = 36
            bar_x = screen_x + 14
            draw_health_bar(int(bar_x), int(screen_y - 9), bar_width, 8, enemy[3], enemy[4])

    for projectile in projectiles:
        screen_x = int(projectile[0] - cam_x)
        screen_y = int(projectile[1] - cam_y)
        pygame.draw.circle(window, (0, 255, 0), (screen_x, screen_y), 8)

    player_screen_x = int(player_x - cam_x)
    player_screen_y = int(player_y - cam_y)
    if hurt_timer == 0 or int(hurt_timer * 12) % 2 == 0:
        window.blit(player_frame, (player_screen_x, player_screen_y))
    if hurt_timer > 0:
        pygame.draw.rect(window, red, (player_screen_x, player_screen_y, 96, 96), 3)

    #Will be making the health bar now
    wave_text = small_font.render("WAVE " + str(wave), True, cream)
    window.blit(wave_text, (16, 16))

    bar_x = 590
    bar_y = 17
    draw_health_bar(bar_x, bar_y, 184, 25, player_health, 100)

    heart_rows = [
        [(2, 3), (6, 7)],
        [(1, 8)],
        [(0, 9)],
        [(0, 9)],
        [(1, 8)],
        [(2, 7)],
        [(3, 6)],
        [(4, 5)],
    ]
    heart_x = 520
    heart_y = 5
    pixel_size = 6
    heart_pixels = set()
    for row, spans in enumerate(heart_rows):
        for first, last in spans:
            for col in range(first, last + 1):
                heart_pixels.add((col, row))
                pygame.draw.rect(
                    window,
                    (20, 20, 20),
                    (heart_x + col * pixel_size, heart_y + row * pixel_size, pixel_size, pixel_size),
                )
    for col, row in heart_pixels:
        inside = all(
            point in heart_pixels
            for point in ((col - 1, row), (col + 1, row), (col, row - 1), (col, row + 1))
        )
        if inside:
            heart_color = (174, 20, 35) if row >= 5 else (224, 35, 48)
            pygame.draw.rect(
                window,
                heart_color,
                (heart_x + col * pixel_size, heart_y + row * pixel_size, pixel_size, pixel_size),
            )

    if break_timer > 0 or game_over:
        if game_over and won:
            message = "You won all waves cleared hakari is happy"
        elif game_over:
            message = "They beat u lil bro. You can Press R to Restart"
        else:
            message = "The wave is cleared"
        label = font.render(message, True, cream)
        text_x = 400 - label.get_width() / 2
        text_y = 285
        pygame.draw.rect(window, (32, 34, 30), (text_x - 14, text_y - 8, label.get_width() + 28, 40))
        window.blit(label, (text_x, text_y))

    pygame.display.flip()

pygame.quit()
