# SPDX-License-Identifier: LGPL-3.0-or-later
import random
import icons
import wasp
from micropython import const

# Цвета граней: 0=Белый, 1=Желтый, 2=Зеленый, 3=Синий, 4=Красный, 5=Оранжевый
_PAL = (0xFFFF, 0xFFE0, 0x07E0, 0x001F, 0xF800, 0xFD20)
_SZ = const(24)

# Позиции 6 граней развертки (x, y)
_FACES = (
    (66, 12),  # 0: U (Верх)
    (66, 120),  # 1: D (Низ)
    (12, 66),  # 2: L (Лево)
    (120, 66),  # 3: R (Право)
    (66, 66),  # 4: F (Перед)
    (174, 66),  # 5: B (Зад)
)

# Таблицы циклов 4-х стикеров при повороте грани по часовой стрелке
_MOVES = (
    # U (0)
    (
        (0, 1, 3, 2),
        (16, 8, 20, 12),
        (17, 9, 21, 13),
    ),
    # D (1)
    (
        (4, 5, 7, 6),
        (18, 14, 22, 10),
        (19, 15, 23, 11),
    ),
    # L (2)
    (
        (8, 9, 11, 10),
        (0, 16, 4, 23),
        (2, 18, 6, 21),
    ),
    # R (3)
    (
        (12, 13, 15, 14),
        (1, 22, 5, 17),
        (3, 20, 7, 19),
    ),
    # F (4)
    (
        (16, 17, 19, 18),
        (2, 12, 5, 11),
        (3, 14, 4, 9),
    ),
    # B (5)
    (
        (20, 21, 23, 22),
        (0, 10, 7, 13),
        (1, 8, 6, 15),
    ),
)


class RubikApp:
  NAME = 'Rubik'
  ICON = icons.app

  def __init__(self):
    self.s = bytearray(24)
    self._reset()

  def _reset(self):
    for f in range(6):
      for i in range(4):
        self.s[f * 4 + i] = f

  def _rot(self, f):
    s = self.s
    for a, b, c, d in _MOVES[f]:
      s[a], s[b], s[c], s[d] = s[d], s[a], s[b], s[c]

  def _scramble(self):
    for _ in range(15):
      self._rot(random.randint(0, 5))

  def foreground(self):
    self._draw()
    wasp.system.request_event(wasp.EventMask.TOUCH)

  def _draw(self):
    d = wasp.watch.drawable
    d.fill(0x0000)
    for f in range(6):
      fx, fy = _FACES[f]
      for i in range(4):
        cx = fx + (i % 2) * _SZ
        cy = fy + (i // 2) * _SZ
        col = _PAL[self.s[f * 4 + i]]
        d.fill(col, cx + 1, cy + 1, _SZ - 2, _SZ - 2)
    # Кнопки управления снизу
    d.fill(0x2104, 10, 190, 95, 38)
    d.string('MIX', 10, 200, width=95)
    d.fill(0x2104, 135, 190, 95, 38)
    d.string('SOLVE', 135, 200, width=95)

  def touch(self, event):
    tx, ty = event[1], event[2]
    if ty >= 185:
      if tx < 120:
        self._scramble()
      else:
        self._reset()
      self._draw()
      return
    for f in range(6):
      fx, fy = _FACES[f]
      if fx <= tx < fx + _SZ * 2 and fy <= ty < fy + _SZ * 2:
        self._rot(f)
        self._draw()
        return
