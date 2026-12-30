"""Two independent unprivileged clients, two personal stores and one shared slot."""
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import mkdtemp

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("LabOne", "LabTwo")
MARKERS = ("white", "orange", "yellow", "green", "blue", "purple", "red", "cyan",
           "pink", "lime", "brown", "light_blue", "light_gray", "gray", "magenta", "black")


def scenario(player):
    steps = []
    name = NAMES[player]
    x, peer = (4, 10) if player == 0 else (10, 4)

    def add(kind, **fields):
        steps.append(dict(type=kind, **fields))

    def wait(ms=500):
        add("wait", ms=ms)

    def barrier(tag):
        add("barrier", name=tag, timeout_ms=180000)

    def cmd(text, expect=None):
        if expect:
            add("server_cmd", text=text, expect_log=expect, wait_ms=450, timeout_ms=15000)
        else:
            add("server_cmd", text=text, wait_ms=450)

    def verify(condition, tag):
        cmd(f"execute {condition} run say POWAH_{tag}", f"[Server] POWAH_{tag}")

    def sample(n):
        barrier("ready-" + str(n))
        if player == 0:
            cmd(f"setblock 2 267 2 {MARKERS[n]}_wool", f"POWAH_PARTY_{n}_OK")
        barrier("done-" + str(n))

    def state(path, expected):
        add("assert_state", path="client." + path, equals=expected, timeout_ms=15000)

    def arrive(block_x, z=3.5):
        cmd(f"tp {name} {block_x + 0.5} 270 {z} 0 0")
        state("player.pos.0", block_x + 0.5)
        state("player.pos.1", 270)
        wait(700)

    def hand(k):
        add("select_hotbar", slot=k)
        wait(300)

    def key(k, action="tap"):
        add("key", key=k, action=action, hold_ticks=3)
        wait(400)

    def click(button=1, ticks=2, x=320, y=180):
        add("click", button=button, x=x, y=y, space="gui", action="tap", hold_ticks=ticks)
        wait(max(750, (ticks + 8) * 60))

    def use(block_x, y=271.4, menu=True, z=6.5):
        add("look", at=[block_x + 0.5, y, z])
        wait(450)
        click()
        if menu:
            state("screen_class", "com.marrow.mc264.MarrowScreen")
            wait()

    def slot(x, y, quick=False, sync=False):
        add("mouse_move", x=x, y=y, space="gui")
        wait(250)
        if quick:
            key("ShiftLeft", "down")
        if sync:
            barrier("race")
        click(0, x=x, y=y)
        if quick:
            key("ShiftLeft", "up")

    barrier("joined")
    if player == 0:
        cmd("difficulty peaceful")
        cmd("gamemode survival @a")
        cmd("scoreboard objectives add mx dummy")
        cmd("item replace entity @a hotbar.0 with powah:ender_cell_basic")
        cmd("item replace entity LabOne inventory.0 with powah:battery_starter")
        cmd("item replace entity LabTwo inventory.0 with powah:battery_basic")
        cmd("item replace entity @a hotbar.1 with powah:wrench")
        cmd("item replace entity @a hotbar.2 with diamond_pickaxe")
    barrier("equipped")
    arrive(x)
    book = "weapon.offhand" if player else "hotbar.7"
    cmd(f"item replace entity {name} {book} with powah:book")
    hand(8 if player else 7)
    add("look", at=[x + 0.5, 280, 4.5])
    wait()
    click()
    state("screen_class", "com.marrow.mc264.MarrowScreen")
    wait(1000)
    add("screenshot", file="manual.png")
    key("Escape")
    verify(f"if items entity {name} {book} powah:book", "MANUAL_" + name)
    cmd(f"clear {name} powah:book")
    hand(0)
    use(x, 271.0, False)
    verify(f"if block {x} 271 6 powah:ender_cell_basic unless items entity {name} hotbar.0 powah:ender_cell_basic",
           "PLACED_" + name)
    hand(8)
    use(x)
    slot(248, 189, quick=True)
    verify(f"unless items entity {name} inventory.0 powah:battery_{'basic' if player else 'starter'}", "PAID_" + name)
    sample(0)
    if player == 0:
        slot(365, 121)
    sample(1)
    if player == 0:
        slot(246, 121)
    sample(2)
    add("screenshot", file="account.png")
    key("Escape")
    barrier("exchange")
    arrive(peer)
    hand(8)
    use(peer, menu=False)
    hand(1)
    key("ShiftLeft", "down")
    click()
    key("ShiftLeft", "up")
    hand(2)
    click(0, 36)
    verify(f"if block {peer} 271 6 powah:ender_cell_basic", "PROTECTED_" + name)
    sample(3)
    if player == 0:
        cmd("setblock 2 267 2 air")
    barrier("marker-cleared")
    if player:
        wait(600)
    add("disconnect")
    barrier("left")
    if player == 0:
        add("restart_server", mode="clean", flush=True, timeout_ms=120000)
    barrier("restarted")
    add("reconnect", timeout_ms=160000)
    barrier("returned")
    arrive(x)
    hand(8)
    use(x)
    sample(4)
    key("Escape")
    barrier("start-shared")
    if player == 0:
        cmd("setblock 7 271 6 powah:energy_cell_starter")
        cmd("item replace entity LabOne inventory.0 with powah:battery_starter")
    barrier("shared")
    arrive(7, 3.5 if player == 0 else 9.5)
    use(7)
    if player == 0:
        slot(248, 189, quick=True)
    sample(5)
    slot(392, 123, quick=True, sync=True)
    sample(6)
    if player == 0:
        cmd("execute store result score #b mx run clear @a powah:battery_starter 0")
        verify("if score #b mx matches 1", "SINGLE")
        cmd("item replace entity LabOne inventory.1 with powah:battery_hardened")
        slot(266, 189)
        verify("unless items entity LabOne inventory.1 powah:battery_hardened", "CURSOR")
        cmd("setblock 7 271 6 air")
        wait(1200)
        cmd("execute store result score #h mx run clear @a powah:battery_hardened 0")
        verify("if score #h mx matches 1", "RECOVERED")
    sample(7)

    # A gate is placed on the top of a real receiving cell. Its attachment
    # face is the only possible route out of its owner's account.
    cmd(f"setblock {x} 270 9 powah:energy_cell_starter")
    cmd(f"item replace entity {name} hotbar.3 with powah:ender_gate_basic")
    arrive(x, 12.5)
    hand(3)
    key("ShiftLeft", "down")
    use(x, 271.0, False, 9.5)
    key("ShiftLeft", "up")
    verify(f"if block {x} 271 9 powah:ender_gate_basic", "GATE_" + name)
    sample(8)
    if player == 0:
        cmd("clear @a powah:battery_starter")
        cmd("clear @a powah:battery_hardened")
        cmd("setblock 4 270 13 stone")
        cmd("item replace entity LabOne hotbar.4 with powah:player_transmitter_starter")
        cmd("item replace entity LabOne inventory.1 with powah:battery_starter")
        cmd("item replace entity LabTwo inventory.1 with powah:battery_basic")

    def link(kind):
        cmd("item replace entity LabOne hotbar.5 with powah:" + kind)
        hand(5)
        add("look", at=[4.5, 280, 13.5])
        wait()
        click()
        hand(8)
        use(4, z=13.5)
        slot(338, 247, quick=True)
        verify("unless items entity LabOne hotbar.5 powah:" + kind, "BOUND_" + kind.upper())
        key("Escape")

    def nether():
        cmd("execute in minecraft:the_nether run tp LabOne 4.5 128 4.5")
        state("player.pos.1", 128)
        wait(2300)

    barrier("radio")
    if player == 0:
        arrive(4, 10.5)
        hand(4)
        use(4, 271.0, False, 13.5)
        verify("if block 4 271 13 powah:player_transmitter_starter", "RADIO_PLACED")
        link("binding_card")
    else:
        arrive(4, 15.5)
    sample(9)
    if player:
        hand(8)
        use(4, menu=False, z=13.5)
        hand(1)
        key("ShiftLeft", "down")
        click()
        key("ShiftLeft", "up")
        verify("if block 4 271 13 powah:player_transmitter_starter", "RADIO_PROTECTED")
    sample(10)
    if not player:
        nether()
    sample(11)
    wait(1100)
    sample(12)
    if not player:
        cmd("execute in minecraft:overworld run tp LabOne 4.5 270 10.5")
        state("player.pos.1", 270)
        wait(2100)
    sample(13)
    if not player:
        hand(8)
        use(4, z=13.5)
        slot(392, 153, quick=True)
        key("Escape")
        link("binding_card_dim")
        nether()
    sample(14)
    wait(1200)
    sample(15)
    if player:
        wait(1000)
    add("disconnect")
    barrier("finished")
    return dict(name=name, op=False, steps=steps, expect_shots=["account.png", "manual.png"])


def run(stage, hosts):
    directory = Path(mkdtemp(prefix="multiplayer.", dir=ROOT / "build"))
    print(directory, flush=True)
    shutil.copytree(stage / "packed", directory / "mods")
    shutil.copytree(ROOT / "tests/peer", directory / "mods/powah_peer")
    args = ["marrow-fleet", "run", "--kind", "multiplayer", "--hosts", hosts, "--marrow-runtime", "0.3.26",
            "--mod", str(directory / "mods"), "--mp-width", "1280", "--mp-height", "720",
            "--level-type", "flat", "--level-seed", "47004", "--out-dir", str(directory / "results"),
            "--timeout", "920", "--stop-timeout", "90"]
    for i, name in enumerate(NAMES):
        path = directory / (name + ".json")
        path.write_text(json.dumps(scenario(i), indent=2) + "\n")
        args.extend(["--client", name + "=" + str(path)])
    for command in ("forceload add 0 0 15 15", "fill 0 269 0 15 269 15 polished_deepslate",
                    "setworldspawn 7 270 3", "setblock 4 270 6 stone", "setblock 10 270 6 stone", "time set noon"):
        args.extend(["--server-cmd", command])
    for needle in ("POWAH_PARTY_7_OK", "POWAH_SINGLE", "POWAH_RECOVERED", "POWAH_PARTY_15_OK"):
        args.extend(["--server-expect-log", needle])
    for needle in ("POWAH_TEST_FAILED", "TRAP_", "MOD_QUARANTINED", "SVC_ERR_", "CMD_EXEC_FAIL",
                   "Exception", "That position is not loaded", "Unknown or incomplete command", "Incorrect argument", "MOD_LOAD_FAILED", "HOOK_REENTRY_SKIPPED"):
        args.extend(["--server-forbid-log", needle])
    for needle in ("TRAP_", "MOD_QUARANTINED", "Unable to load model", "Missing texture", "MOD_LOAD_FAILED"):
        args.extend(["--forbid-log", needle])
    return subprocess.call(args)


if __name__ == "__main__":
    raise SystemExit(run(Path(sys.argv[1]).resolve(), sys.argv[2]))
