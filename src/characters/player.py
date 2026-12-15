from __future__ import annotations
from typing import TYPE_CHECKING

from .moving_character import MovingChar
from ..controls import Direction

if TYPE_CHECKING:
    from ..layers import Game

# Player speed, in cells per second (the config has no key for it).
PLAYER_SPEED = 6.0


class Player(MovingChar):
    """Moved by the keyboard.

    ``wanted`` is the last direction pressed. The player turns as soon
    as that way is open, so a key pressed just before a junction still
    works; until then it keeps going straight.
    """

    def __init__(self, game: Game, cell: tuple[int, int],
                 speed: float = PLAYER_SPEED) -> None:
        super().__init__(game, cell, speed)
        self.wanted: Direction | None = None

    def next_direction(self) -> Direction | None:
        if self.wanted is not None and self._can_move(self.wanted):
            return self.wanted
        return self.heading     # keep going (stops at a wall)
