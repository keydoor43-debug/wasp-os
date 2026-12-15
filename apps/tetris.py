# SPDX-License-Identifier: LGPL-3.0-or-later
import random
import icons
import wasp
from micropython import const

_COLS = const(10)
_ROWS = const(16)
_CELL = const(14)
_OX = const(50)
_OY = const(8)

_SHAPES = (
    ((0, 1), (1, 1), (2, 1), (3, 1)),  # I
    ((1, 0), (1, 1), (2, 1), (2, 2)),  # S
    ((2, 0), (1, 1), (2, 1), (1, 2)),  # Z
    ((1, 1), (2, 1), (1, 2), (2, 2)),  # O
    ((1, 0), (1, 1), (1, 2), (2, 2)),  # L
    ((2, 0), (2, 1), (1, 2), (2, 2)),  # J
    ((1, 1), (0, 2), (1, 2), (2, 2)),  # T
)

_COLORS = (0x07FF, 0x07E0, 0xF800, 0xFFE0, 0xFD20, 0x001F, 0xF81F)


class TetrisApp:
  NAME = 'Tetris'
  ICON = icons.app

  def __init__(self):
    self.grid = None
    self.over = True

  def foreground(self):
    if self.over or not self.grid:
      self._reset()
    self._draw_all()
    wasp.system.request_event(
        wasp.EventMask.TOUCH
        | wasp.EventMask.SWIPE_LEFTRIGHT
        | wasp.EventMask.SWIPE_UPDOWN
    )
    wasp.system.request_tick(500)

  def background(self):
    pass

  def _reset(self):
    self.grid = [bytearray(_COLS) for _ in range(_ROWS)]
    self.score = 0
    self.over = False
    self._spawn()

  def _spawn(self):
    idx = random.randint(0, 6)
    self.piece = [list(p) for p in _SHAPES[idx]]
    self.color = idx + 1
    self.px = 3
    self.py = 0
    if not self._valid(self.piece, self.px, self.py):
      self.over = True

  def _valid(self, pts, ox, oy):
    for x, y in pts:
      nx, ny = x + ox, y + oy
      if nx < 0 or nx >= _COLS or ny >= _ROWS:
        return False
      if ny >= 0 and self.grid[ny][nx]:
        return False
    return True

  def _draw_cell(self, x, y, c_idx):
    col = _COLORS[c_idx - 1] if c_idx else 0x0000
    wasp.watch.drawable.fill(
        col, _OX + x * _CELL + 1, _OY + y * _CELL + 1, _CELL - 2, _CELL - 2
    )

  def _draw_piece(self, show):
    c = self.color if show else 0
    for x, y in self.piece:
      if y + self.py >= 0:
        self._draw_cell(x + self.px, y + self.py, c)

  def _draw_all(self):
    d = wasp.watch.drawable
    d.fill(0x0000)
    d.fill(0x4208, _OX - 2, _OY - 2, _COLS * _CELL + 4, 2)
    d.fill(0x4208, _OX - 2, _OY + _ROWS * _CELL, _COLS * _CELL + 4, 2)
    d.fill(0x4208, _OX - 2, _OY, 2, _ROWS * _CELL)
    d.fill(0x4208, _OX + _COLS * _CELL, _OY, 2, _ROWS * _CELL)
    for y in range(_ROWS):
      for x in range(_COLS):
        if self.grid[y][x]:
          self._draw_cell(x, y, self.grid[y][x])
    if not self.over:
      self._draw_piece(True)
    else:
      d.string('OVER', 0, 100, width=240)
      d.string(str(self.score), 0, 130, width=240)

  def touch(self, event):
    if self.over:
      self._reset()
      self._draw_all()
      return
    if self.color == 4:
      return
    rot = [[3 - y, x] for x, y in self.piece]
    if self._valid(rot, self.px, self.py):
      self._draw_piece(False)
      self.piece = rot
      self._draw_piece(True)

  def swipe(self, event):
    if self.over:
      return True
    dx, dy = 0, 0
    if event[0] == wasp.EventType.LEFT:
      dx = -1
    elif event[0] == wasp.EventType.RIGHT:
      dx = 1
    elif event[0] == wasp.EventType.DOWN:
      dy = 1
    else:
      return True
    if self._valid(self.piece, self.px + dx, self.py + dy):
      self._draw_piece(False)
      self.px += dx
      self.py += dy
      self._draw_piece(True)

  def tick(self, ticks):
    if self.over:
      return
    if self._valid(self.piece, self.px, self.py + 1):
      self._draw_piece(False)
      self.py += 1
      self._draw_piece(True)
    else:
      for x, y in self.piece:
        if y + self.py >= 0:
          self.grid[y + self.py][x + self.px] = self.color
      self._clear_lines()
      self._spawn()
      if self.over:
        wasp.watch.vibrator.pulse()
        self._draw_all()
      else:
        self._draw_piece(True)

  def _clear_lines(self):
    new_grid = [row for row in self.grid if any(c == 0 for c in row)]
    cleared = _ROWS - len(new_grid)
    if cleared > 0:
      self.score += cleared * 10
      for _ in range(cleared):
        new_grid.insert(0, bytearray(_COLS))
      self.grid = new_grid
      self._draw_all()
