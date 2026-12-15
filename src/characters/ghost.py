from __future__ import annotations
from enum import Enum, auto
from typing import TYPE_CHECKING, Callable

from .moving_character import MovingChar
from ..controls import Direction, DIRS, OPPOSITE

if TYPE_CHECKING:
    from ..layers import Game

# A behavior picks one direction among ``options``, the directions the
# ghost may take from its cell (open, and not turning back unless it is
# a dead end). It is never empty. The ghost gives itself as first
# argument, so a behavior can read ghost.game.player, ghost.game.level...
Behavior = Callable[["Ghost", list[Direction]], Direction]


class GhostState(Enum):
    CHASE = auto()    # normal: follows its behavior
    EDIBLE = auto()   # after a super-pacgum: slower, runs away
    EATEN = auto()    # hidden, waiting to respawn in its corner


class Ghost(MovingChar):
    """A ghost whose way of moving is given at creation.

    Args:
        game: The Game layer.
        home: Spawn cell (a maze corner); the ghost respawns there.
        speed: Normal speed, in cells per second.
        behavior: How it hunts the player (see behaviors.py).
        flee: How it moves while edible.
    """

    def __init__(self, game: Game, home: tuple[int, int], speed: float,
                 behavior: Behavior, flee: Behavior) -> None:
        super().__init__(game, home, speed)
        self.home = home
        self.base_speed = speed
        self.behavior = behavior
        self.flee = flee
        self.state = GhostState.CHASE
        self._state_ms = 0.0     # time left in EDIBLE or EATEN, in ms

    # --- What the game calls ---------------------------------------------

    @property
    def active(self) -> bool:
        """Visible, and can touch the player."""
        return self.state != GhostState.EATEN

    def make_edible(self) -> None:
        """A super-pacgum was eaten."""
        if self.state == GhostState.EATEN:
            return
        cfg = self.game.app.config
        self.state = GhostState.EDIBLE
        self._state_ms = cfg.edible_duration * 1000
        self.speed = self.base_speed * cfg.edible_ghost_speed_ratio

    def get_eaten(self) -> None:
        """The player caught it while edible."""
        self.state = GhostState.EATEN
        self._state_ms = self.game.app.config.ghost_respawn_delay * 1000
        self.speed = self.base_speed
        self.place(self.home)

    def update(self, dt: float) -> None:
        """Advance by ``dt`` milliseconds."""
        if self.state != GhostState.CHASE:
            self._state_ms -= dt
            if self._state_ms <= 0:
                self.state = GhostState.CHASE
                self.speed = self.base_speed
        if self.state != GhostState.EATEN:
            super().update(dt)

    # --- Movement ---------------------------------------------------------

    def next_direction(self) -> Direction | None:
        options = self.options()
        if not options:
            return None
        if self.state == GhostState.EDIBLE:
            return self.flee(self, options)
        return self.behavior(self, options)

    def options(self) -> list[Direction]:
        """Open directions, without turning back unless it must."""
        open_dirs = [d for d in DIRS if self._can_move(d)]
        if self.heading is None:
            return open_dirs                  # just spawned: anything goes
        forward = [d for d in open_dirs if d != OPPOSITE[self.heading]]
        return forward or open_dirs           # dead end: turn back
