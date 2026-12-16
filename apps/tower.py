import wasp

class TowerApp:
    NAME = 'Tower'

    # (Название, стартовая скорость, шаг ускорения в блоках, макс. скорость, цвет кнопки)
    MODES = (
        ('Practice', 4, 0, 4, 0x07FF),
        ('Easy',     4, 7, 9, 0x07E0),
        ('Normal',   4, 4, 12, 0xFFE0),
        ('Hard',     6, 2, 16, 0xF800),
    )

    def __init__(self):
        self.best = [0, 0, 0, 0]
        self.state = 'MENU'
        self.mode_idx = 2

    def foreground(self):
        self.state = 'MENU'
        self._draw_menu()
        wasp.system.request_event(wasp.EventMask.TOUCH)
        wasp.system.request_tick(50)

    def background(self):
        pass

    def start_game(self, idx):
        self.mode_idx = idx
        _, start_spd, step, max_spd, _ = self.MODES[idx]
        self.start_speed = start_spd
        self.accel_step = step
        self.max_speed = max_spd

        self.blocks = [(60, 220, 120)]
        self.score = 0
        self.cur_y = 204
        self.cur_w = 120
        self.cur_x = 0
        self.dir = 1
        self.speed = self.start_speed
        self.state = 'PLAY'
        self._draw_game()

    def touch(self, event):
        x, y = event[1], event[2]

        if self.state == 'MENU':
            # Определяем нажатую кнопку сложности по координате Y
            if 44 <= y < 90:
                self.start_game(0)
            elif 92 <= y < 138:
                self.start_game(1)
            elif 140 <= y < 186:
                self.start_game(2)
            elif 188 <= y < 234:
                self.start_game(3)
            return

        if self.state == 'OVER':
            self.state = 'MENU'
            self._draw_menu()
            return

        # Логика игры (state == 'PLAY')
        prev_x, _, prev_w = self.blocks[-1]
        left = max(self.cur_x, prev_x)
        right = min(self.cur_x + self.cur_w, prev_x + prev_w)
        overlap = right - left

        if overlap <= 0:
            self.state = 'OVER'
            self._draw_game_over()
            return

        self.score += 1
        if self.score > self.best[self.mode_idx]:
            self.best[self.mode_idx] = self.score

        self.cur_w = overlap
        self.blocks.append((left, self.cur_y, overlap))

        if len(self.blocks) > 10:
            self.blocks.pop(0)
            self.blocks = [(bx, by + 16, bw) for (bx, by, bw) in self.blocks]
        else:
            self.cur_y -= 16

        self.cur_x = 0 if self.dir < 0 else 240 - self.cur_w
        self.dir = -self.dir

        # Расчёт ускорения в зависимости от сложности
        if self.accel_step > 0:
            self.speed = min(self.max_speed, self.start_speed + self.score // self.accel_step)

        self._draw_game()

    def tick(self, ticks):
        if self.state != 'PLAY':
            return

        draw = wasp.watch.drawable
        draw.fill(0x0000, self.cur_x, self.cur_y, self.cur_w, 14)

        self.cur_x += self.dir * self.speed
        if self.cur_x <= 0:
            self.cur_x = 0
            self.dir = 1
        elif self.cur_x + self.cur_w >= 240:
            self.cur_x = 240 - self.cur_w
            self.dir = -1

        draw.fill(0xFFE0, self.cur_x, self.cur_y, self.cur_w, 14)

    def _draw_menu(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000)
        draw.set_color(0xFFFF)
        draw.string('DIFFICULTY', 0, 10, width=240)

        for i, (name, _, _, _, color) in enumerate(self.MODES):
            y = 44 + i * 48
            draw.fill(0x2104, 20, y, 200, 42)
            draw.set_color(color)
            draw.string(name, 20, y + 10, width=200)

    def _draw_game(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000)

        draw.set_color(0xFFFF)
        draw.string('Score: {}'.format(self.score), 10, 8, width=115)
        draw.string('Best: {}'.format(self.best[self.mode_idx]), 125, 8, width=105)

        colors = (0x07E0, 0x07FF, 0xF81F, 0xFD20)
        for i, (bx, by, bw) in enumerate(self.blocks):
            draw.fill(colors[i % len(colors)], bx, by, bw, 14)

        draw.fill(0xFFE0, self.cur_x, self.cur_y, self.cur_w, 14)

    def _draw_game_over(self):
        draw = wasp.watch.drawable
        draw.fill(0x0000)
        draw.set_color(0xF800)
        draw.string('GAME OVER', 0, 65, width=240)
        draw.set_color(0xFFFF)
        draw.string('Mode: {}'.format(self.MODES[self.mode_idx][0]), 0, 100, width=240)
        draw.string('Score: {}'.format(self.score), 0, 130, width=240)
        draw.string('Best: {}'.format(self.best[self.mode_idx]), 0, 160, width=240)
        draw.string('Tap for menu', 0, 195, width=240)
