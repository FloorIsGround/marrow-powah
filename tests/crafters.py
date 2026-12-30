"""Run the published recipe layer through vanilla crafters and furnaces.

The commands provide survival inputs to ordinary Minecraft blocks. Each end
state is checked directly on the server, including stack sizes and the
bucket remainder. The unit tests separately lock down the recipe catalog.
"""
import argparse
import json
import subprocess
from pathlib import Path
from tempfile import mkdtemp

ROOT = Path(__file__).resolve().parents[1]
TAGS = {"#minecraft:coals": "minecraft:charcoal", "#powah:glass": "minecraft:light_blue_stained_glass",
        "#powah:glass_pane": "minecraft:blue_stained_glass_pane"}


def inputs(recipe):
    if "pattern" in recipe:
        cells = {row * 3 + col: recipe["key"][symbol]
                 for row, line in enumerate(recipe["pattern"]) for col, symbol in enumerate(line) if symbol != " "}
    else:
        cells = dict(enumerate(recipe["ingredients"]))
    return ",".join(f'{{Slot:{n}b,id:"{TAGS.get(name, name)}",count:1}}' for n, name in cells.items())


def run(stage, hosts, short):
    out = Path(mkdtemp(prefix="crafters.", dir=ROOT / "build"))
    print(out, flush=True)
    args = ["marrow-fleet", "run", "--kind", "server", "--hosts", hosts, "--marrow-runtime", "0.3.26",
            "--level-type", "flat", "--level-seed", "47004", "--mod", str(stage / "packed"),
            "--out-dir", str(out / "results"), "--timeout", "560", "--cmd-delay", "0.075", "--post-cmd-wait", "3"]
    operations = []

    def command(text):
        operations.append(text)
        args.extend(["--server-cmd", text])

    def check(condition, summary):
        command(f"execute {condition} run say POWAH_{summary}_OK")
        args.extend(["--expect-log", f"POWAH_{summary}_OK"])

    for bad in ("ERROR]", "TRAP_", "CMD_EXEC_FAIL", "quarantined", "Exception", "Unknown or incomplete command",
                "Incorrect argument", "Failed to", "CHUNK_MIRROR_FULL", "Unknown item", "No elements matching"):
        args.extend(["--forbid-log", bad])
    command("forceload add 0 0 31 15")
    command("time set noon")
    command("weather clear")
    command("fill 0 94 0 31 95 15 stone")
    for j, furnace in enumerate(("furnace", "blast_furnace")):
        command(f'setblock {2*j} 96 0 {furnace}' + '{Items:[{Slot:0b,id:"powah:uraninite_raw",count:1},'
                '{Slot:1b,id:"minecraft:coal",count:1}]}')
    for idx, grade in enumerate(("_poor", "", "_dense")):
        for stone in ("", "deepslate_"):
            x = 2 * idx + (10 if stone else 4)
            ore = "powah:" + stone + "uraninite_ore" + grade
            command(f"setblock {x} 96 0 {ore}")
            command(f"setblock {x} 97 0 barrel")
            command(f"loot insert {x} 97 0 mine {x} 96 0 minecraft:diamond_pickaxe")
            check(f"if items block {x} 97 0 container.0 powah:uraninite_raw[count={1 << idx}]", f"ORE_{x}")
            command(f"loot insert {x} 97 0 mine {x} 96 0 minecraft:diamond_pickaxe[enchantments={{silk_touch:1}}]")
            check(f"if items block {x} 97 0 container.1 {ore}", f"SILK_{x}")
    checks = []
    fixtures = {}
    for path in sorted((ROOT / "mod/data/powah/recipe").glob("*.json")):
        data = json.loads(path.read_text())
        if not data["type"].startswith("minecraft:crafting_"):
            continue
        if short and not (path.stem in {"dielectric_paste", "dielectric_rod", "dielectric_casing", "capacitor_basic",
                                        "capacitor_basic_tiny", "energizing_orb"} or path.stem.endswith("_starter")
                          or path.stem.startswith(("furnator_", "energy_cell_"))):
            continue
        i = len(fixtures)
        x, y, z = 3 * (i % 10) + 1, 100 + (i // 50) * 3, 2 + 3 * ((i // 10) % 5)
        out_id = data["result"]["id"]
        count = data["result"]["count"]
        command(f"setblock {x+1} {y} {z} barrel")
        command(f"setblock {x} {y} {z} crafter[orientation=east_up]" + "{Items:[" + inputs(data) + "]}")
        command(f"setblock {x-1} {y} {z} redstone_block")
        checks.append(f"if items block {x+1} {y} {z} container.0 {out_id}[count={count}]")
        if path.stem == "dielectric_paste":
            checks.append(f"if items block {x+1} {y} {z} container.1 minecraft:bucket[count=1]")
        fixtures[path.stem] = [x, y, z]
    for _ in range(6):
        command("time query gametime")
    for i in range(0, len(checks), 5):
        check(" ".join(checks[i:i+5]), f"RECIPES_{i}")
    for j in range(2):
        check(f"if items block {2*j} 96 0 container.2 powah:uraninite[count=1]", f"SMELT_{j}")
    (out / "commands.txt").write_text("\n".join(operations) + "\n")
    (out / "positions.json").write_text(json.dumps(fixtures, indent=2))
    print(f"{len(fixtures)} crafters and two furnaces, six ore variants", flush=True)
    subprocess.run(args, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", type=Path)
    parser.add_argument("hosts")
    parser.add_argument("--short", action="store_true")
    arguments = parser.parse_args()
    run(arguments.stage, arguments.hosts, arguments.short)
