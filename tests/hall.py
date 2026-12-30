"""Build a powered reactor from a stack, charge it, and photograph the workshop."""
from play import act, action, check, click, cmd, key, node, put, select, wait
from workshop import base, block, camera, finish, hide, picture

base()
put(0, "powah:reactor_blazing", 36)
act("look", at=[0.5, 64.0, 0.5])
click()
for _ in range(7):
    wait(34)
for y in range(64, 68):
    for x in range(-1, 2):
        for z in range(-1, 2):
            action("block_state", pos=[x, y, z], block="powah:reactor_blazing")
for i, material in enumerate(("powah:uraninite", "coal", "redstone", "powah:dry_ice")):
    put(i, material, 24, "inventory")
put(1, "water_bucket")
select(1)
act("look", at=[0.5, 65.6, -0.5])
click()
cmd("execute if items entity @p hotbar.1 bucket run setblock 3 62 2 emerald_block")
select(2)
key("F1")
click()
check("panel")
check("automatic")
for i in range(5, 9):
    node("slot." + str(i), shift=True)
act("mouse_move", x=3, y=3, space="gui")
wait(35)
picture("operating")
node("automatic")
act("mouse_move", x=3, y=3, space="gui")
action("tree_has", label="Auto")
for _ in range(13):
    wait(35)
picture("automatic")
node("automatic")
act("mouse_move", x=3, y=3, space="gui")
action("tree_has", label="Off")
wait(15)
picture("cooling")
node("automatic")
key("Escape")
key("F1")
hide()
camera(-3.9, 66.45, -5.65, [0.5, 65.95, 0.5])
picture("hall")
camera(3.65, 65.45, -4.85, [0.5, 65.85, 0.5])
picture("core")
for x in range(2, 5):
    block(x, 64, 0, "powah:energy_cable_blazing")
for z in range(-1, 2):
    block(5, 64, z, "powah:energy_cell_blazing")
camera(4.65, 66.55, -4.95, [1.6, 65.75, 0.5])
picture("output")
finish("hall", [dict(type="block_state", pos=[3, 62, 2], block="minecraft:emerald_block")])
