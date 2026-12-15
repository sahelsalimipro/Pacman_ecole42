from __future__ import annotations
from typing import TYPE_CHECKING
import pygame
from pygame import Event, Surface, Rect, draw, font

from .layer import Layer
from .. import colors as c
from .. import style
from .. import controls
from ..controls import DIRS_DIFFERENTIAL
from ..characters import Player, Ghost, GhostState, MovingChar
from ..characters.behaviors import GHOST_BEHAVIORS, EDIBLE_BEHAVIOR
from ..level import (Level, Board,
                     WALL_NORTH, WALL_EAST, WALL_SOUTH, WALL_WEST)

if TYPE_CHECKING:
    from app import App


class Game(Layer):

    score: int
    player: Player
    ghosts: list[Ghost]
    lvl_index: int      # index in app.config.levels, 0 = first level
    level: Level
    board: Board
    maze_img: Surface   # walls drawn once per level, blitted every frame

    def __init__(self, app: App, screen_size: tuple[int, int]) -> None:
        super().__init__(app)

        # Rendering areas
        w, h = screen_size
        self.topbar = Rect(0, 0, w, style.TOPBAR_HEIGHT)
        self.main_area = Rect(0, self.topbar.bottom,
                              w, h - self.topbar.height)
        self.hud_font = font.Font(None, style.HUD_FONT_SIZE)

        # Game rules
        self.score = 0  # tracked across levels
        self._start_level(0)

    def handle_event(self, e: Event, app: App) -> None:
        if e.type == pygame.KEYDOWN and e.key in controls.MOVE_KEYS:
            self.player.wanted = controls.MOVE_KEYS[e.key]

    def update(self, dt: float, app: App) -> None:
        """``dt``: milliseconds since the last frame."""
        self.player.update(dt)
        for ghost in self.ghosts:
            ghost.update(dt)
        # later: eat pacgums, ghost/player collisions, time limit

    def render(self, screen: Surface) -> None:
        draw.rect(screen, c.GAME_TOPBAR, self.topbar)
        self._render_hud(screen)
        screen.blit(self.maze_img, self.main_area)
        # later: pacgums, drawn here, under the characters
        for i, ghost in enumerate(self.ghosts):
            if ghost.active:
                self._draw_ghost(screen, ghost, i)
        self._draw_player(screen)

    # --- Levels ---------------------------------------------------------

    def _start_level(self, index: int) -> None:
        """Build level ``index``: maze, its place on screen, its image."""
        self.lvl_index = index
        self.level = Level(self.app.config.levels[index])
        self.board = Board(self.main_area, self.level.w, self.level.h)
        self.maze_img = self._draw_maze()
        self._spawn_characters()

    def _spawn_characters(self) -> None:
        """Player in the middle, ghost i in corner i with behavior i."""
        self.player = Player(self, self.level.center())
        corners = self.level.corners()
        self.ghosts = [
            Ghost(self, corners[i % len(corners)], self.level.cfg.ghost_speed,
                  GHOST_BEHAVIORS[i % len(GHOST_BEHAVIORS)], EDIBLE_BEHAVIOR)
            for i in range(self.level.cfg.ghosts)
        ]

    def _nxt_level(self) -> None:
        if self.lvl_index + 1 < len(self.app.config.levels):
            self._start_level(self.lvl_index + 1)
        else:
            self._win()

    def _win(self) -> None:
        pass  # TODO

    # --- Drawing ----------------------------------------------------------

    def _render_hud(self, screen: Surface) -> None:
        text = style.HUD_LEVEL_FORMAT.format(
            num=self.lvl_index + 1,
            total=len(self.app.config.levels),
            name=self.level.name,
        )
        img = self.hud_font.render(text, True, c.HUD_TEXT)
        screen.blit(img, img.get_rect(
            midleft=(self.topbar.x + style.HUD_PADDING_X,
                     self.topbar.centery)))

    def _char_center(self, char: MovingChar) -> tuple[int, int]:
        return self.board.cell_center(*char.draw_pos)

    def _draw_player(self, screen: Surface) -> None:
        cell = self.board.cell
        cx, cy = self._char_center(self.player)
        radius = round(cell * style.PLAYER_RADIUS_RATIO)
        draw.circle(screen, c.PLAYER, (cx, cy), radius)
        # The eye looks where the player goes (or wants to go)
        d = self.player.heading or self.player.wanted or "RIGHT"
        dx, dy = DIRS_DIFFERENTIAL[d]
        off = radius * style.PLAYER_EYE_OFFSET_RATIO
        draw.circle(screen, c.PLAYER_EYE,
                    (round(cx + dx * off), round(cy + dy * off)),
                    max(1, round(cell * style.PLAYER_EYE_RADIUS_RATIO)))

    def _draw_ghost(self, screen: Surface, ghost: Ghost, index: int) -> None:
        cell = self.board.cell
        size = round(cell * style.GHOST_SIZE_RATIO)
        body = Rect(0, 0, size, size)
        body.center = self._char_center(ghost)
        if ghost.state == GhostState.EDIBLE:
            color = c.GHOST_EDIBLE
        else:
            color = c.GHOSTS[index % len(c.GHOSTS)]
        top = round(size * style.GHOST_TOP_ROUNDNESS)
        bottom = round(size * style.GHOST_BOTTOM_ROUNDNESS)
        draw.rect(screen, color, body,
                  border_top_left_radius=top, border_top_right_radius=top,
                  border_bottom_left_radius=bottom,
                  border_bottom_right_radius=bottom)

        # Two eyes, pupils shifted toward the heading
        eye_r = max(1, round(cell * style.GHOST_EYE_RADIUS_RATIO))
        pupil_r = max(1, round(eye_r * style.GHOST_PUPIL_RATIO))
        gap = cell * style.GHOST_EYE_GAP_RATIO
        eye_y = body.centery - cell * style.GHOST_EYE_HEIGHT_RATIO
        dx, dy = DIRS_DIFFERENTIAL[ghost.heading] if ghost.heading else (0, 0)
        shift = eye_r * style.GHOST_PUPIL_SHIFT
        for side in (-1, 1):
            ex = body.centerx + side * gap
            draw.circle(screen, c.GHOST_EYE, (round(ex), round(eye_y)), eye_r)
            draw.circle(screen, c.GHOST_PUPIL,
                        (round(ex + dx * shift), round(eye_y + dy * shift)),
                        pupil_r)

    def _wall_thickness(self) -> int:
        t = round(self.board.cell * style.WALL_THICKNESS_RATIO)
        return max(style.WALL_MIN_THICKNESS,
                   min(t, style.WALL_MAX_THICKNESS))

    def _draw_maze(self) -> Surface:
        """Draw the whole maze on an image the size of the main area.

        Walls never change during a level, so this runs once per level
        instead of once per frame.
        """
        img = Surface(self.main_area.size)
        img.fill(c.GAME_BG)

        # Board rects are in screen coordinates, the image starts at
        # the main area's top-left corner: shift everything by that.
        dx, dy = -self.main_area.x, -self.main_area.y
        draw.rect(img, c.MAZE_BG, self.board.rect.move(dx, dy))

        t = self._wall_thickness()
        half = t // 2
        for y in range(self.level.h):
            for x in range(self.level.w):
                r = self.board.cell_rect(x, y).move(dx, dy)

                if self.level.is_solid(x, y):
                    inset = style.SOLID_BLOCK_INSET + half
                    draw.rect(img, c.MAZE_BLOCK, r.inflate(-2 * inset,
                                                           -2 * inset),
                              border_radius=style.SOLID_BLOCK_BORDER_RADIUS)

                # Each wall is a thin rect centred on the cell edge,
                # overlapping by half a thickness at both ends so the
                # corners join without gaps.
                walls = (
                    (WALL_NORTH, Rect(r.left - half, r.top - half,
                                      r.width + t, t)),
                    (WALL_SOUTH, Rect(r.left - half, r.bottom - half,
                                      r.width + t, t)),
                    (WALL_WEST, Rect(r.left - half, r.top - half,
                                     t, r.height + t)),
                    (WALL_EAST, Rect(r.right - half, r.top - half,
                                     t, r.height + t)),
                )
                for bit, wall in walls:
                    if self.level.has_wall(x, y, bit):
                        draw.rect(img, c.WALL, wall,
                                  border_radius=style.WALL_BORDER_RADIUS)
        return img
