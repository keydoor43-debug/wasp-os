import math
import wasp
import fonts.sans18 as sans18
import fonts.sans24 as sans24

DAYS = ('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')

C_BG = 0x0000
C_PEACH = 0xFDD6
C_DARK = 0x3186
C_WHITE = 0xFFFF

class ClockApp:
    NAME = 'Pixel'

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

    def _seg(self, draw, x0, y0, x1, y1, color, thick=1):
        # Безопасная отрисовка линии только через draw.fill()
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy))
        if steps == 0:
            draw.fill(color, x0, y0, thick, thick)
            return
        r = thick // 2
        step_inc = 2 if thick >= 4 else 1
        for i in range(0, steps + 1, step_inc):
            px = x0 + (dx * i) // steps
            py = y0 + (dy * i) // steps
            draw.fill(color, px - r, py - r, thick, thick)

    def _draw_capsule_hand(self, draw, angle, length, width, color):
        sin_a = math.sin(angle)
        cos_a = -math.cos(angle)
        hw = width // 2
        px = -cos_a * hw
        py = -sin_a * hw

        ex = int(120 + sin_a * length)
        ey = int(120 + cos_a * length)

        x0_a, y0_a = int(120 + px), int(120 + py)
        x1_a, y1_a = int(ex + px), int(ey + py)
        x0_b, y0_b = int(120 - px), int(120 - py)
        x1_b, y1_b = int(ex - px), int(ey - py)

        self._seg(draw, x0_a, y0_a, x1_a, y1_a, color, 2)
        self._seg(draw, x0_b, y0_b, x1_b, y1_b, color, 2)
        self._seg(draw, x1_a, y1_a, x1_b, y1_b, color, 2)
        self._seg(draw, x0_a, y0_a, x0_b, y0_b, color, 2)

    def _draw_ticks(self, draw):
        for i in range(12):
            ang = i * math.pi / 6
            sin_a = math.sin(ang)
            cos_a = -math.cos(ang)
            x0 = int(120 + sin_a * 88)
            y0 = int(120 + cos_a * 88)
            x1 = int(120 + sin_a * 98)
            y1 = int(120 + cos_a * 98)
            self._seg(draw, x0, y0, x1, y1, C_PEACH, 2)

    def _draw_battery(self, draw):
        level = wasp.watch.battery.level()
        draw.set_font(sans18)
        draw.set_color(C_WHITE)
        draw.string(str(level), 182, 12, width=48)

        steps = 20
        filled = (level * steps) // 100
        for i in range(steps):
            ang = math.radians(28 + i * 2.4)
            x = int(120 + math.sin(ang) * 110)
            y = int(120 - math.cos(ang) * 110)
            color = C_PEACH if i < filled else C_DARK
            draw.fill(color, x - 2, y - 2, 5, 5)

    def _draw(self, redraw):
        now = wasp.watch.rtc.get_localtime()
        if not redraw and now[5] == self._sec:
            return
        self._sec = now[5]

        draw = wasp.watch.drawable
        if redraw:
            draw.fill(C_BG)
            self._draw_ticks(draw)
            self._draw_battery(draw)
        else:
            draw.fill(C_BG, 34, 34, 172, 172)
            self._draw_ticks(draw)
            if now[5] == 0:
                draw.fill(C_BG, 180, 10, 52, 22)
                self._draw_battery(draw)

        draw.set_font(sans24)
        draw.set_color(C_PEACH)
        draw.string(DAYS[now[6]], 72, 56, width=54)
        draw.set_color(C_WHITE)
        draw.string(str(now[2]), 128, 56, width=40)

        sec_ang = now[5] * math.pi / 30
        min_ang = (now[4] + now[5] / 60.0) * math.pi / 30
        hr_ang = ((now[3] % 12) + now[4] / 60.0) * math.pi / 6

        self._draw_capsule_hand(draw, hr_ang, 54, 12, C_PEACH)

        mx = int(120 + math.sin(min_ang) * 80)
        my = int(120 - math.cos(min_ang) * 80)
        self._seg(draw, 120, 120, mx, my, C_WHITE, 5)

        sx = int(120 + math.sin(sec_ang) * 86)
        sy = int(120 - math.cos(sec_ang) * 86)
        self._seg(draw, 120, 120, sx, sy, C_PEACH, 1)
        draw.fill(C_PEACH, 117, 117, 6, 6)
