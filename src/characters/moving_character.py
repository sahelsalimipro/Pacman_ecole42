from __future__ import annotations
from typing import TYPE_CHECKING

from abc import ABC, abstractmethod
from controls import Direction, DIRS_DIFFERENTIAL

if TYPE_CHECKING:
    from layers import Game

class MovingChar(ABC):

    # Current coordinates of the character
    x: int
    y: int

    game: Game

    @abstractmethod
    def move(self, dir: Direction) -> bool:
        """Returns True if the character was allowed to move in this direction, False otherwise."""
        ...

    def _can_move(self, dir: Direction) -> bool:
        return self.game.level.can_move(self.x, self.y, DIRS_DIFFERENTIAL[dir])
