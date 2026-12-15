from __future__ import annotations
from typing import TYPE_CHECKING

from abc import ABC, abstractmethod
from ..controls import Direction, DIRS_DIFFERENTIAL

if TYPE_CHECKING:
    from ..layers import Game


class MovingChar(ABC):
    """A character that walks the maze one cell at a time.

    Time is in milliseconds, like the ``dt`` the App gives to layers.
    Speeds come from the config in cells per second, so they are turned
    once into ``ms_per_cell``: the time needed to cross one cell.

    How a step works: the character first commits to a ``heading``, then
    walks toward the next cell during ``ms_per_cell`` ms, then arrives
    (``move``) and picks its next heading. Subclasses only decide the
    direction, in ``next_direction``.
    """

    # Current coordinates of the character, in cells
    x: int
    y: int

    game: Game

    def __init__(self, game: Game, cell: tuple[int, int],
                 speed: float) -> None:
        self.game = game
        self.x, self.y = cell
        self.speed = speed                    # cells per second
        self.heading: Direction | None = None  # None = standing still
        self._elapsed = 0.0                   # ms spent toward next cell

    @property
    def ms_per_cell(self) -> float:
        return 1000 / self.speed

    @abstractmethod
    def next_direction(self) -> Direction | None:
        """Where to go from the current cell. None = stay."""
        ...

    def move(self, dir: Direction) -> bool:
        """Returns True if the character was allowed to move in this direction, False otherwise."""
        if not self._can_move(dir):
            return False
        dx, dy = DIRS_DIFFERENTIAL[dir]
        self.x += dx
        self.y += dy
        return True

    def update(self, dt: float) -> None:
        """Advance by ``dt`` milliseconds."""
        if self.heading is None:
            self._choose_heading()
        if self.heading is None:
            self._elapsed = 0.0
            return
        self._elapsed += dt
        # A while, not an if: a slow frame may cross more than one cell
        while self.heading is not None and self._elapsed >= self.ms_per_cell:
            self._elapsed -= self.ms_per_cell
            self.move(self.heading)
            self._choose_heading()
        if self.heading is None:
            self._elapsed = 0.0

    def place(self, cell: tuple[int, int]) -> None:
        """Teleport to ``cell`` and stop (spawn, respawn)."""
        self.x, self.y = cell
        self.heading = None
        self._elapsed = 0.0

    @property
    def cell(self) -> tuple[int, int]:
        return (self.x, self.y)

    @property
    def draw_pos(self) -> tuple[float, float]:
        """Position in cells, between two cells while walking.
        Only for drawing: game rules use ``x`` and ``y``."""
        if self.heading is None:
            return (self.x, self.y)
        dx, dy = DIRS_DIFFERENTIAL[self.heading]
        p = min(self._elapsed / self.ms_per_cell, 1.0)
        return (self.x + dx * p, self.y + dy * p)

    def _choose_heading(self) -> None:
        d = self.next_direction()
        self.heading = d if d is not None and self._can_move(d) else None

    def _can_move(self, dir: Direction) -> bool:
        return self.game.level.can_move(self.x, self.y, DIRS_DIFFERENTIAL[dir])
