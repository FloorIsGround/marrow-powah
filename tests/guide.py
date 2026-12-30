"""Navigate the manual by mouse, by keyboard and with the offhand."""
import json
import sys
from pathlib import Path

from play import action, act, check, click, cmd, key, node, put, select, start, steps, wait, world


def capture(name):
    act("mouse_move", x=3, y=3, space="gui")
    wait(8)
    action("screenshot", save=name + ".png", non_blank=True)


def heading(text):
    action("tree_has", id="mod:powah/powah.guide.heading", label=text, nonzero_bounds=True)


def guide(name):
    node("guide." + name)


def run():
    start()
    put(0, "powah:book")
    put(1, "minecraft:gold_ingot", 7)
    act("look", pitch=-20, yaw=0)
    click()
    check("guide")
    heading("Your first power line")
    capture("start")
    guide("item.101.32")
    heading("Dielectric Paste")
    guide("variant")
    action("tree_has", label="2 of 2")
    guide("back")
    action("tree_has", label="1 of 2")
    guide("back")
    heading("Your first power line")
    guide("topic.2")
    heading("Using the orb")
    for _ in range(3):
        guide("next")
    heading("Steel and crystals")
    capture("energize")
    guide("topic.4")
    guide("item.145.32")
    heading("Furnator (Hardened)")
    capture("furnator")
    guide("topic.7")
    heading("Reactor (Hardened)")
    guide("next")
    heading("Building the reactor")
    capture("layers")
    key("RIGHT")
    heading("Fuel and heat")
    key("BACKSPACE")
    heading("Building the reactor")
    key("HOME")
    heading("Your first power line")
    key("TAB")
    capture("focus")
    key("Escape")
    cmd("item replace entity @p weapon.offhand with powah:book")
    select(2)
    click()
    heading("Your first power line")
    guide("topic.6")
    heading("Capturing a mob")
    capture("wireless")
    guide("done")
    wait(10)
    cmd("execute if items entity @p hotbar.0 powah:book if items entity @p hotbar.1 gold_ingot[count=7] if items entity @p weapon.offhand powah:book run setblock 0 62 1 emerald_block")
    spec = world("guide", steps, [dict(type="block_state", pos=[0, 62, 1], block="minecraft:emerald_block")])
    spec.update(version=1, options={"tutorialStep": "none"}, timeout_ms=330000)
    if len(sys.argv) > 2:
        spec["options"]["guiScale"] = int(sys.argv[2])
    if len(sys.argv) > 3:
        spec["options"]["highContrast"] = True
    Path(sys.argv[1]).write_text(json.dumps(spec, indent=2))


if __name__ == "__main__":
    run()
