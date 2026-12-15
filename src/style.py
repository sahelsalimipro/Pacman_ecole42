"""Every size, thickness and shape of the game's graphics, in one place.

Colors live in ``colors.py``; this file holds everything else that is
a matter of taste. Change a value here and the screens follow: no
other file contains these numbers.

Sizes are in pixels unless the name says otherwise.
"""

# --- Game screen layout -------------------------------------------------
# Height of the bar above the maze (level name, later score and lives).
TOPBAR_HEIGHT = 60

# Empty space kept between the maze and the edges of its area.
# Keep it >= half the wall thickness, or the outer walls get clipped.
MAZE_MARGIN = 12

# Largest size of one maze cell. Stops small mazes from looking huge
# on a big window. Set it very high (e.g. 10_000) to always fill the area.
MAZE_MAX_CELL_SIZE = 48

# Smallest size of one maze cell, whatever the window size.
MAZE_MIN_CELL_SIZE = 4

# --- Maze walls -----------------------------------------------------------
# Wall thickness = cell size x this ratio, kept between MIN and MAX.
WALL_THICKNESS_RATIO = 0.15
WALL_MIN_THICKNESS = 2
WALL_MAX_THICKNESS = 8

# Rounded wall ends (0 = square ends). Half the thickness or more
# gives fully round ends.
WALL_BORDER_RADIUS = 2

# --- The solid '42' cells -------------------------------------------------
# Space between a solid block and the walls around it (0 = touches them).
SOLID_BLOCK_INSET = 3
# Rounded corners of the solid blocks (0 = square).
SOLID_BLOCK_BORDER_RADIUS = 4

# --- Player -----------------------------------------------------------------
# Sizes are fractions of a maze cell, so they follow the maze size.
# Radius of the player's body.
PLAYER_RADIUS_RATIO = 0.38
# The eye shows where the player is heading.
PLAYER_EYE_RADIUS_RATIO = 0.09
# How far the eye sits from the center, as a fraction of the radius.
PLAYER_EYE_OFFSET_RATIO = 0.45

# --- Ghosts -----------------------------------------------------------------
# Width and height of a ghost's body.
GHOST_SIZE_RATIO = 0.76
# Roundness of the top of the body, as a fraction of its width
# (0.5 = round dome, 0 = square).
GHOST_TOP_ROUNDNESS = 0.5
# Roundness of the bottom corners, in the same unit (0 = square).
GHOST_BOTTOM_ROUNDNESS = 0.1
# Eyes: radius, horizontal gap between the two, height above center.
GHOST_EYE_RADIUS_RATIO = 0.1
GHOST_EYE_GAP_RATIO = 0.2
GHOST_EYE_HEIGHT_RATIO = 0.08
# Pupil radius, as a fraction of the eye radius, and how far it moves
# toward the heading, as a fraction of the eye radius.
GHOST_PUPIL_RATIO = 0.5
GHOST_PUPIL_SHIFT = 0.45

# --- Top bar (HUD) --------------------------------------------------------
HUD_FONT_SIZE = 32
# Space between the window's left edge and the HUD text.
HUD_PADDING_X = 16
# Text shown in the top bar. {num}: level number, {total}: number of
# levels, {name}: level name from the config.
HUD_LEVEL_FORMAT = "Level {num}/{total}  {name}"
