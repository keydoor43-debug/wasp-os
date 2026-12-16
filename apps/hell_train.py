import wasp
import gc
from micropython import const

# Цвета RGB565
C_BG = const(0x1000)       # Темно-бордовый фон Ада
C_RAIL = const(0x4208)     # Серые рельсы
C_TRAIN = const(0x07FF)    # Неоновый циан (поезд)
C_CABIN = const(0xFFFF)    # Белая кабина
C_LAVA = const(0xF800)     # Ярко-красный (лавовый барьер)
C_SPIKE = const(0xFD20)    # Оранжевый (адские шипы)
C_SOUL = const(0x07E0)     # Зеленый (кристалл/душа)
C_TEXT = const(0xFFE0)     # Желтый текст

# Позиции 3 путей по оси X
LANES = (45, 110, 175)

# RLE-иконка 96x64 (2-bit) для лаунчера Wasp-OS
ICON = (
    b'\x02\x60\x40'
    b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff'
    b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff'
    b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff'
    b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff'
    b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff'
    b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff'
)

class HellTrainApp:
    NAME = 'HellTrain'
    ICON = ICON

    def __init__(self):
        self.mode = 0          # 0: NORMAL, 1: TURBO, 2: HELL
        self.modes = ('NORMAL', 'TURBO', 'HELL')
        self.state = 0         # 0: Меню, 1: Игра, 2: Конец игры
        self.lane = 1
        self.prev_lane = 1
        self.speed = 6
        self.score = 0
        self.high_score = 0
        # Пул из 4 объектов: [активен, полоса, y, тип]
        self.objs = [
            [0, 0, -40, 1],
            [0, 0, -40, 1],
            [0, 0, -40, 1],
            [0, 0, -40, 1]
        ]
        self.seed = 12345
        self.tick_cnt = 0

    def rand(self, max_val):
        self.seed = (self.seed * 1103515245 + 12345) & 0x7FFFFFFF
        return (self.seed >> 16) % max_val

    def foreground(self):
        gc.collect()
        self.draw_menu()
        wasp.system.request_event(
            wasp.EventMask.TOUCH |
            wasp.EventMask.SWIPE_LEFTRIGHT |
            wasp.EventMask.SWIPE_UPDOWN
        )
        wasp.system.request_tick(50) # ~20 FPS

    def background(self):
        gc.collect()

    def draw_menu(self):
        self.state = 0
        draw = wasp.watch.drawable
        draw.fill(C_BG)
        draw.set_color(C_LAVA)
        draw.string('HELL TRAIN', 0, 35, width=240)
        draw.set_color(C_TEXT)
        draw.string('MODE: ' + self.modes[self.mode], 0, 90, width=240)
        draw.set_color(C_CABIN)
        draw.string('TAP: MODE', 0, 140, width=240)
        draw.string('SWIPE UP: PLAY', 0, 170, width=240)
        if self.high_score > 0:
            draw.set_color(C_SOUL)
            draw.string('BEST: ' + str(self.high_score), 0, 205, width=240)

    def start_game(self):
        gc.collect()
        self.state = 1
        self.lane = 1
        self.prev_lane = 1
        self.score = 0
        self.tick_cnt = 0

        if self.mode == 0:
            self.speed = 6
        elif self.mode == 1:
            self.speed = 10
        else:
            self.speed = 12

        for o in self.objs:
            o[0] = 0
            o[2] = -40

        draw = wasp.watch.drawable
        draw.fill(C_BG)
        for x in LANES:
            draw.fill(C_RAIL, x + 4, 25, 2, 215)
            draw.fill(C_RAIL, x + 14, 25, 2, 215)

        self.draw_hud()
        self.draw_train(force=True)

    def draw_hud(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000, 0, 0, 240, 24)
        draw.set_color(C_TEXT)
        draw.string('S:' + str(self.score), 5, 4)
        draw.set_color(C_SPIKE)
        draw.string('SPD:' + str(self.speed * 20), 130, 4)

    def draw_train(self, force=False):
        draw = wasp.watch.drawable
        if force or self.lane != self.prev_lane:
            ox = LANES[self.prev_lane]
            draw.fill(C_BG, ox, 180, 20, 52)
            draw.fill(C_RAIL, ox + 4, 180, 2, 52)
            draw.fill(C_RAIL, ox + 14, 180, 2, 52)
            self.prev_lane = self.lane

        nx = LANES[self.lane]
        draw.fill(C_TRAIN, nx + 2, 182, 16, 44)
        draw.fill(C_CABIN, nx + 4, 186, 12, 8)
        flame = C_LAVA if (self.tick_cnt & 1) else C_TEXT
        draw.fill(flame, nx + 6, 226, 8, 5)

    def spawn_object(self):
        for o in self.objs:
            if o[0] == 0:
                o[0] = 1
                o[1] = self.rand(3)
                o[2] = 25
                chance = 4 if self.mode == 2 else 3
                o[3] = 2 if self.rand(chance) == 0 else 1
                break

    def game_over(self):
        self.state = 2
        if self.score > self.high_score:
            self.high_score = self.score
        draw = wasp.watch.drawable
        draw.fill(C_LAVA, 20, 70, 200, 100)
        draw.fill(0x0000, 24, 74, 192, 92)
        draw.set_color(C_LAVA)
        draw.string('CRASHED!', 0, 85, width=240)
        draw.set_color(C_CABIN)
        draw.string('SCORE: ' + str(self.score), 0, 115, width=240)
        draw.set_color(C_TEXT)
        draw.string('TAP TO MENU', 0, 142, width=240)
        gc.collect()

    def tick(self, ticks):
        if self.state != 1:
            return

        self.tick_cnt += 1
        draw = wasp.watch.drawable

        spawn_rate = 16 - (self.speed // 2)
        if spawn_rate < 6:
            spawn_rate = 6
        if self.tick_cnt % spawn_rate == 0:
            self.spawn_object()

        for o in self.objs:
            if o[0] == 1:
                ox = LANES[o[1]]
                oy = o[2]
                draw.fill(C_BG, ox, oy, 20, 20)
                draw.fill(C_RAIL, ox + 4, oy, 2, 20)
                draw.fill(C_RAIL, ox + 14, oy, 2, 20)

                oy += self.speed
                o[2] = oy

                if o[1] == self.lane and (oy + 18 >= 182) and (oy <= 226):
                    if o[3] == 1:
                        self.game_over()
                        return
                    else:
                        self.score += 10
                        o[0] = 0
                        self.draw_hud()
                        self.draw_train(force=True)
                        continue

                if oy > 220:
                    o[0] = 0
                    self.score += 1
                    if self.score % 5 == 0:
                        self.draw_hud()
                    if self.score % 25 == 0 and self.speed < 18:
                        self.speed += 1
                else:
                    if o[3] == 1:
                        draw.fill(C_LAVA, ox + 1, oy + 2, 18, 16)
                        draw.fill(C_SPIKE, ox + 5, oy + 6, 10, 8)
                    else:
                        draw.fill(C_SOUL, ox + 4, oy + 4, 12, 12)

        self.draw_train()

    def touch(self, event):
        if self.state == 0:
            self.mode = (self.mode + 1) % 3
            self.draw_menu()
        elif self.state == 2:
            self.draw_menu()

    def swipe(self, event):
        ev = event[0]
        if self.state == 0:
            if ev == wasp.EventType.UP:
                self.start_game()
        elif self.state == 1:
            if ev == wasp.EventType.LEFT and self.lane > 0:
                self.lane -= 1
                self.draw_train()
            elif ev == wasp.EventType.RIGHT and self.lane < 2:
                self.lane += 1
                self.draw_train()
            elif ev == wasp.EventType.UP and self.speed < 18:
                self.speed += 2
                self.draw_hud()
            elif ev == wasp.EventType.DOWN and self.mode != 2 and self.speed > 5:
                self.speed -= 2
                self.draw_hud()
