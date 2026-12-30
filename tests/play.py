"""Exercise real survival interactions on the integrated server."""
import json
import sys
from pathlib import Path

from visuals import action, cmd, steps, wait, world


def act(name, duration=8, **values):
    steps.append({"method": "POST", "path": "/act", "body": dict(type=name, **values)})
    action("wait_state", field="client.synth_queue_len", value=0, timeout_ms=12000, poll_ms=40)
    wait(duration)


def shot(name):
    act("mouse_move", x=510, y=215, space="gui")
    wait(12)
    action("screenshot", save=name + ".png", non_blank=True)


def click(ticks=18):
    act("click", ticks, button=1, action="tap", hold_ticks=2, x=320, y=180, space="gui")


def node(key, button="left", shift=False):
    action("click_node", id_suffix="powah." + key, button=button, mods=["shift"] if shift else [],
           hold_ticks=3, timeout_ms=6000)
    action("wait_state", field="client.synth_queue_len", value=0, timeout_ms=12000, poll_ms=40)
    wait(18)


def check(name):
    action("tree_has", id="mod:powah/powah." + name, nonzero_bounds=True)


def key(k, mode="tap"):
    act("key", key=k, action=mode, hold_ticks=3)


def select(n):
    act("select_hotbar", slot=n)


def start():
    cmd("fill -10 62 -10 10 63 10 polished_andesite")
    cmd("tp @p 0.5 64 -2.4 0 0")
    cmd("gamemode survival @p")
    wait(16)
    select(0)


def place(name):
    cmd(f"setblock 0 65 0 powah:{name}")
    wait(12)
    act("look", at=[0.5, 65.42, 0.5])


def put(n, item, count=1, base="hotbar"):
    cmd(f"item replace entity @p {base}.{n} with {item} {count}")
    wait(8)


def save(name, checks=()):
    spec = world(name, steps, checks)
    spec.update(version=1, options={"tutorialStep": "none"}, timeout_ms=380000)
    Path(sys.argv[1]).write_text(json.dumps(spec, indent=2))


def menus():
    start()
    place("furnator_starter[facing=north]")
    put(0, "coal", 8, "inventory")
    click()
    check("panel")
    node("slot.2", shift=True)
    check("flame")
    action("tree_has", label="Generating")
    shot("furnator")
    node("configure")
    check("face.0")
    node("face.0")
    node("redstone")
    shot("settings")
    node("configure")
    action("tree_has", label="Paused")
    shot("paused")
    key("Escape")
    cmd("execute unless items entity @p inventory.0 coal run setblock 0 63 1 gold_block")
    place("thermo_generator_hardened")
    cmd("setblock 0 64 0 magma_block")
    put(0, "water_bucket")
    click()
    cmd("execute if items entity @p hotbar.0 bucket run setblock 1 63 1 gold_block")
    select(1)
    click()
    check("tank")
    action("tree_has", label="+80 FE/t")
    shot("thermo")
    key("Escape")
    place("magmator_basic[facing=north]")
    put(1, "lava_bucket")
    click()
    cmd("execute if items entity @p hotbar.1 bucket run setblock 2 63 1 gold_block")
    select(2)
    click()
    check("tank")
    action("tree_has", label="Generating")
    shot("magmator")
    key("Escape")
    place("solar_panel_blazing")
    act("look", at=[0.5, 65.10, 0.5])
    click()
    check("energy")
    shot("solar")
    key("Escape")
    place("energy_cell_basic")
    put(0, "powah:battery_starter", 1, "inventory")
    click()
    check("energy")
    node("slot.2", shift=True)
    shot("cell")
    node("slot.0", shift=True)
    key("Escape")
    cmd("execute if items entity @p hotbar.8 powah:battery_starter run setblock 3 63 1 gold_block")
    place("energy_discharger_spirited")
    click()
    check("slot.42")
    shot("discharger")
    key("Escape")
    save("menus", [dict(type="block_state", pos=[x, 63, 1], block="minecraft:gold_block") for x in range(4)])


if __name__ == "__main__":
    menus()
