"""Ways a ghost can choose where to go.

A behavior is any function ``(ghost, options) -> direction`` that
returns one of ``options``. Give one to a Ghost when creating it. To
add a behavior, write a function here and add it to GHOST_BEHAVIORS.
"""
from __future__ import annotations
import random
from typing import TYPE_CHECKING

from ..controls import Direction, DIRS_DIFFERENTIAL

if TYPE_CHECKING:
    from .ghost import Ghost, Behavior

# ambush: aims this many cells in front of the player.
AMBUSH_LOOKAHEAD = 4
# shy: chases from far away, wanders once closer than this (in cells).
SHY_DISTANCE = 6


def _dist2(a: tuple[int, int], b: tuple[int, int]) -> int:
    """Squared distance: enough to compare, no square root needed."""
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _step(cell: tuple[int, int], d: Direction) -> tuple[int, int]:
    dx, dy = DIRS_DIFFERENTIAL[d]
    return (cell[0] + dx, cell[1] + dy)


def toward(ghost: Ghost, options: list[Direction],
           target: tuple[int, int]) -> Direction:
    """The option that gets closest to ``target``.
    Ties are broken at random, so ghosts don't all pick the same way."""
    shuffled = random.sample(options, len(options))
    return min(shuffled, key=lambda d: _dist2(_step(ghost.cell, d), target))


def chase(ghost: Ghost, options: list[Direction]) -> Direction:
    """Go straight for the player."""
    return toward(ghost, options, ghost.game.player.cell)


def ambush(ghost: Ghost, options: list[Direction]) -> Direction:
    """Aim a few cells in front of the player, to cut them off."""
    player = ghost.game.player
    if player.heading is None:
        return chase(ghost, options)
    dx, dy = DIRS_DIFFERENTIAL[player.heading]
    target = (player.x + dx * AMBUSH_LOOKAHEAD,
              player.y + dy * AMBUSH_LOOKAHEAD)
    return toward(ghost, options, target)


def wander(ghost: Ghost, options: list[Direction]) -> Direction:
    """Move at random."""
    return random.choice(options)


def shy(ghost: Ghost, options: list[Direction]) -> Direction:
    """Chase from afar, lose interest up close."""
    if _dist2(ghost.cell, ghost.game.player.cell) > SHY_DISTANCE ** 2:
        return chase(ghost, options)
    return wander(ghost, options)


def flee(ghost: Ghost, options: list[Direction]) -> Direction:
    """Get as far as possible from the player (used while edible)."""
    shuffled = random.sample(options, len(options))
    return max(shuffled, key=lambda d: _dist2(_step(ghost.cell, d),
                                             ghost.game.player.cell))


# Ghost i of a level gets GHOST_BEHAVIORS[i] (a level has 1 to 4 ghosts).
GHOST_BEHAVIORS: list[Behavior] = [chase, ambush, wander, shy]
# How every ghost moves while edible.
EDIBLE_BEHAVIOR: Behavior = flee
