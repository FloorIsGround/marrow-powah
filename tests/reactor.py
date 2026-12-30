"""Build and dismantle one reactor across the intersection of four chunks."""
from play import action, act, check, click, cmd, key, node, put, save, select, shot, start, wait

start()
cmd("scoreboard objectives add shells dummy")
put(0, "powah:reactor_blazing", 64)
act("look", at=[0.5, 64.0, 0.5])
click()
for _ in range(7):
    wait(35)
for y in range(64, 68):
    for x in range(-1, 2):
        for z in range(-1, 2):
            action("block_state", pos=[x, y, z], block="powah:reactor_blazing")
cmd("execute if items entity @p hotbar.0 powah:reactor_blazing[count=28] run setblock 2 62 2 emerald_block")
for i, name in enumerate(("powah:uraninite", "coal", "redstone", "powah:dry_ice")):
    put(i, name, 16, "inventory")
put(1, "water_bucket")
select(1)
act("look", at=[0.5, 65.6, -0.5])
click()
cmd("execute if items entity @p hotbar.1 bucket run setblock 3 62 2 emerald_block")
select(2)
click()
check("panel")
check("automatic")
for i in range(5, 9):
    node("slot." + str(i), shift=True)
wait(30)
shot("operating")
node("automatic")
action("tree_has", label="Auto")
shot("automatic")
node("automatic")
action("tree_has", label="Off")
shot("cooling")
node("automatic")
key("Escape")
cmd("gamemode spectator @p")
cmd("tp @p -4.2 66.7 -6.0 0 0")
wait(15)
act("look", at=[0.5, 65.95, 0.5])
key("F1")
wait(17)
action("screenshot", save="reactor.png", non_blank=True)
key("F1")
cmd("tp @p 0.5 64 -2.4 0 0")
cmd("gamemode survival @p")
put(2, "diamond_pickaxe")
select(2)
act("look", at=[0.5, 65.6, -0.5])
act("click", 42, button=0, action="tap", hold_ticks=30, x=320, y=180, space="gui")
for y in range(64, 68):
    for x in range(-1, 2):
        for z in range(-1, 2):
            action("block_state", pos=[x, y, z], block="minecraft:air")
cmd("execute as @e[type=item] run tp @s @p")
wait(30)
cmd("execute store result score #count shells run clear @p powah:reactor_blazing 0")
cmd("execute if score #count shells matches 64 run setblock 4 62 2 emerald_block")
save("reactor", [dict(type="block_state", pos=[x, 62, 2], block="minecraft:emerald_block") for x in range(2, 5)])
