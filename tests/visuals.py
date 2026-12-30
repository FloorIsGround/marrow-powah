"""Build a small world to check every model family with the live renderer."""
import json
import sys
from pathlib import Path

steps = []


def action(kind, **kw):
    steps.append(dict(type=kind, **kw))


def cmd(text):
    action("cmd", text="/" + text)


def wait(ticks=8):
    action("wait", ticks=ticks)


def act(name, **kw):
    action("act", body=dict(type=name, **kw))
    wait()


def shot(label, x, y, z, aim):
    cmd(f"tp @p {x} {y} {z}")
    wait(15)
    act("look", at=aim)
    wait(15)
    action("screenshot", save=label + ".png", non_blank=True)


def world(name, steps, checks):
    return dict(id="powah_" + name, mc_versions=["26.4.1"], strict_logs=True, strict_input=True,
                timeout_ms=220000, world=dict(name=name, preset="superflat", mode="creative",
                cheats=True, time="noon", weather="clear", difficulty="peaceful"),
                allow_log_patterns=["Failed to fetch user properties", "Failed to fetch Realms feature flags",
                                    "MinecraftClientHttpException"],
                steps=steps, assertions=[*checks, dict(type="ring_counters", dropped_commands=0),
                dict(type="logs_absent", patterns=["TRAP_", "CMD_EXEC_FAIL", "QUARANTINED",
                "Missing texture", "Missing model", "Unable to load model", "Unknown item",
                "Unknown block", "Failed to parse"])])


if __name__ == "__main__":
    cmd("fill -16 -61 -18 16 -61 17 polished_andesite")
    cmd("fill -16 -60 5 16 -54 5 stone_bricks")
    cmd("tp @p 0 -60 -5")
    cmd("gamemode spectator @p")
    for x, family in enumerate(("furnator_blazing[facing=north,lit=true]", "magmator_nitro[facing=north,lit=true]",
                                "thermo_generator_niotic", "solar_panel_basic", "energy_discharger_hardened",
                                "energy_hopper_spirited[facing=north]"), -3):
        cmd(f"setblock {x} -60 0 powah:{family}")
    for x, tier in enumerate("starter basic hardened blazing niotic spirited nitro".split(), -3):
        cmd(f"setblock {x} -59 3 powah:energy_cell_{tier}")
        cmd(f"setblock {x} -60 3 powah:energy_cable_{tier}[up=true,west=true,east=true]")
        cmd(f"setblock {x} -58 3 powah:energizing_rod_{tier}[facing=up]")
    cmd("setblock 0 -60 -6 powah:energizing_orb")
    for x in (-2, 2):
        cmd(f"setblock {x} -60 -6 powah:energizing_rod_niotic[facing=up]")
        cmd(f"setblock {x} -61 -6 powah:energy_cell_niotic")
    act("key", key="F1", action="tap", hold_ticks=3)
    shot("generators", 1.2, -59.8, -3.5, [0, -59.5, 0.45])
    shot("tiers", -0.2, -59.4, -0.3, [0.4, -58.5, 3.5])
    shot("orb", 0.25, -60.1, -8.65, [0.45, -59.5, -5.6])
    checks = [dict(type="block_state", pos=[0, -60, -6], block="powah:energizing_orb"),
              dict(type="block_state", pos=[0, -59, 3], block="powah:energy_cell_blazing")]
    Path(sys.argv[1]).write_text(json.dumps(world("visuals", steps, checks), indent=2))
