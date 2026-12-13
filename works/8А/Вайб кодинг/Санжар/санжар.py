import pygame
import random
import json
import os
import math

# ============================================================
# SUPER MARIO ULTIMATE — 50 уровней, магазин, боссы, мышь
# Управление: A/D или стрелки — движение, SPACE/W/UP — прыжок
# ESC во время игры — меню
# ============================================================

pygame.init()

WIDTH, HEIGHT = 1000, 650
FPS = 60
TILE = 40
GRAVITY = 0.65
SAVE_FILE = "save.json"

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SUPER MARIO ULTIMATE")
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 24, bold=True)
small_font = pygame.font.SysFont("arial", 18, bold=True)
big_font = pygame.font.SysFont("arial", 45, bold=True)

WHITE = (255, 255, 255)
BLACK = (15, 15, 20)
GOLD = (255, 215, 0)
RED = (220, 40, 40)
BLUE = (35, 90, 230)
GREEN = (40, 190, 60)

try:
    pygame.mixer.init()
    SOUND_ENABLED = True
except pygame.error:
    SOUND_ENABLED = False


def play_sound(name):
    if not SOUND_ENABLED:
        return

    path = os.path.join("sounds", name)

    if os.path.isfile(path):
        try:
            pygame.mixer.Sound(path).play()
        except pygame.error:
            pass


def play_music(name):
    if not SOUND_ENABLED:
        return

    path = os.path.join("sounds", name)

    if os.path.isfile(path):
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass


def load_save():
    data = {
        "coins": 0,
        "unlocked": 1,
        "skin": 0,
        "skins": [0],
        "record": 0,
        "shop_index": 0
    }

    if os.path.isfile(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)

            if isinstance(loaded, dict):
                data.update(loaded)

        except (OSError, ValueError, TypeError):
            pass

    try:
        data["coins"] = max(0, int(data["coins"]))
        data["unlocked"] = max(1, min(50, int(data["unlocked"])))
        data["record"] = max(0, int(data["record"]))
        data["skin"] = int(data["skin"])
        data["shop_index"] = int(data["shop_index"]) % 6

    except (ValueError, TypeError):
        data.update(
            coins=0,
            unlocked=1,
            record=0,
            skin=0,
            shop_index=0
        )

    if not isinstance(data.get("skins"), list):
        data["skins"] = [0]

    data["skins"] = sorted({
        i for i in data["skins"]
        if isinstance(i, int) and 0 <= i < 6
    } | {0})

    if data["skin"] not in data["skins"]:
        data["skin"] = 0

    return data


save = load_save()


def save_game():
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(save, f, ensure_ascii=False, indent=4)

    except OSError:
        print("Не удалось сохранить игру.")


SKINS = [
    ("Марио", RED, BLUE, 0),
    ("Луиджи", GREEN, BLUE, 5),
    ("Огненный", WHITE, RED, 10),
    ("Золотой", GOLD, (180, 120, 10), 20),
    ("Тёмный", (40, 40, 50), (100, 30, 150), 15),
    ("Ледяной", (100, 220, 255), BLUE, 25),
]


# ============================================================
# КНОПКИ
# ============================================================

BTN_PLAY = pygame.Rect(320, 250, 360, 60)
BTN_SHOP = pygame.Rect(320, 330, 360, 60)
BTN_EXIT = pygame.Rect(320, 410, 360, 60)

BTN_RESTART = pygame.Rect(300, 420, 180, 60)
BTN_MENU = pygame.Rect(520, 420, 180, 60)

SHOP_RECTS = [
    pygame.Rect(220, 115 + i * 65, 560, 55)
    for i in range(6)
]


# ============================================================
# ИНТЕРФЕЙС
# ============================================================

def draw_text(text, x, y, color=WHITE, center=False, used_font=None):
    image = (used_font or font).render(str(text), True, color)

    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(image, rect)


def draw_button(text, rect, mouse):
    hovered = rect.collidepoint(mouse)

    bg = (65, 100, 165) if hovered else (35, 60, 115)
    border = GOLD if hovered else WHITE

    pygame.draw.rect(
        screen,
        bg,
        rect,
        border_radius=12
    )

    pygame.draw.rect(
        screen,
        border,
        rect,
        3,
        border_radius=12
    )

    draw_text(
        text,
        rect.centerx,
        rect.centery,
        WHITE,
        True
    )


# ============================================================
# БЛОКИ
# ============================================================

class Block:

    def __init__(self, x, y, kind="ground"):
        self.rect = pygame.Rect(x, y, TILE, TILE)
        self.kind = kind

    def draw(self, camera):
        x = self.rect.x - camera
        y = self.rect.y

        if self.kind == "ground":

            pygame.draw.rect(
                screen,
                (125, 75, 30),
                (x, y, TILE, TILE)
            )

            pygame.draw.rect(
                screen,
                GREEN,
                (x, y, TILE, 9)
            )

        elif self.kind == "brick":

            pygame.draw.rect(
                screen,
                (190, 75, 35),
                (x, y, TILE, TILE)
            )

            pygame.draw.rect(
                screen,
                BLACK,
                (x, y, TILE, TILE),
                2
            )

        elif self.kind == "pipe":

            pygame.draw.rect(
                screen,
                GREEN,
                (x, y, TILE, TILE)
            )

            pygame.draw.rect(
                screen,
                WHITE,
                (x + 5, y, 7, TILE)
            )


# ============================================================
# МОНЕТЫ
# ============================================================

class Coin:

    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 22, 28)
        self.timer = random.random() * 10

    def draw(self, camera):
        self.timer += 0.15

        width = max(
            5,
            int(20 * abs(math.cos(self.timer)))
        )

        pygame.draw.ellipse(
            screen,
            GOLD,
            (
                self.rect.centerx - width // 2 - camera,
                self.rect.y,
                width,
                27
            )
        )


# ============================================================
# ВРАГИ И БОССЫ
# ============================================================

class Enemy:

    def __init__(self, x, y, boss=False):
        size = 65 if boss else 35

        self.rect = pygame.Rect(x, y, size, size)

        self.boss = boss
        self.hp = 5 if boss else 1

        self.speed = -2.5 if boss else -2

        self.left_limit = max(0, x - 180)
        self.right_limit = x + 180

    def update(self, blocks):
        old_x = self.rect.x

        self.rect.x += int(self.speed)

        if self.rect.left < self.left_limit:
            self.rect.left = self.left_limit
            self.speed = abs(self.speed)

        if self.rect.right > self.right_limit:
            self.rect.right = self.right_limit
            self.speed = -abs(self.speed)

        for block in blocks:
            if self.rect.colliderect(block.rect):
                self.rect.x = old_x
                self.speed *= -1
                break

    def draw(self, camera):
        color = RED if self.boss else (140, 70, 30)

        r = self.rect.move(-camera, 0)

        pygame.draw.ellipse(
            screen,
            color,
            r
        )

        if self.boss:

            pygame.draw.circle(
                screen,
                GOLD,
                (r.centerx - 12, r.y + 20),
                7
            )

            pygame.draw.circle(
                screen,
                GOLD,
                (r.centerx + 12, r.y + 20),
                7
            )

            bar = pygame.Rect(
                r.centerx - 40,
                r.y - 27,
                80,
                10
            )

            pygame.draw.rect(screen, BLACK, bar)

            pygame.draw.rect(
                screen,
                GREEN,
                (
                    bar.x,
                    bar.y,
                    int(bar.width * self.hp / 5),
                    bar.height
                )
            )


# ============================================================
# ФИНИШ
# ============================================================

class Goal:

    def __init__(self, x, ground_y):
        self.rect = pygame.Rect(
            x,
            ground_y - 125,
            30,
            125
        )

    def draw(self, camera):
        x = self.rect.x - camera

        pygame.draw.rect(
            screen,
            WHITE,
            (x, self.rect.y, 7, self.rect.height)
        )

        pygame.draw.polygon(
            screen,
            RED,
            [
                (x + 7, self.rect.y),
                (x + 70, self.rect.y + 20),
                (x + 7, self.rect.y + 40)
            ]
        )

        pygame.draw.circle(
            screen,
            GOLD,
            (x + 3, self.rect.y),
            8
        )


# ============================================================
# ИГРОК
# ============================================================

class Player:

    def __init__(self):
        self.rect = pygame.Rect(80, 300, 32, 40)

        self.vx = 0
        self.vy = 0

        self.grounded = False
        self.invulnerable = 0

    def update(self, blocks):
        keys = pygame.key.get_pressed()

        self.vx = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -5

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = 5

        # Горизонтальное движение
        self.rect.x += self.vx

        for block in blocks:
            if self.rect.colliderect(block.rect):

                if self.vx > 0:
                    self.rect.right = block.rect.left

                elif self.vx < 0:
                    self.rect.left = block.rect.right

        # Вертикальное движение
        self.vy = min(
            self.vy + GRAVITY,
            14
        )

        self.rect.y += int(self.vy)

        self.grounded = False

        for block in blocks:
            if self.rect.colliderect(block.rect):

                if self.vy > 0:
                    self.rect.bottom = block.rect.top
                    self.vy = 0
                    self.grounded = True

                elif self.vy < 0:
                    self.rect.top = block.rect.bottom
                    self.vy = 0

        if self.invulnerable > 0:
            self.invulnerable -= 1

    def jump(self):
        if self.grounded:
            self.vy = -14
            self.grounded = False
            play_sound("jump.wav")

    def draw(self, camera):
        if self.invulnerable and self.invulnerable % 8 < 4:
            return

        hat, suit, _, _ = SKINS[save["skin"]]

        x = self.rect.x - camera

        pygame.draw.rect(
            screen,
            suit,
            (x, self.rect.y + 15, 32, 25)
        )

        pygame.draw.rect(
            screen,
            hat,
            (x - 2, self.rect.y, 36, 17)
        )

        pygame.draw.circle(
            screen,
            (255, 190, 140),
            (x + 16, self.rect.y + 18),
            10
        )


# ============================================================
# СОЗДАНИЕ УРОВНЕЙ
# ============================================================

def create_level(number):
    blocks = []
    coins = []
    enemies = []

    length = 65 + number * 5
    ground_y = HEIGHT - TILE

    # Земля
    for x in range(length):
        blocks.append(Block(x * TILE, ground_y))
        blocks.append(Block(x * TILE, ground_y + TILE))

    # Платформы
    for x in range(8, length - 8, 8):
        y = random.choice([400, 350, 300, 440])

        for j in range(random.randint(2, 4)):
            blocks.append(
                Block((x + j) * TILE, y, "brick")
            )

        coins.append(
            Coin((x + 1) * TILE, y - 45)
        )

    # Трубы
    for x in range(15, length - 5, 20):
        blocks.append(
            Block(x * TILE, ground_y - TILE, "pipe")
        )

    # Монеты
    for x in range(5, length - 5, 5):
        coins.append(
            Coin(x * TILE, ground_y - 90)
        )

    # Босс каждые 10 уровней
    if number % 10 == 0:

        enemies.append(
            Enemy(
                (length - 8) * TILE,
                ground_y - 65,
                True
            )
        )

        goal = None

    else:

        for x in range(12, length - 8, 14):
            enemies.append(
                Enemy(
                    x * TILE,
                    ground_y - 35
                )
            )

        goal = Goal(
            (length - 5) * TILE,
            ground_y
        )

    return blocks, coins, enemies, length * TILE, goal


# ============================================================
# ГЛАВНЫЙ КЛАСС ИГРЫ
# ============================================================

class Game:

    def __init__(self):
        self.state = "MENU"

        self.level = 1
        self.score = 0
        self.lives = 3

        self.camera = 0

        self.load_level()

    def load_level(self):
        (
            self.blocks,
            self.coins,
            self.enemies,
            self.world_width,
            self.goal
        ) = create_level(self.level)

        self.player = Player()
        self.camera = 0

    def start(self):
        # Кнопка ИГРАТЬ только запускает игру.
        # Она не закрывает окно.
        self.level = 1
        self.score = 0
        self.lives = 3

        self.load_level()

        self.state = "PLAY"

    def next_level(self):
        self.level += 1

        if self.level > 50:
            self.state = "VICTORY"

            save["record"] = max(
                save["record"],
                self.score
            )

            save["unlocked"] = 50

            save_game()
            play_music("menu.ogg")
            return

        save["unlocked"] = max(
            save["unlocked"],
            self.level
        )

        save_game()

        self.load_level()

    def damage(self):
        if self.player.invulnerable > 0:
            return

        self.lives -= 1

        play_sound("death.wav")

        if self.lives <= 0:
            self.state = "GAMEOVER"

            save["record"] = max(
                save["record"],
                self.score
            )

            save_game()
            play_music("menu.ogg")

        else:
            self.load_level()

    def update(self):
        if self.state != "PLAY":
            return

        previous_bottom = self.player.rect.bottom

        self.player.update(self.blocks)

        # Границы мира
        self.player.rect.left = max(
            0,
            self.player.rect.left
        )

        self.player.rect.right = min(
            self.world_width,
            self.player.rect.right
        )

        # Враги и боссы
        for enemy in self.enemies[:]:

            enemy.update(self.blocks)

            if self.player.rect.colliderect(enemy.rect):

                stomp = (
                    self.player.vy > 0
                    and previous_bottom <= enemy.rect.top + 15
                )

                if stomp:
                    self.player.vy = -10

                    if enemy.boss:
                        enemy.hp -= 1

                        play_sound("jump.wav")

                        if enemy.hp <= 0:
                            self.enemies.remove(enemy)
                            self.score += 5000
                            self.next_level()
                            return

                    else:
                        self.enemies.remove(enemy)
                        self.score += 200

                        play_sound("jump.wav")

                elif self.player.invulnerable <= 0:
                    self.damage()

                    if self.state != "PLAY":
                        return

        # Сбор монет
        for coin in self.coins[:]:

            if self.player.rect.colliderect(coin.rect):
                self.coins.remove(coin)

                self.score += 100
                save["coins"] += 1

                play_sound("coin.wav")
                save_game()

        # Падение
        if self.player.rect.top > HEIGHT:
            self.damage()

            if self.state != "PLAY":
                return

        # Финиш обычных уровней
        if self.goal and self.player.rect.colliderect(self.goal.rect):
            self.score += 1000
            self.next_level()
            return

        # Камера
        target = self.player.rect.centerx - WIDTH // 3

        self.camera = max(
            0,
            min(target, self.world_width - WIDTH)
        )

    def draw_background(self):
        screen.fill((95, 165, 250))

        for x in range(0, WIDTH + 100, 200):

            pygame.draw.circle(
                screen,
                WHITE,
                (x, 100),
                25
            )

            pygame.draw.circle(
                screen,
                WHITE,
                (x + 25, 95),
                30
            )

    def draw(self):
        self.draw_background()

        mouse = pygame.mouse.get_pos()

        # Главное меню
        if self.state == "MENU":

            draw_text(
                "SUPER MARIO ULTIMATE",
                500,
                145,
                GOLD,
                True,
                big_font
            )

            draw_button("ИГРАТЬ", BTN_PLAY, mouse)
            draw_button("МАГАЗИН", BTN_SHOP, mouse)
            draw_button("ВЫХОД", BTN_EXIT, mouse)

            draw_text(
                f"Монеты: {save['coins']}",
                20,
                20,
                GOLD
            )

            draw_text(
                f"Открыто уровней: {save['unlocked']}/50",
                20,
                55
            )

            draw_text(
                f"Рекорд: {save['record']}",
                20,
                90,
                GOLD
            )

        # Магазин
        elif self.state == "SHOP":

            draw_text(
                "МАГАЗИН",
                500,
                55,
                GOLD,
                True,
                big_font
            )

            draw_text(
                f"Монеты: {save['coins']}",
                20,
                20,
                GOLD
            )

            for i, skin in enumerate(SKINS):

                rect = SHOP_RECTS[i]

                draw_button(
                    f"{i + 1}. {skin[0]} - {skin[3]} монет",
                    rect,
                    mouse
                )

                selected = i == save["skin"]
                owned = i in save["skins"]

                color = (
                    GOLD if selected
                    else GREEN if owned
                    else WHITE
                )

                pygame.draw.rect(
                    screen,
                    color,
                    rect,
                    2,
                    border_radius=12
                )

                status = (
                    "ВЫБРАН" if selected
                    else "КУПЛЕН" if owned
                    else "КУПИТЬ"
                )

                draw_text(
                    status,
                    790,
                    130 + i * 65,
                    color,
                    False,
                    small_font
                )

            draw_text(
                "ESC — НАЗАД",
                500,
                555,
                WHITE,
                True
            )

            draw_text(
                "UP / DOWN — ВЫБОР | ENTER — КУПИТЬ",
                500,
                590,
                WHITE,
                True,
                small_font
            )

        # Игра
        elif self.state == "PLAY":

            for block in self.blocks:
                if -TILE <= block.rect.x - self.camera <= WIDTH:
                    block.draw(self.camera)

            for coin in self.coins:
                coin.draw(self.camera)

            for enemy in self.enemies:
                enemy.draw(self.camera)

            if self.goal:
                self.goal.draw(self.camera)

            self.player.draw(self.camera)

            pygame.draw.rect(
                screen,
                (20, 40, 80),
                (0, 0, WIDTH, 45)
            )

            hud = (
                f"УРОВЕНЬ: {self.level}/50    "
                f"ОЧКИ: {self.score}    "
                f"ЖИЗНИ: {self.lives}    "
                f"МОНЕТЫ: {save['coins']}"
            )

            draw_text(
                hud,
                15,
                10,
                WHITE,
                False,
                small_font
            )

            if self.level % 10 == 0:
                draw_text(
                    "БОСС! ПРЫГАЙ НА ЕГО ГОЛОВУ!",
                    500,
                    75,
                    GOLD,
                    True
                )

            else:
                draw_text(
                    "Найди финишный флаг!",
                    500,
                    75,
                    WHITE,
                    True,
                    small_font
                )

        # Поражение или победа
        elif self.state in ("GAMEOVER", "VICTORY"):

            title = (
                "ПОРАЖЕНИЕ!"
                if self.state == "GAMEOVER"
                else "ПОБЕДА! ВСЕ 50 УРОВНЕЙ!"
            )

            draw_text(
                title,
                500,
                220,
                GOLD,
                True,
                big_font
            )

            draw_text(
                f"Очки: {self.score}",
                500,
                300,
                WHITE,
                True
            )

            draw_text(
                f"Рекорд: {save['record']}",
                500,
                340,
                GOLD,
                True
            )

            draw_button(
                "ЗАНОВО",
                BTN_RESTART,
                mouse
            )

            draw_button(
                "В МЕНЮ",
                BTN_MENU,
                mouse
            )

        pygame.display.flip()


# ============================================================
# МАГАЗИН
# ============================================================

def buy_skin(index):
    if not 0 <= index < len(SKINS):
        return

    price = SKINS[index][3]

    if index in save["skins"]:
        save["skin"] = index

    elif save["coins"] >= price:
        save["coins"] -= price
        save["skins"].append(index)
        save["skin"] = index

    save_game()


# ============================================================
# ОБРАБОТКА КЛИКА МЫШИ
# ============================================================

def handle_mouse_click(game, position):

    if game.state == "MENU":

        # ИГРАТЬ — запускает игру
        if BTN_PLAY.collidepoint(position):
            game.start()
            play_music("game.ogg")
            return

        # МАГАЗИН — открывает магазин
        if BTN_SHOP.collidepoint(position):
            game.state = "SHOP"
            return

        # ВЫХОД — закрывает игру
        if BTN_EXIT.collidepoint(position):
            return "QUIT"

    elif game.state == "SHOP":

        for i, rect in enumerate(SHOP_RECTS):

            if rect.collidepoint(position):
                save["shop_index"] = i
                buy_skin(i)
                return

    elif game.state in ("GAMEOVER", "VICTORY"):

        if BTN_RESTART.collidepoint(position):
            game.start()
            play_music("game.ogg")
            return

        if BTN_MENU.collidepoint(position):
            game.state = "MENU"
            play_music("menu.ogg")
            return

    return None


# ============================================================
# ОБРАБОТКА КЛАВИАТУРЫ
# ============================================================

def handle_key(game, key):

    if game.state == "MENU":

        if key in (pygame.K_RETURN, pygame.K_SPACE):
            game.start()
            play_music("game.ogg")

        elif key == pygame.K_s:
            game.state = "SHOP"

        elif key == pygame.K_ESCAPE:
            return "QUIT"

    elif game.state == "SHOP":

        if key == pygame.K_ESCAPE:
            game.state = "MENU"

        elif key == pygame.K_UP:
            save["shop_index"] = (
                save["shop_index"] - 1
            ) % len(SKINS)

        elif key == pygame.K_DOWN:
            save["shop_index"] = (
                save["shop_index"] + 1
            ) % len(SKINS)

        elif key == pygame.K_RETURN:
            buy_skin(save["shop_index"])

    elif game.state == "PLAY":

        if key in (
            pygame.K_SPACE,
            pygame.K_UP,
            pygame.K_w
        ):
            game.player.jump()

        elif key == pygame.K_ESCAPE:
            game.state = "MENU"
            play_music("menu.ogg")

    elif game.state in ("GAMEOVER", "VICTORY"):

        if key == pygame.K_r:
            game.start()
            play_music("game.ogg")

        elif key == pygame.K_ESCAPE:
            game.state = "MENU"
            play_music("menu.ogg")

    return None


# ============================================================
# ЗАПУСК ИГРЫ
# ============================================================

def main():

    game = Game()

    play_music("menu.ogg")

    running = True

    while running:

        clock.tick(FPS)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                break

            # Обработка мыши
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                result = handle_mouse_click(
                    game,
                    event.pos
                )

                if result == "QUIT":
                    running = False
                    break

            # Обработка клавиатуры
            if event.type == pygame.KEYDOWN:

                result = handle_key(
                    game,
                    event.key
                )

                if result == "QUIT":
                    running = False
                    break

        if not running:
            break

        game.update()
        game.draw()

    save_game()

    if SOUND_ENABLED:
        pygame.mixer.stop()

    pygame.quit()


if __name__ == "__main__":
    main()