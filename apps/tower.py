import wasp
import random

class TowerApp:
    NAME = 'Tower'

    def __init__(self):
        self.best = 0
        self.reset()

    def reset(self):
        self.blocks = [(60, 220, 120)]  # (x, y, width)
        self.score = 0
        self.cur_y = 204
        self.cur_w = 120
        self.cur_x = 0
        self.dir = 1
        self.speed = 4
        self.game_over = False

    def foreground(self):
        self._draw()
        wasp.system.request_event(wasp.EventMask.TOUCH)
        wasp.system.request_tick(50)

    def background(self):
        pass

    def touch(self, event):
        if self.game_over:
            self.reset()
            self._draw()
            return

        prev_x, _, prev_w = self.blocks[-1]
        
        # Вычисляем перекрытие блоков
        left = max(self.cur_x, prev_x)
        right = min(self.cur_x + self.cur_w, prev_x + prev_w)
        overlap = right - left

        if overlap <= 0:
            self.game_over = True
            self._draw_game_over()
            return

        # Успешная установка блока
        self.score += 1
        if self.score > self.best:
            self.best = self.score

        self.cur_w = overlap
        self.blocks.append((left, self.cur_y, overlap))

        # Сдвигаем башню вниз, если она поднялась высоко
        if len(self.blocks) > 10:
            self.blocks.pop(0)
            self.blocks = [(bx, by + 16, bw) for (bx, by, bw) in self.blocks]
        else:
            self.cur_y -= 16

        # Запускаем следующий блок
        self.cur_x = 0 if self.dir < 0 else 240 - self.cur_w
        self.dir = -self.dir
        self.speed = min(12, 4 + self.score // 4)
        self._draw()

    def tick(self, ticks):
        if self.game_over:
            return

        draw = wasp.watch.drawable
        # Стираем старую позицию движущегося блока
        draw.fill(0x0000, self.cur_x, self.cur_y, self.cur_w, 14)

        # Двигаем блок
        self.cur_x += self.dir * self.speed
        if self.cur_x <= 0:
            self.cur_x = 0
            self.dir = 1
        elif self.cur_x + self.cur_w >= 240:
            self.cur_x = 240 - self.cur_w
            self.dir = -1

        # Рисуем новую позицию
        draw.fill(0xFFE0, self.cur_x, self.cur_y, self.cur_w, 14)

    def _draw(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000)
        
        # Счёт
        draw.set_color(0xFFFF)
        draw.string('Score: {}'.format(self.score), 10, 8, width=120)
        draw.string('Best: {}'.format(self.best), 130, 8, width=100)

        # Отрисовка установленных блоков
        colors = (0x07E0, 0x07FF, 0xF81F, 0xFD20)
        for i, (bx, by, bw) in enumerate(self.blocks):
            draw.fill(colors[i % len(colors)], bx, by, bw, 14)

        # Отрисовка текущего блока
        if not self.game_over:
            draw.fill(0xFFE0, self.cur_x, self.cur_y, self.cur_w, 14)

    def _draw_game_over(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000)
        draw.set_color(0xF800)
        draw.string('GAME OVER', 0, 80, width=240)
        draw.set_color(0xFFFF)
        draw.string('Score: {}'.format(self.score), 0, 115, width=240)
        draw.string('Tap to restart', 0, 150, width=240)
