# Tower (Stack) for wasp-os (Colmi P8, 240x240)
# Tap anywhere to drop the moving block onto the tower.
# Overhang is cut off. Land almost exactly (perfect) = bonus and no cut.
# Miss completely = game over. Tap after game over = restart.
import wasp
import fonts

# Paste the output of  tools/png2rle.py tower_icon.png  here, replacing
# the line below, e.g.:  icon = (b'...' b'...')
icon = None


def _find_icon():
    if icon:
        return icon
    # Fallback: borrow the icon of any app that is already installed,
    # because the launcher crashes if an app has no icon.
    try:
        apps = list(wasp.system.applications)
        for want in ('Snake', '2048', 'Puzzle', 'Life', 'Four', 'Calc',
                     'Timer', 'Stopwatch', 'Alarm', 'Torch', 'Heart'):
            for app in apps:
                name = str(getattr(app, 'NAME', ''))
                if name.startswith(want) and getattr(app, 'ICON', None):
                    return app.ICON
        # otherwise the last registered app that has an icon
        for app in reversed(apps):
            ic = getattr(app, 'ICON', None)
            if ic:
                return ic
    except Exception:
        pass
    for mod, cls in (('apps.snake', 'SnakeGameApp'),
                     ('apps.calc', 'CalculatorApp'),
                     ('apps.stopwatch', 'StopwatchApp'),
                     ('apps.timer', 'TimerApp')):
        try:
            m = __import__(mod)
            for part in mod.split('.')[1:]:
                m = getattr(m, part)
            ic = getattr(getattr(m, cls), 'ICON', None)
            if ic:
                return ic
        except Exception:
            pass
    return None

SW = 240
BH = 16             # block height
MAXROWS = 11        # rows of tower shown on screen
BOTTOM = 240
COLORS = (0xF800, 0xFD20, 0xFFE0, 0x07E0, 0x07FF, 0x001F, 0xF81F)


class TowerApp():
    NAME = 'Tower'
    ICON = None

    def __init__(self):
        self.ICON = _find_icon()
        self.best = 0
        self._reset()

    def _reset(self):
        self.tower = [(70, 100, 0)]     # (x, width, colour index)
        self.score = 0
        self.count = 1                  # total blocks placed
        self.x = 0
        self.w = 100
        self.dir = 1
        self.over = False
        self.msg = ''

    def _speed(self):
        s = 4 + self.score // 4
        return s if s < 14 else 14

    def _row_y(self, i):
        return BOTTOM - BH * (i + 1)

    # ---------- drawing ----------
    def _draw_all(self):
        draw = wasp.watch.drawable
        draw.fill()
        shown = self.tower[-MAXROWS:]
        for i, (x, w, c) in enumerate(shown):
            draw.fill(COLORS[c % 7], x, self._row_y(i), w, BH - 1)
        self._draw_score()
        if self.over:
            self._draw_over()
        else:
            self._draw_moving(True)

    def _draw_score(self):
        draw = wasp.watch.drawable
        draw.set_font(fonts.sans24)
        draw.set_color(0xFFFF)
        draw.fill(0, 0, 0, SW, 40)
        draw.string(str(self.score), 0, 6, SW)

    def _moving_y(self):
        return self._row_y(min(len(self.tower), MAXROWS))

    def _draw_moving(self, first=False):
        draw = wasp.watch.drawable
        y = self._moving_y()
        draw.fill(0, 0, y, SW, BH)
        draw.fill(COLORS[self.count % 7], self.x, y, self.w, BH - 1)

    def _draw_over(self):
        draw = wasp.watch.drawable
        draw.set_font(fonts.sans24)
        draw.set_color(0xF800)
        draw.string('GAME OVER', 0, 70, SW)
        draw.set_color(0xFFFF)
        draw.string('Best: ' + str(self.best), 0, 100, SW)
        draw.string('Tap to retry', 0, 130, SW)

    # ---------- wasp-os callbacks ----------
    def foreground(self):
        self._draw_all()
        wasp.system.request_event(wasp.EventMask.TOUCH)
        wasp.system.request_tick(40)

    def background(self):
        pass

    def sleep(self):
        return True

    def wake(self):
        self._draw_all()

    def tick(self, ticks):
        if self.over:
            return
        self.x += self.dir * self._speed()
        if self.x < 0:
            self.x = 0
            self.dir = 1
        elif self.x + self.w > SW:
            self.x = SW - self.w
            self.dir = -1
        self._draw_moving()

    def touch(self, event):
        if self.over:
            self._reset()
            self._draw_all()
            return
        tx, tw, tc = self.tower[-1]
        lo = max(self.x, tx)
        hi = min(self.x + self.w, tx + tw)
        if hi - lo <= 0:
            self.over = True
            if self.score > self.best:
                self.best = self.score
            self._draw_all()
            return
        if abs(self.x - tx) <= 4:
            nx = tx
            nw = tw
            self.score += 2
        else:
            nx = lo
            nw = hi - lo
            self.score += 1
        self.tower.append((nx, nw, self.count % 7))
        if len(self.tower) > MAXROWS + 1:
            self.tower.pop(0)
        self.count += 1
        self.w = nw
        self.x = 0 if self.dir > 0 else SW - nw
        self._draw_all()
