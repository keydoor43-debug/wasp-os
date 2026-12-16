import math
import wasp
import fonts.sans24 as sans24

DAYS = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')

C_BG = 0x0000
C_PEACH = 0xFDD6
C_WHITE = 0xFFFF

class PixelAnalogApp:
    NAME = 'PixelAnalog'

    def __init__(self):
        self._sec = -1

    def foreground(self):
        self._sec = -1
        self._draw(True)
        wasp.system.request_tick(1000)

    def background(self):
        pass

    def sleep(self):
        return True

    def wake(self):
        self._sec = -1
        self._draw(True)

    def tick(self, ticks):
        self._draw(False)

    def _line(self, draw, x0, y0, x1, y1, color, thick=1):
        if thick <= 1:
            draw.line(x0, y0, x1, y1, color)
            return
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy))
        if steps == 0:
            return
        r = thick // 2
        for i in range(0, steps + 1, 2):
            px = x0 + (dx * i) // steps
            py = y0 + (dy * i) // steps
            draw.fill(color, px - r, py - r, thick, thick)

    def _draw_capsule_hand(self, draw, angle, length, width, color):
        sin_a = math.sin(angle)
        cos_a = -math.cos(angle)
        px = -cos_a * (width // 2)
        py = -sin_a * (width // 2)

        ex = int(120 + sin_a * length)
        ey = int(120 + cos_a * length)

        draw.line(int(120 + px), int(120 + py), int(ex + px), int(ey + py), color)
        draw.line(int(120 - px), int(120 - py), int(ex - px), int(ey - py), color)
        draw.line(int(ex + px), int(ey + py), int(ex - px), int(ey - py), color)
        draw.line(int(120 + px), int(120 + py), int(120 - px), int(120 - py), color)

    def _draw_ticks(self, draw):
        for i in range(12):
            ang = i * math.pi / 6
            sin_a = math.sin(ang)
            cos_a = -math.cos(ang)
            x0 = int(120 + sin_a * 94)
            y0 = int(120 + cos_a * 94)
            x1 = int(120 + sin_a * 106)
            y1 = int(120 + cos_a * 106)
            self._line(draw, x0, y0, x1, y1, C_PEACH, 2)

    def _draw(self, redraw):
        now = wasp.watch.rtc.get_localtime()
        if not redraw and now[5] == self._sec:
            return
        self._sec = now[5]

        draw = wasp.watch.drawable
        if redraw:
            draw.fill(C_BG)
            self._draw_ticks(draw)
        else:
            draw.fill(C_BG, 30, 30, 180, 180)
            self._draw_ticks(draw)

        draw.set_font(sans24)
        day_str = DAYS[now[6]]
        num_str = str(now[2])
        draw.set_color(C_PEACH)
        draw.string(day_str, 72, 56, width=54)
        draw.set_color(C_WHITE)
        draw.string(num_str, 128, 56, width=40)

        sec_ang = now[5] * math.pi / 30
        min_ang = (now[4] + now[5] / 60.0) * math.pi / 30
        hr_ang = ((now[3] % 12) + now[4] / 60.0) * math.pi / 6

        self._draw_capsule_hand(draw, hr_ang, 58, 12, C_PEACH)

        mx = int(120 + math.sin(min_ang) * 86)
        my = int(120 - math.cos(min_ang) * 86)
        self._line(draw, 120, 120, mx, my, C_WHITE, 5)

        sx = int(120 + math.sin(sec_ang) * 92)
        sy = int(120 - math.cos(sec_ang) * 92)
        draw.line(120, 120, sx, sy, C_PEACH)
        draw.fill(C_PEACH, 117, 117, 6, 6)
