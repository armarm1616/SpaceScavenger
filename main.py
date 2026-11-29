import pygame
import random
import sys


WIDTH = 800
HEIGHT = 600

# Цвета
BLACK = (10, 10, 30)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 0)
RED = (220, 60, 60)
BLUE = (50, 150, 255)
GRAY = (130, 130, 130)
CYAN = (0, 200, 255)
GREEN = (0, 255, 100)

# Настройки бонусов
BONUS_INTERVAL = 5000   # новый бонус раз в 5 секунд (мс)
SHIELD_TIME = 5000      # щит действует 5 секунд (мс)
MAX_LIVES = 5


def spawn_bonus():
    """Создаёт бонус случайного типа: щит или дополнительная жизнь."""
    kind = random.choice(["shield", "life"])
    rect = pygame.Rect(random.randint(20, WIDTH - 40), -30, 24, 24)
    return {"rect": rect, "kind": kind}


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Космический мусорщик")

    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)

    # Игрок
    player = pygame.Rect(380, 500, 40, 40)
    player_speed = 5

    # Объекты
    resources = []
    meteors = []
    bonuses = []

    for _ in range(5):
        resources.append(pygame.Rect(random.randint(20, 760), random.randint(-600, 0), 20, 20))

    for _ in range(4):
        meteors.append(pygame.Rect(random.randint(20, 760), random.randint(-600, 0), 35, 35))

    score = 0
    lives = 3
    game_over = False
    shield_until = 0
    next_bonus = pygame.time.get_ticks() + BONUS_INTERVAL

    while True:
        clock.tick(60)
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and game_over:
                if event.key == pygame.K_r:
                    score = 0
                    lives = 3
                    game_over = False
                    player.x = 380
                    player.y = 500
                    bonuses.clear()
                    shield_until = 0
                    next_bonus = now + BONUS_INTERVAL

        if not game_over:
            keys = pygame.key.get_pressed()

            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.x -= player_speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.x += player_speed
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                player.y -= player_speed
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                player.y += player_speed

            player.clamp_ip(screen.get_rect())

            # Ресурсы
            for item in resources:
                item.y += 3

                if item.y > HEIGHT:
                    item.x = random.randint(20, 760)
                    item.y = random.randint(-200, -20)

                if player.colliderect(item):
                    score += 10
                    item.x = random.randint(20, 760)
                    item.y = random.randint(-200, -20)

            # Появление бонусов
            if now >= next_bonus:
                bonuses.append(spawn_bonus())
                next_bonus = now + BONUS_INTERVAL

            # Движение и подбор бонусов
            for bonus in bonuses[:]:
                bonus["rect"].y += 3

                if bonus["rect"].y > HEIGHT:
                    bonuses.remove(bonus)
                elif player.colliderect(bonus["rect"]):
                    if bonus["kind"] == "shield":
                        shield_until = now + SHIELD_TIME
                    elif bonus["kind"] == "life":
                        lives = min(lives + 1, MAX_LIVES)
                    bonuses.remove(bonus)

            # Метеориты
            for meteor in meteors:
                meteor.y += 4

                if meteor.y > HEIGHT:
                    meteor.x = random.randint(20, 760)
                    meteor.y = random.randint(-300, -20)

                if player.colliderect(meteor):
                    # Если щит активен, удар поглощается и жизнь не тратится
                    if now >= shield_until:lives -= 1

                    meteor.x = random.randint(20, 760)
                    meteor.y = random.randint(-300, -20)

                    if lives <= 0:
                        game_over = True

        # Рисование
        screen.fill(BLACK)

        # Звезды
        for i in range(40):
            x = (i * 97) % WIDTH
            y = (i * 53 + pygame.time.get_ticks() // 30) % HEIGHT
            pygame.draw.circle(screen, WHITE, (x, y), 1)

        # Корабль
        pygame.draw.polygon(
            screen, BLUE,
            [(player.centerx, player.top),
             (player.left, player.bottom),
             (player.centerx, player.bottom - 10),
             (player.right, player.bottom)]
        )

        # Щит вокруг корабля
        if now < shield_until:
            pygame.draw.circle(screen, CYAN, player.center, 34, 3)

        # Ресурсы
        for item in resources:
            pygame.draw.circle(screen, YELLOW, item.center, 10)

        # Бонусы
        for bonus in bonuses:
            center = bonus["rect"].center
            if bonus["kind"] == "shield":
                pygame.draw.circle(screen, CYAN, center, 12, 3)
                pygame.draw.circle(screen, CYAN, center, 5)
            else:
                pygame.draw.circle(screen, GREEN, center, 12)
                pygame.draw.line(screen, BLACK, (center[0] - 6, center[1]), (center[0] + 6, center[1]), 3)
                pygame.draw.line(screen, BLACK, (center[0], center[1] - 6), (center[0], center[1] + 6), 3)

        # Метеориты
        for meteor in meteors:
            pygame.draw.circle(screen, GRAY, meteor.center, 18)

        # Счет и жизни
        screen.blit(font.render(f"Очки: {score}", True, WHITE), (20, 20))
        screen.blit(font.render(f"Жизни: {lives}", True, WHITE), (650, 20))

        if now < shield_until:
            seconds_left = (shield_until - now) // 1000 + 1
            screen.blit(font.render(f"Щит: {seconds_left} c", True, CYAN), (20, 55))

        if game_over:
            text = font.render("ИГРА ОКОНЧЕНА", True, RED)
            restart = font.render("Нажми R для перезапуска", True, WHITE)

            screen.blit(text, (270, 250))
            screen.blit(restart, (230, 300))

        pygame.display.flip()


if __name__ == "__main__":
    try:
        main()
    except pygame.error as e:
        print(f"Ошибка Pygame: {e}")
        pygame.quit()
        sys.exit(1)
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit(0)
    except Exception as e:
        print(f"Непредвиденная ошибка: {e}")
        pygame.quit()
        sys.exit(1)