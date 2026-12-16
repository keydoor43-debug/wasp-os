import wasp
import random

class DodgeApp:
    NAME = 'Dodge'
    ICON = None

    # 3 полосы движения (координаты X центров)
    LANES = (44, 120, 196)

    def __init__(self):
        self.best = 0
        self.reset()

    def reset(self):
        self.lane = 1          # Текущая полоса игрока (0, 1, 2)
        self.prev_lane = 1
        self.score = 0
        self.speed = 6
        self.spawn_timer = 0
        # Список объектов: [lane, y, is_bonus, prev_y]
        self.items = []
        self.game_over = False

    def foreground(self):
        self.reset()
        self._draw_full()
        wasp.system.request_event(wasp.EventMask.TOUCH)
        wasp.system.request_tick(50)

    def background(self):
        pass

    def touch(self, event):
        if self.game_over:
            self.reset()
            self._draw_full()
            return

        x = event[1]
        self.prev_lane = self.lane
        if x < 120 and self.lane > 0:
            self.lane -= 1
        elif x >= 120 and self.lane < 2:
            self.lane += 1

        if self.prev_lane != self.lane:
            self._draw_player(True)

    def tick(self, ticks):
        if self.game_over:
            return

        draw = wasp.watch.drawable

        # Спавн новых метеоритов и бонусов
        self.spawn_timer += 1
        spawn_rate = max(11, 22 - self.score // 15)
        if self.spawn_timer >= spawn_rate:
            self.spawn_timer = 0
            lane = random.getrandbits(2) % 3
            is_bonus = (random.getrandbits(3) == 0)  # ~12% шанс на золотой кристалл
            self.items.append([lane, 28, is_bonus, 28])

        score_changed = False
        new_items = []

        for item in self.items:
            lane, y, is_bonus, prev_y = item
            cx = self.LANES[lane]

            # Стираем старую позицию объекта
            draw.fill(0x0000, cx - 16, prev_y - 16, 32, 32)

            y += self.speed

            # Проверка столкновения с игроком (игрок на y = 205)
            if lane == self.lane and 180 <= y <= 224:
                if is_bonus:
                    self.score += 5
                    score_changed = True
                    continue
                else:
                    self.game_over = True
                    if self.score > self.best:
                        self.best = self.score
                    self._draw_game_over()
                    return

            # Если объект улетел за нижний край
            if y > 245:
                if not is_bonus:
                    self.score += 1
                    score_changed = True
                continue

            # Рисуем объект на новой позиции
            if is_bonus:
                # Золотой кристалл
                draw.fill(0xFFE0, cx - 10, y - 10, 20, 20)
                draw.fill(0xFFFF, cx - 4, y - 4, 8, 8)
            else:
                # Красный метеорит
                draw.fill(0xF800, cx - 15, y - 15, 30, 30)
                draw.fill(0xFD20, cx - 9, y - 9, 12, 12)

            item[1] = y
            item[3] = y
            new_items.append(item)

        self.items = new_items

        if score_changed:
            if self.score > self.best:
                self.best = self.score
            self.speed = min(14, 6 + self.score // 12)
            self._draw_hud()

        self._draw_player(False)

    def _draw_player(self, clear_prev):
        draw = wasp.watch.drawable
        if clear_prev:
            px = self.LANES[self.prev_lane]
            draw.fill(0x0000, px - 16, 188, 32, 32)

        cx = self.LANES[self.lane]
        # Космический корабль (голубой корпус + белая кабина)
        draw.fill(0x07FF, cx - 14, 198, 28, 18)
        draw.fill(0x07FF, cx - 6, 190, 12, 8)
        draw.fill(0xFFFF, cx - 4, 196, 8, 8)

    def _draw_hud(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000, 0, 0, 240, 26)
        draw.set_color(0xFFFF)
        draw.string('Score: {}'.format(self.score), 8, 4, width=115)
        draw.string('Best: {}'.format(self.best), 125, 4, width=105)

    def _draw_full(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000)
        # Едва заметные разделители полос
        draw.fill(0x2104, 82, 28, 1, 212)
        draw.fill(0x2104, 158, 28, 1, 212)
        self._draw_hud()
        self._draw_player(False)

    def _draw_game_over(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000)
        draw.set_color(0xF800)
        draw.string('CRASH!', 0, 70, width=240)
        draw.set_color(0xFFFF)
        draw.string('Score: {}'.format(self.score), 0, 110, width=240)
        draw.string('Best: {}'.format(self.best), 0, 140, width=240)
        draw.string('Tap to play', 0, 180, width=240)
