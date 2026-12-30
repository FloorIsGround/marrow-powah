"""A survival workshop built in the temporary game world for raw screenshots."""
import json
import sys
from pathlib import Path

from play import act, action, cmd, key, select, steps, wait, world


def fill(x, y, z, x1, y1, z1, block):
    cmd(f"fill {x} {y} {z} {x1} {y1} {z1} {block}")


def block(x, y, z, name):
    cmd(f"setblock {x} {y} {z} {name}")


def beam(x, z, height):
    fill(x, 64, z, x, height, z, "stripped_spruce_log")
    block(x, 64, z, "polished_tuff")
    block(x, height, z, "waxed_exposed_cut_copper")


def tree(x, z, height, kind):
    leaves = kind + "_leaves[persistent=true]"
    fill(x - 2, height - 3, z - 2, x + 2, height - 2, z + 2, leaves)
    fill(x - 1, height - 1, z - 1, x + 1, height, z + 1, leaves)
    fill(x, 64, z, x, height - 1, z, kind + "_log")


def base(dark=False):
    # Y=64 leaves room for real cable runs below the floor.
    cmd("tp @p 0.5 68 -2.4 0 0")
    cmd("time set 4000")
    fill(-22, 62, -22, 22, 62, 22, "dirt")
    fill(-22, 63, -22, 22, 63, 22, "grass_block")
    fill(-10, 63, -11, 10, 63, 7, "stone_bricks")
    fill(-8, 63, -8, 8, 63, 5, "spruce_planks")
    fill(-5, 63, -5, 5, 63, 4, "waxed_exposed_cut_copper")
    fill(-4, 63, -4, 4, 63, 3, "polished_andesite")
    fill(-2, 63, -2, 2, 63, 2, "polished_deepslate" if dark else "smooth_stone")
    # A hedgerow and a second canopy keep the workshop windows in-world.
    fill(-22, 64, 17, 22, 69, 21, "oak_leaves[persistent=true]")
    for s in [-1, 1]:
        fill(17 * s, 64, -15, 21 * s, 69, 17, "oak_leaves[persistent=true]")
        fill(11 * s, 64, 8, 16 * s, 67, 16, "azalea_leaves[persistent=true]")
        fill(13 * s, 64, -8, 16 * s, 65, 8, "azalea_leaves[persistent=true]")
        for x in (5, 11, 15):
            tree(s * x, 16, 74 - x % 3, "birch")
        for z in (-5, 2, 8):
            tree(17 * s, z, 74 + z % 2, "oak")
        for depth in (-8, 0, 6, 10):
            tree(14 * s, depth, 71 + (depth + s) % 4, "oak" if depth != 0 else "birch")
        for width in (2, 8):
            tree(width * s, 12 + s, 71 + width % 3, "oak")
        fill(s * 10, 64, -10, s * 10, 65, 7, "oak_leaves[persistent=true]")
        for z in (-8, -2, 3, 6):
            beam(8 * s, z, 71)
        fill(s * 8, 70, -9, s * 8, 70, 7, "spruce_log[axis=z]")
        fill(s * 8, 64, -8, s * 8, 64, 6, "stone_bricks")
        fill(s * 8, 65, -7, s * 8, 65, -3, "spruce_fence")
        fill(s * 8, 65, -1, s * 8, 65, 2, "spruce_fence")
    fill(-9, 64, 7, 9, 71, 7, "deepslate_tiles" if dark else "calcite")
    fill(-9, 64, 6, 9, 64, 6, "stone_bricks")
    fill(-9, 70, 6, 9, 70, 6, "stripped_dark_oak_log[axis=x]")
    fill(-9, 71, 4, 9, 71, 7, "spruce_planks")
    fill(-9, 71, 3, 9, 71, 3, "spruce_stairs[facing=south]")
    for x in (-8, -3, 3, 8):
        beam(x, 6, 70)
    for s in (-1, 1):
        fill(4 * s, 66, 7, 7 * s, 69, 7, "air")
        fill(4 * s, 65, 6, 7 * s, 65, 6, "spruce_slab[type=top]")
        fill(4 * s, 69, 6, 7 * s, 69, 6, "spruce_trapdoor[half=top]")
        fill(4 * s, 66, 6, 4 * s, 69, 6, "dark_oak_fence")
        fill(7 * s, 66, 6, 7 * s, 69, 6, "dark_oak_fence")
        for z in (2, 4):
            block(7 * s, 64, z, "barrel[facing=up]")
            fill(7 * s, 65, z, 7 * s, 65 + z // 3, z, "azalea_leaves[persistent=true]")
        for x, z, height in ((3, 5, 70), (6, 4, 71)):
            fill(s * x, 68, z, s * x, height - 1, z, "iron_bars")
            block(s * x, 67, z, "lantern[hanging=true]")
        block(s * 3, 70, 5, "spruce_log[axis=z]")
        block(s * 3, 64, 5, "chiseled_stone_bricks")
        block(s * 3, 65, 5, "lantern")
    fill(-2, 64, 6, 2, 64, 6, "tuff_bricks")
    fill(-2, 65, 6, 2, 65, 6, "polished_tuff_slab")
    fill(-7, 64, 5, -4, 64, 5, "barrel[facing=north]")
    block(-5, 65, 5, "potted_fern")
    block(-6, 65, 5, "small_amethyst_bud")
    block(4, 64, 5, "crafting_table")
    block(5, 64, 5, "blast_furnace[facing=north]")
    block(6, 64, 5, "barrel[facing=north]")
    block(6, 65, 5, "potted_dandelion")
    cmd("tp @p 0.5 64 -2.4 0 0")
    cmd("gamemode survival @p")
    wait(20)
    select(0)


def camera(x, y, z, focus, frames=10):
    cmd(f"tp @p {x} {y} {z}")
    wait(14)
    act("look", at=focus)
    wait(frames)


def picture(name):
    action("screenshot", save=name + ".png", non_blank=True)


def hide():
    cmd("gamemode spectator @p")
    key("F1")
    wait(20)


def finish(name, checks=()):
    spec = world(name, steps, checks)
    spec.update(version=1, options={"tutorialStep": "none", "guiScale": 3}, timeout_ms=410000)
    if sys.argv[2:] and sys.argv[2] == "hc":
        spec["options"]["highContrast"] = True
    Path(sys.argv[1]).write_text(json.dumps(spec, indent=2))
